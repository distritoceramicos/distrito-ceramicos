// Lee los filtros del proveedor (estilo, color, textura, tránsito, tipo...) y anota qué productos tiene cada uno.
// Guarda filtros.json: { "codigo": { "Color": ["Gris"], "Estilo": ["Cementos"], ... } }
// Uso: node scraper/filtros.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const OUT = path.join(__dirname, '..', 'filtros.json');

// Subcategorías de "Pisos y revestimientos" del proveedor -> se guardan como "Estilo"
const SUBCATS = { simil_madera: 'Símil madera', cementos: 'Cemento', marmolados: 'Mármol', piedras: 'Piedra', lisos: 'Liso',
  pulidos: 'Pulido', simil_calcareos: 'Símil calcáreo', revestimientos_de_pared: 'Revestimiento de pared', pisos_vinilicos: 'Vinílico', revestimientos_de_pvc: 'PVC' };
// Características del proveedor que se usan (en la categoría "todas")
const GRUPOS = ['Color', 'Textura', 'Tránsito', 'Tipo', 'Mecanismo', 'Material'];
const PARALELO = 5;

async function nuevaPagina(browser) {
  const ctx = await browser.newContext({ viewport: { width: 1400, height: 900 } });
  await ctx.route(/(facebook|google-analytics|tawk|mlstatic|decidir|fontawesome)/, (r) => r.abort());
  const page = await ctx.newPage();
  const st = { codigos: new Set(), paginas: new Set(), total: null, filtros: null, esperar0: false };
  page.on('response', async (r) => {
    const u = r.url();
    try {
      if (u.includes('articulo_traer')) {
        const d = JSON.parse(await r.text()).datos;
        if (!d || !d.detalles) return;
        // después de elegir un filtro, se descarta todo hasta que llega su primera página
        if (st.esperar0) { if (d.pagina_actual !== 0) return; st.esperar0 = false; }
        // cantidad_paginas no cuenta la última página incompleta: se sigue hasta que llega una con menos de 6
        st.total = Math.max(1, d.cantidad_paginas || 0); st.paginas.add(d.pagina_actual);
        if (d.detalles.length < 6) st.fin = true;
        d.detalles.forEach((p) => p.codigo && st.codigos.add(String(p.codigo)));
      } else if (u.includes('motivo_traer_nested')) {
        const t = await r.text();
        if (t.length > 50000) st.filtros = JSON.parse(t).datos;
      }
    } catch {}
  });
  return { ctx, page, st };
}

async function leerTodo(page, st) {
  let sinCambios = 0, antes = -1;
  for (let i = 0; i < 400 && !st.fin && !(st.total != null && st.paginas.size > st.total) && sinCambios < 8; i++) {
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await page.waitForTimeout(1200);
    await page.evaluate(() => window.scrollBy(0, -400));
    await page.waitForTimeout(400);
    if (st.paginas.size === antes) sinCambios++; else { sinCambios = 0; antes = st.paginas.size; }
  }
  return st.total != null && st.paginas.size >= st.total;
}

async function tarea(browser, t) {
  for (let intento = 1; intento <= 3; intento++) {
    const { ctx, page, st } = await nuevaPagina(browser);
    try {
      await page.goto(`https://ceramicoslaplata.com/categoria/${encodeURIComponent(t.slug)}`, { waitUntil: 'networkidle', timeout: 90000 });
      if (t.valor) {
        // el código interno de cada filtro puede cambiar en cada visita: se busca en esta misma página
        for (let i = 0; i < 40 && !st.filtros; i++) await page.waitForTimeout(250);
        const nodo = (st.filtros || []).find((n) => n.slug === t.slug);
        const at = nodo && nodo.filtros.atributos.find((x) => x.nombre === t.grupo);
        const val = at && at.valores.find((x) => x.nombre === t.valor);
        if (!val) throw new Error('no está el filtro en la lista');
        t.token = val.token;
        await page.waitForTimeout(1500);
        st.codigos.clear(); st.paginas.clear(); st.total = null; st.fin = false; st.esperar0 = true;
        const hay = await page.evaluate((tk) => { const l = document.querySelector(`label[for="${tk}"]`); if (l) l.click(); return !!l; }, t.token);
        if (!hay) throw new Error('no está el filtro en la página');
        for (let i = 0; i < 80 && st.total == null; i++) await page.waitForTimeout(250);
        if (st.total == null) throw new Error('el filtro no respondió');
      }
      const ok = await leerTodo(page, st);
      await ctx.close();
      if (ok) return [...st.codigos];
      console.log(`  reintento ${t.grupo}/${t.nombre} (${st.paginas.size}/${st.total})`);
    } catch (e) { console.log(`  error ${t.grupo}/${t.nombre}: ${e.message.split('\n')[0]}`); await ctx.close().catch(() => {}); }
  }
  return null;
}

(async () => {
  const t0 = Date.now();
  const browser = await chromium.launch();
  // lista de valores de cada característica
  const { ctx, page, st } = await nuevaPagina(browser);
  await page.goto('https://ceramicoslaplata.com/categoria/todas', { waitUntil: 'networkidle', timeout: 90000 });
  for (let i = 0; i < 40 && !st.filtros; i++) await page.waitForTimeout(250);
  await ctx.close();
  const todas = (st.filtros || []).find((n) => n.slug === 'todas');
  if (!todas) throw new Error('no se pudo leer la lista de filtros');
  const tareas = Object.entries(SUBCATS).map(([slug, nombre]) => ({ slug, grupo: 'Estilo', nombre }));
  for (const a of todas.filtros.atributos) if (GRUPOS.includes(a.nombre))
    for (const v of a.valores) tareas.push({ slug: 'todas', grupo: a.nombre, valor: v.nombre, nombre: v.nombre.trim() });
  if (process.env.SOLO) tareas.splice(0, tareas.length, ...tareas.filter((t) => process.env.SOLO.split(',').includes(t.nombre)));
  console.log(`${tareas.length} filtros para leer`);
  const res = {}, fallas = [];
  let i = 0;
  await Promise.all([...Array(PARALELO)].map(async () => {
    while (i < tareas.length) {
      const t = tareas[i++];
      const cods = await tarea(browser, t);
      if (!cods) { fallas.push(`${t.grupo}: ${t.nombre}`); continue; }
      cods.forEach((c) => { const r = (res[c] = res[c] || {}); (r[t.grupo] = r[t.grupo] || []).includes(t.nombre) || r[t.grupo].push(t.nombre); });
      console.log(`  ${t.grupo}: ${t.nombre} -> ${cods.length}`);
    }
  }));
  await browser.close();
  // si esta vez se leyó mucho menos que la anterior (página del proveedor caída o cambiada), se deja la anterior
  let antes = 0; try { antes = Object.keys(JSON.parse(fs.readFileSync(OUT, 'utf8')).productos).length; } catch {}
  if (!process.env.SOLO && Object.keys(res).length < antes * 0.8) { console.log(`Se leyeron pocos productos (${Object.keys(res).length} contra ${antes}): se deja la lista anterior.`); process.exitCode = 1; return; }
  fs.writeFileSync(OUT, JSON.stringify({ fecha: new Date().toISOString(), fallas, productos: res }));
  console.log(`${Object.keys(res).length} productos con filtros; fallas: ${fallas.join(', ') || 'ninguna'}; ${Math.round((Date.now() - t0) / 1000)} s`);
})();

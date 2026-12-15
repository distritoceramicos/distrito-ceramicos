// Trae las fotos extra de cada producto (las que están en la ficha del proveedor, además de la principal).
// Guarda fotos_extra.json: { fecha_completa, productos: { "codigo": ["url", ...] } }
// Uso: node scraper/fotos_extra.js          -> solo productos nuevos (y todos, si la última lectura completa tiene más de 7 días)
//      node scraper/fotos_extra.js --todos  -> todos los productos
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const BASE = path.join(__dirname, '..');
const OUT = path.join(BASE, 'fotos_extra.json');
const PARALELO = 6;

const productos = JSON.parse(fs.readFileSync(path.join(BASE, 'productos.json'), 'utf8')).productos;
let previo = { fecha_completa: null, productos: {} };
try { previo = JSON.parse(fs.readFileSync(OUT, 'utf8')); } catch {}
const vieja = !previo.fecha_completa || Date.now() - new Date(previo.fecha_completa) > 7 * 864e5;
const todos = process.argv.includes('--todos') || vieja;
const pendientes = productos.map((p) => String(p.codigo)).filter((c) => todos || !(c in previo.productos));

(async () => {
  const t0 = Date.now();
  console.log(`${todos ? 'Lectura completa' : 'Solo productos nuevos'}: ${pendientes.length} fichas`);
  const res = {}, fallas = [];
  if (pendientes.length) {
    const browser = await chromium.launch();
    let i = 0;
    await Promise.all([...Array(PARALELO)].map(async () => {
      const ctx = await browser.newContext();
      await ctx.route(/(facebook|google-analytics|tawk|mlstatic|decidir|fontawesome|\.(png|jpe?g|gif|webp|svg|woff2?)(\?|$))/i, (r) => r.abort());
      const page = await ctx.newPage();
      let det = null;
      page.on('response', async (r) => { if (r.url().includes('articulo_detalle_traer')) { try { det = JSON.parse(await r.text()).datos; } catch {} } });
      while (i < pendientes.length) {
        const c = pendientes[i++];
        let ok = false;
        for (let intento = 0; intento < 2 && !ok; intento++) {
          det = null;
          // la ficha se abre solo con el código (los nombres con "/" rompen la dirección completa)
          await page.goto(`https://ceramicoslaplata.com/p/p/p/${c}`, { waitUntil: 'domcontentloaded', timeout: 60000 }).catch(() => {});
          for (let k = 0; k < 60 && !(det && String(det.articulo_codigo) === c); k++) await page.waitForTimeout(200);
          if (det && String(det.articulo_codigo) === c) { res[c] = (det.fotos || []).filter((u) => u && u !== det.foto_principal); ok = true; }
        }
        if (!ok) fallas.push(c);
      }
      await ctx.close();
    }));
    await browser.close();
  }
  // se arma el resultado: lo leído ahora + lo anterior de los que no se leyeron (solo productos que siguen existiendo)
  const vigentes = new Set(productos.map((p) => String(p.codigo)));
  const salida = {};
  for (const c of vigentes) { if (c in res) salida[c] = res[c]; else if (c in previo.productos) salida[c] = previo.productos[c]; }
  const leidos = Object.keys(res).length;
  if (todos && leidos < pendientes.length * 0.8) {
    console.log(`Se leyeron pocas fichas (${leidos} de ${pendientes.length}): se deja la lista anterior.`);
    process.exitCode = 1; return;
  }
  fs.writeFileSync(OUT, JSON.stringify({ fecha_completa: todos ? new Date().toISOString() : previo.fecha_completa, productos: salida }));
  const conFotos = Object.values(salida).filter((l) => l.length).length;
  console.log(`${leidos} fichas leídas; ${conFotos} productos con fotos extra; fallaron ${fallas.length}${fallas.length ? ' (' + fallas.slice(0, 15).join(', ') + ')' : ''}; ${Math.round((Date.now() - t0) / 1000)} s`);
})();

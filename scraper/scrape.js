// Recorre ceramicoslaplata.com con Playwright (scroll infinito) y guarda productos.json
// Uso: node scraper/scrape.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '..', 'productos.json');

// Categorías principales del menú del sitio -> nombre que se muestra en el catálogo
const CATEGORIAS = {
  pisos_y_revestimientos: 'Pisos y revestimientos',
  ceramicos: 'Cerámicos',
  porcelanatos: 'Porcelanatos',
  'mallas,_lapices_y_guardas': 'Mallas, lápices y guardas',
  piezas_de_terminacion: 'Piezas de terminación',
  adhesivos_y_pastina: 'Adhesivos y pastinas',
  sanitarios: 'Sanitarios',
  griferias: 'Griferías',
  piletas: 'Piletas y bachas',
  muebles_de_bano: 'Muebles de baño',
  accesorios_de_bano: 'Accesorios de baño',
  mamparas: 'Mamparas',
  hidromasajes: 'Hidromasajes',
  campanas: 'Campanas',
  refractarios: 'Refractarios',
  ladrillos_de_vidrio: 'Ladrillos de vidrio',
  complementos_de_instalacion: 'Complementos de instalación',
};

async function scrapeCategoria(browser, slug) {
  const context = await browser.newContext({ viewport: { width: 1400, height: 900 } });
  // bloquear recursos externos innecesarios para acelerar
  await context.route(/(facebook|google-analytics|tawk|mlstatic|decidir|fontawesome)/, (r) => r.abort());
  const page = await context.newPage();
  const porId = new Map();
  const paginasVistas = new Set();
  let total = null;
  page.on('response', async (r) => {
    if (!r.url().includes('articulo_traer')) return;
    try {
      const d = JSON.parse(await r.text()).datos;
      if (!d || !d.detalles) return;
      total = d.cantidad_paginas;
      paginasVistas.add(d.pagina_actual);
      d.detalles.forEach((p) => porId.set(p.id, p));
    } catch {}
  });

  await page.goto(`https://ceramicoslaplata.com/categoria/${encodeURIComponent(slug)}`, { waitUntil: 'networkidle', timeout: 90000 });
  // scroll infinito: bajar hasta que llegue la última página o deje de cargar
  let sinCambios = 0, antes = -1;
  while (total && paginasVistas.size < total && sinCambios < 15) {
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await page.waitForTimeout(1500);
    await page.evaluate(() => window.scrollBy(0, -400));
    await page.waitForTimeout(600);
    if (paginasVistas.size === antes) sinCambios++; else { sinCambios = 0; antes = paginasVistas.size; }
  }
  await context.close();
  const faltan = total ? [...Array(total).keys()].filter((n) => !paginasVistas.has(n)) : ['todas'];
  console.log(`  ${slug}: ${total} páginas, ${porId.size} productos, faltan: ${faltan.length ? faltan.join(',') : 'ninguna'}`);
  return { productos: [...porId.values()], faltan };
}

// Separa "Pisos y revestimientos" en Porcelanatos / Cerámicos / Otros pisos y revestimientos.
// Primero manda la categoría del proveedor; si no la tiene, se decide por el tipo de producto.
function dividirPisos(p) {
  const c = new Set(p.categorias);
  let sub = null;
  if (c.has('Porcelanatos')) sub = 'Porcelanatos';
  else if (c.has('Cerámicos')) sub = 'Cerámicos';
  else if (c.has('Pisos y revestimientos')) {
    const t = (p.tipo || '').trim();
    sub = /PORCELAN/i.test(t) ? 'Porcelanatos' : /^(CERAMICOS|PISO|PISO \/ PARED)$/i.test(t) ? 'Cerámicos' : 'Otros pisos y revestimientos';
  }
  if (!sub) return;
  c.delete('Pisos y revestimientos'); c.delete('Porcelanatos'); c.delete('Cerámicos'); c.delete('Otros');
  p.categorias = [sub, ...c];
}

const limpiar = (p) => ({
  id: p.id,
  codigo: p.codigo,
  nombre: (p.descripcion_corta || '').trim(),
  descripcion: (p.descripcion || '').trim(),
  tipo: p.titulo_etiqueta,
  marca: p.proveedor_nombre,
  medida: p.medida,
  calidad: p.calidad,
  unidad_venta: p.unidad,                    // CAJA, PIEZA, JUEGO, UNIDAD, BOLSA...
  m2_por_caja: p.unidad_medida === 'M2' ? p.cantidad_unidad : null,
  unidad_medida: p.unidad_medida,
  cantidad_por_unidad: p.cantidad_unidad,
  precio: p.precio_final,                     // precio por unidad de venta (ej. la caja)
  precio_por_m2: p.unidad_medida === 'M2' ? p.precio_unidad_medida : null,
  promocion_porcentaje: p.promocion_porcentaje,
  foto: p.foto_principal,
  url: `https://ceramicoslaplata.com/${p.titulo_etiqueta_slug}/${p.proveedor_slug}/${p.descripcion_corta_slug}/${p.codigo}`,
  categorias: [],
});

(async () => {
  const browser = await chromium.launch();
  console.log('Recorriendo todas las categorías...');
  const todas = await scrapeCategoria(browser, 'todas_las_categorias');
  // el id cambia en cada pedido: se usa el código de artículo como clave
  const productos = new Map(todas.productos.map((p) => [p.codigo, limpiar(p)]));

  console.log('Etiquetando por categoría...');
  const slugs = Object.keys(CATEGORIAS);
  await Promise.all(Array.from({ length: 4 }, async () => {
    while (slugs.length) {
      const slug = slugs.shift();
      const { productos: lista } = await scrapeCategoria(browser, slug);
      for (const p of lista) {
        if (!productos.has(p.codigo)) productos.set(p.codigo, limpiar(p));
        const cat = productos.get(p.codigo).categorias;
        if (!cat.includes(CATEGORIAS[slug])) cat.push(CATEGORIAS[slug]);
      }
    }
  }));
  await browser.close();

  const lista = [...productos.values()];
  // productos que el sitio no ubicó en ninguna categoría: se asignan por tipo
  const PISOS = /^(CERAMICOS|PORCELANATO|PORCELANICOS|PARED|PISO|MURAL|PISO \/ PARED|REVESTIMIENTO)/;
  lista.forEach((p) => { if (!p.categorias.length) p.categorias.push(PISOS.test(p.tipo || '') ? 'Pisos y revestimientos' : 'Otros'); });
  lista.forEach(dividirPisos);
  fs.writeFileSync(OUT, JSON.stringify({ fuente: 'https://ceramicoslaplata.com', fecha: new Date().toISOString(),
    total: lista.length, paginas_faltantes: todas.faltan, productos: lista }, null, 2));
  console.log(`Listo: ${lista.length} productos en ${OUT}`);
})();

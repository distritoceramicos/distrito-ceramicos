// Arma un resumen de lo que cambió hoy (precios, productos nuevos, productos que ya no están)
// y lo manda por WhatsApp al número de avisos de config.js, usando CallMeBot.
//
// Uso:  node scraper/avisar_cambios.js anterior.json productos.json
//       node scraper/avisar_cambios.js --prueba                (manda un mensaje de prueba)
//       node scraper/avisar_cambios.js --error "texto"     (avisa que la actualización falló)
// La clave de CallMeBot se lee de la variable WHATSAPP_APIKEY (secreto de GitHub).
// Sin clave, solo muestra el mensaje en pantalla (sirve para probar).
const fs = require('fs');
const path = require('path');

// lee sitio/config.js igual que el navegador
const window = {};
new Function('window', fs.readFileSync(path.join(__dirname, '..', 'sitio', 'config.js'), 'utf8'))(window);
const CFG = window.CONFIG || {};
const TELEFONO = String(CFG.whatsappAvisos || CFG.whatsapp || '').replace(/\D/g, '');
const URL_CATALOGO = CFG.urlCatalogo || '';
const MAX_POR_LISTA = 20;   // en WhatsApp; en el mail van todos

// precio de venta: si el archivo ya trae precios finales (página de pedidos) no se suma el margen
const conMargen = (v) => Math.round(v * (1 + (+CFG.margen || 0) / 100) * 100) / 100;
const venta = (p, v) => (p._final || !v ? v : conMargen(v));
const pesos = (v) => '$ ' + v.toLocaleString('es-AR', { minimumFractionDigits: 0, maximumFractionDigits: 2 });

// mismo criterio que la página para saber qué productos se ven
const ocultas = new Set(CFG.ocultarCategorias || []);
const habil = {};
Object.entries(CFG.habilitar || {}).forEach(([cat, cods]) => (cods || []).forEach((c) => (habil[String(c)] = cat)));
const porNombre = Object.entries(CFG.habilitarPorNombre || {}).flatMap(([cat, ini]) => (ini || []).map((t) => String(t).toLowerCase()));
const habilPorNombre = (p) => porNombre.some((t) => (p.nombre || '').toLowerCase().trim().startsWith(t));
const porMarca = Object.entries(CFG.habilitarMarca || {}).map(([cat, ms]) => [cat, (ms || []).map((m) => String(m).toLowerCase().trim())]);
const habilPorMarca = (p) => porMarca.some(([cat, ms]) => (p.categorias || []).includes(cat) && ms.includes(String(p.marca || '').toLowerCase().trim()));
const visible = (p) => (p.precio > 0 || p.consultar) && (habil[p.codigo] || habilPorNombre(p) || habilPorMarca(p) || !(p.categorias || []).some((c) => ocultas.has(c)));

const nombre = (p) => `${p.nombre}${p.medida && p.medida !== '-' ? ' ' + p.medida : ''} (cód. ${p.codigo})`;
const precioDe = (p) => !(p.precio > 0) ? 'consultar precio' :
  p.m2_por_caja && p.precio_por_m2 ? `${pesos(venta(p, p.precio_por_m2))} x m²` : pesos(venta(p, p.precio));

function lista(titulo, items, max = MAX_POR_LISTA) {
  if (!items.length) return '';
  const extra = items.length > max ? `\n…y ${items.length - max} más` : '';
  return `\n\n*${titulo} (${items.length})*\n` + items.slice(0, max).join('\n') + extra;
}

function armarMensaje(anterior, nuevo, max = MAX_POR_LISTA) {
  const viejo = Object.fromEntries(anterior.map((p) => [p.codigo, p]));
  const actual = Object.fromEntries(nuevo.map((p) => [p.codigo, p]));
  const subas = [], bajas = [], nuevos = [], quitados = [], sinStock = [], conStock = [], aConsultar = [];
  let ocultosCambiados = 0;

  for (const p of nuevo) {
    const a = viejo[p.codigo];
    if (!a) { visible(p) ? nuevos.push(`• ${nombre(p)} — ${precioDe(p)}${p.agotado ? ' (agotado)' : ''}`) : ocultosCambiados++; continue; }
    // stock de la página de pedidos
    if (!!a.agotado !== !!p.agotado) {
      if (!visible(p)) ocultosCambiados++;
      else (p.agotado ? sinStock : conStock).push(`• ${nombre(p)}`);
    }
    const va = venta(a, a.precio), vp = venta(p, p.precio);
    if (va === vp) continue;
    if (!(p.precio > 0)) { visible(p) ? aConsultar.push(`• ${nombre(p)}`) : ocultosCambiados++; continue; }
    if (!(a.precio > 0)) { visible(p) ? nuevos.push(`• ${nombre(p)} — ahora con precio: ${precioDe(p)}`) : ocultosCambiados++; continue; }
    if (!visible(p)) { ocultosCambiados++; continue; }
    const pct = va ? ((vp - va) / va) * 100 : 0;
    const linea = `• ${nombre(p)}: ${precioDe(a)} → ${precioDe(p)} (${pct > 0 ? '+' : ''}${pct.toFixed(1)}%)`;
    (vp > va ? subas : bajas).push(linea);
  }
  for (const a of anterior) {
    if (actual[a.codigo]) continue;
    visible(a) ? quitados.push(`• ${nombre(a)}`) : ocultosCambiados++;
  }

  if (!subas.length && !bajas.length && !nuevos.length && !quitados.length && !sinStock.length && !conStock.length && !aConsultar.length) return null;

  const hoy = new Date().toLocaleDateString('es-AR', { timeZone: 'America/Argentina/Buenos_Aires' });
  let m = `*Distrito Cerámicos — cambios del ${hoy}*\nYa están actualizados en la página (precios con tu ${CFG.margen || 0}%).`;
  m += lista('Subieron de precio', subas, max);
  m += lista('Bajaron de precio', bajas, max);
  m += lista('Productos nuevos', nuevos, max);
  m += lista('Se quedaron sin stock (aparecen como Agotado)', sinStock, max);
  m += lista('Volvieron a tener stock', conStock, max);
  m += lista('Ya no están en la página de pedidos (ahora dicen Consultar precio)', aConsultar, max);
  m += lista('Ya no están en el proveedor', quitados, max);
  if (ocultosCambiados) m += `\n\n(Además hubo ${ocultosCambiados} cambios en categorías ocultas.)`;
  if (URL_CATALOGO) m += `\n\n${URL_CATALOGO}`;
  return m;
}

// Mail: guarda el texto en formato de nota de GitHub (NOTA_MD); el workflow la publica y GitHub te manda el mail
function guardarNota(texto) {
  const archivo = process.env.NOTA_MD;
  if (!archivo) return;
  const md = texto.replace(/\*([^*\n]+)\*/g, '**$1**').replace(/^• /gm, '- ');
  fs.writeFileSync(archivo, md + '\n');
  console.log('Nota para el mail guardada en ' + archivo);
}

async function enviar(texto) {
  const clave = process.env.WHATSAPP_APIKEY;
  console.log('----- mensaje -----\n' + texto + '\n-------------------');
  if (!clave) { console.log('Sin WHATSAPP_APIKEY: no se envía (solo prueba).'); return; }
  if (!TELEFONO) { console.log('Falta el número de avisos en config.js.'); return; }
  // CallMeBot acepta mensajes largos, pero por las dudas se parte en tramos
  const partes = [];
  let resto = texto;
  while (resto.length > 3500) {
    const corte = resto.lastIndexOf('\n', 3500) > 0 ? resto.lastIndexOf('\n', 3500) : 3500;
    partes.push(resto.slice(0, corte));
    resto = resto.slice(corte + 1);
  }
  partes.push(resto);
  for (const parte of partes) {
    const url = `https://api.callmebot.com/whatsapp.php?phone=${TELEFONO}&apikey=${encodeURIComponent(clave)}&text=${encodeURIComponent(parte)}`;
    const r = await fetch(url);
    const cuerpo = (await r.text()).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 200);
    console.log(`WhatsApp: HTTP ${r.status} ${cuerpo.replace(clave, '***')}`);
    if (partes.length > 1) await new Promise((ok) => setTimeout(ok, 5000));
  }
}

(async () => {
  const args = process.argv.slice(2);
  if (args[0] === '--prueba') {
    guardarNota('*Distrito Cerámicos*\n✅ Prueba del aviso por mail: si te llegó este mail, los avisos de cambios del proveedor ya están funcionando.');
    await enviar('*Distrito Cerámicos*\n✅ Prueba del aviso diario: si te llegó este mensaje, los avisos de cambios de precios ya están funcionando.');
    return;
  }
  if (args[0] === '--error') {
    guardarNota(`*Distrito Cerámicos*\n⚠️ Hoy no se pudieron actualizar los precios: ${args[1] || 'falló la lectura del proveedor'}.\nLa página sigue con los precios de ayer. Mañana se vuelve a intentar solo.`);
    await enviar(`*Distrito Cerámicos*\n⚠️ Hoy no se pudieron actualizar los precios: ${args[1] || 'falló la lectura del proveedor'}.\nLa página sigue con los precios de ayer. Mañana se vuelve a intentar solo.`);
    return;
  }
  const leer = (f) => { const d = JSON.parse(fs.readFileSync(f, 'utf8')); return d.productos.map((p) => ({ ...p, _final: !!d.precio_final })); };
  const mensaje = armarMensaje(leer(args[0]), leer(args[1]));
  if (!mensaje) { console.log('Sin cambios hoy: no se manda aviso.'); return; }
  guardarNota(armarMensaje(leer(args[0]), leer(args[1]), Infinity));
  await enviar(mensaje);
})().catch((e) => { console.error('No se pudo mandar el aviso:', e.message); });

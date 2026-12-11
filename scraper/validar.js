// Frena la actualización si el scraper trajo muchos menos productos que la vez anterior
// (por ejemplo si el sitio del proveedor estaba caído o cambió). Así no se publica un catálogo vacío.
const fs = require('fs');
const [anterior, nuevo] = process.argv.slice(2).map((f) => JSON.parse(fs.readFileSync(f, 'utf8')).productos);
const porCod = Object.fromEntries(anterior.map((p) => [p.codigo, p]));
const cambios = nuevo.filter((p) => porCod[p.codigo] && porCod[p.codigo].precio !== p.precio).length;
const nuevos = nuevo.filter((p) => !porCod[p.codigo]).length;
console.log(`Antes: ${anterior.length} · Ahora: ${nuevo.length} · Precios cambiados: ${cambios} · Productos nuevos: ${nuevos}`);
if (nuevo.length < anterior.length * 0.8) {
  console.error('Se leyeron muchos menos productos que antes: no se actualiza para no romper el catálogo.');
  process.exit(1);
}

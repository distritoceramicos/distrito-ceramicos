"""Compara la lista de 'Pedidos x código de artículo' con el catálogo actual.
Muestra SOLO cantidades, códigos y nombres de productos: nunca precios
(el registro de GitHub es público y los precios de costo son privados)."""
import sys, re, json, html, pathlib, collections
f = next(pathlib.Path(sys.argv[1]).glob('*inicioUnificado*'))
t = re.sub(r'(?is)<(script|style)\b.*?</\1>', '', f.read_bytes().decode('latin-1'))
def limpio(x): return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split())
filas = []
for tr in re.findall(r'(?is)<tr\b[^>]*>(.*?)</tr>', t):
    celdas = [limpio(c) for c in re.findall(r'(?is)<t[dh]\b[^>]*>(.*?)</t[dh]>', tr)]
    if celdas and re.fullmatch(r'\d{4,6}', celdas[0] or ''): filas.append(celdas)
print('Filas con código:', len(filas))
print('Columnas por fila:', collections.Counter(len(c) for c in filas).most_common(5))
ejemplo = next((tr for tr in re.findall(r'(?is)<tr\b[^>]*>.*?</tr>', t) if re.search(r'>\s*\d{5}\s*<', tr)), '')
print('Estructura de una fila (números tapados):', re.sub(r'\d', '#', re.sub(r'\s+', ' ', ejemplo))[:900])
cat = {p['codigo']: p for p in json.load(open('productos.json'))['productos']}
cods = [c[0].zfill(5) for c in filas]
en = [c for c in cods if c in cat]
print('Códigos distintos:', len(set(cods)), '| en el catálogo actual:', len(set(en)), '| catálogo actual:', len(cat))
disp = collections.Counter()
for c in filas:
    v = c[4] if len(c) > 4 else ''
    disp['cero' if re.fullmatch(r'0+([.,]0+)?', v) else ('vacío' if not v else 'con stock')] += 1
print('Cantidad disponible:', dict(disp))
print('Ejemplos de "Cant.disponible" (formato):', [re.sub(r'\d', '#', c[4]) for c in filas[:8] if len(c) > 4])
print('Ejemplos de "Cant. pedida" (formato):', [re.sub(r'\d', '#', c[2]) for c in filas[:8] if len(c) > 2])
nuevos = [c for c in filas if c[0].zfill(5) not in cat]
print('\nNo están en el catálogo actual (primeros 40):')
for c in nuevos[:40]: print('  ', c[0], '|', c[1][:80])
cal = collections.Counter(('1ra' if re.search(r'\b1(ra|°|º)\b|primera', c[1], re.I) else '2da' if re.search(r'\b2(da|°|º)\b|segunda', c[1], re.I) else 'sin dato') for c in filas)
print('Calidad según descripción:', dict(cal))
falt = [p for k, p in cat.items() if k not in set(cods)]
print('\nEn el catálogo actual pero NO en pedidos:', len(falt), '| por categoría:', collections.Counter(p['categorias'][0] if p['categorias'] else '-' for p in falt).most_common(12))

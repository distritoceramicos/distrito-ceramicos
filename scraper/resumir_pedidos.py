"""Muestra SOLO la estructura de las páginas de productos (nombres de casilleros,
encabezados de columnas, direcciones de enlaces), sin textos ni números:
nada de precios, nombres ni historial de pedidos (el registro de GitHub es público).
La portada y la página de inicio de la cuenta no se muestran."""
import sys, re, pathlib, html
TAG = re.compile(r'<(a|form|input|select|button|table|th|iframe|frame|textarea)\b([^>]*)>', re.I)
ATR = re.compile(r'\b(href|action|name|id|type|method|src|onclick|onchange|value)\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+)', re.I)
def tapar(s): return re.sub(r'\d+', '#', s)
for f in sorted(pathlib.Path(sys.argv[1]).iterdir()):
    if f.name[:2] in ('00', '01') or f.suffix != '.html': continue
    t = re.sub(r'(?is)<(script|style)\b.*?</\1>', '', f.read_bytes().decode('latin-1'))
    print(f'\n######## {f.name}')
    vistos = {}
    for m in TAG.finditer(t):
        k = m.group(1).lower() + ' ' + ' '.join(f'{a}={(v if "coleccion" in v.lower() else tapar(v))[:90]}' for a, v in ATR.findall(m.group(2)))
        vistos[k] = vistos.get(k, 0) + 1
    for k, n in list(vistos.items())[:200]: print(f'{n:4d}x {k}')
    ths = [tapar(' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split()))[:40] for x in re.findall(r'(?is)<th\b[^>]*>(.*?)</th>', t)]
    print('--- columnas:', ' | '.join(dict.fromkeys(ths)))
    fm = re.search(r'(?is)<form\b.*?</form>', t)
    if fm and 'busqueda' in f.name.lower():
        print('--- formulario:', tapar(' '.join(re.sub(r'<(?!input|label|option|select)[^>]+>', ' ', fm.group(0)).split()))[:1500])

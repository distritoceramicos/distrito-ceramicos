"""Lee la ficha (detalleDelArticulo.asp) de los artículos indicados en la página de pedidos (SOLO LECTURA)
y guarda SOLO datos que después se publican: m² por unidad, foto, medida y descripción.
Nunca precios ni stock. Uso: python scraper/fichas_pedidos.py salida.json carpeta_fotos cod1 cod2 ...
(o con la lista de códigos en un archivo: @archivo.txt)
Con --faltantes: lee solo las fichas que todavía no están en salida.json, de los artículos de 1ra
de pedidos.json que no están en la web del proveedor (productos.json). Lo ya leído se conserva."""
import sys, re, json, html, io, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from pedidos import Pedidos, BASE
from PIL import Image
def limpio(x): return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split())
salida, fotos = sys.argv[1], pathlib.Path(sys.argv[2]); fotos.mkdir(parents=True, exist_ok=True)
cods = [c for a in sys.argv[3:] if a != '--faltantes' for c in (open(a[1:]).read().split() if a.startswith('@') else [a])]
datos = json.load(open(salida)) if pathlib.Path(salida).exists() else {}
if '--faltantes' in sys.argv:
    BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
    ped = json.load(open(BASE_DIR / 'pedidos.json'))['articulos']
    web = {x['codigo'] for x in json.load(open(BASE_DIR / 'productos.json'))['productos']}
    cods = [c for c, a in ped.items() if c not in web and a.get('calidad') == '1ra' and c not in datos]
print('Fichas para leer:', len(cods))
if not cods: sys.exit(0)
p = Pedidos()
for cod in cods:
    t = p.ver('detalleDelArticulo.asp', f'codArt={cod}')
    m = re.search(r'(?is)name="cantMXUnidad"[^>]*value="([^"]*)"|value="([^"]*)"[^>]*name="cantMXUnidad"', t)
    m2 = (m.group(1) or m.group(2)) if m else None
    f = re.search(r'(?i)src="(foto\.asp\?[^"]+)"', t)
    # descripción completa (en la lista de búsqueda viene cortada con "...")
    cel = [limpio(c) for c in re.findall(r'(?is)<t[dh]\b[^>]*>(.*?)</t[dh]>', t)]
    i = next((i for i, c in enumerate(cel) if c.lower().startswith('descripci') and len(c) < 15), None)
    # la ficha pone los rótulos de a pares (Cód / Descripción) y después los valores: se toma el primero que no es el código
    desc = next((c for c in cel[i + 1:i + 4] if c and not re.fullmatch(r'\d+', c) and not c.lower().startswith('calidad')), None) if i is not None else None
    d = {'m2_unidad': m2, 'descripcion': desc, 'foto': None}
    if f:
        r = p.s.get(BASE + html.unescape(f.group(1)), timeout=60); time.sleep(1)
        try:
            im = Image.open(io.BytesIO(r.content)).convert('RGB')
            d['foto_tam'] = im.size
            if max(im.size) >= 120:
                im.save(fotos / f'{cod}.jpg', 'JPEG', quality=88); d['foto'] = f'{cod}.jpg'
        except Exception as e: d['foto_error'] = type(e).__name__
    datos[cod] = d
json.dump(datos, open(salida, 'w'), ensure_ascii=False, indent=1)
print('Fichas:', len(datos), '| con m²:', sum(1 for d in datos.values() if d['m2_unidad']), '| con foto:', sum(1 for d in datos.values() if d['foto']))

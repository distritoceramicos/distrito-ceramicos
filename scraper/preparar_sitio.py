# Prepara la carpeta sitio/: copia los productos (campos necesarios) y descarga las fotos a sitio/fotos/
# Uso: python3 scraper/preparar_sitio.py
import json, pathlib, urllib.request, concurrent.futures as cf, io
from PIL import Image

BASE = pathlib.Path(__file__).resolve().parent.parent
SITIO = BASE / 'sitio'
FOTOS = SITIO / 'fotos'
FOTOS.mkdir(parents=True, exist_ok=True)

datos = json.load(open(BASE / 'productos.json'))
# Reemplazos manuales de foto: {"codigo": "ruta/o/url"}  (sólo fotos aprobadas por vos)
reemplazos_f = BASE / 'fotos_reemplazo.json'
reemplazos = json.load(open(reemplazos_f)) if reemplazos_f.exists() else {}

def bajar(p):
    destino = FOTOS / f"{p['codigo']}.jpg"
    if destino.exists() and p['codigo'] not in reemplazos:
        return None
    origen = reemplazos.get(p['codigo'], p['foto'])
    try:
        if origen.startswith('http'):
            with urllib.request.urlopen(origen, timeout=30) as r: b = r.read()
        else:
            b = (BASE / origen).read_bytes()
        im = Image.open(io.BytesIO(b)).convert('RGB')
        im.save(destino, 'JPEG', quality=88)
        return None
    except Exception as e:
        return f"{p['codigo']}: {e}"

with cf.ThreadPoolExecutor(12) as ex:
    errores = [e for e in ex.map(bajar, datos['productos']) if e]

campos = ['codigo', 'nombre', 'descripcion', 'tipo', 'marca', 'medida', 'calidad', 'unidad_venta',
          'm2_por_caja', 'unidad_medida', 'cantidad_por_unidad', 'precio', 'precio_por_m2', 'promocion_porcentaje', 'categorias']
# Filtros del proveedor (estilo, color, textura, tránsito...), leídos por scraper/filtros.js
filtros_f = BASE / 'filtros.json'
filtros = json.load(open(filtros_f))['productos'] if filtros_f.exists() else {}
salida = []
for p in datos['productos']:
    r = {k: p.get(k) for k in campos}
    if filtros.get(p['codigo']): r['filtros'] = filtros[p['codigo']]
    r['foto'] = f"fotos/{p['codigo']}.jpg"
    salida.append(r)
json.dump({'fecha': datos['fecha'], 'productos': salida}, open(SITIO / 'productos.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(f"{len(salida)} productos -> sitio/productos.json; fotos en sitio/fotos ({len(list(FOTOS.glob('*.jpg')))}); errores: {errores or 'ninguno'}")

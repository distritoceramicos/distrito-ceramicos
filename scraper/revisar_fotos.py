# Descarga cada foto y detecta rotas o de baja resolución. Genera fotos_revision.json
import json, sys, io, urllib.request, concurrent.futures as cf, pathlib
from PIL import Image, ImageStat
BASE = pathlib.Path(__file__).resolve().parent.parent
CACHE = pathlib.Path(sys.argv[1])
P = json.load(open(BASE / 'productos.json'))['productos']
MIN_LADO = 400  # px: debajo de esto se considera baja calidad

def revisar(p):
    f = CACHE / (p['codigo'] + '.img')
    try:
        if not f.exists():
            with urllib.request.urlopen(p['foto'], timeout=30) as r: f.write_bytes(r.read())
        b = f.read_bytes()
        im = Image.open(io.BytesIO(b)); im.load()
        w, h = im.size
        problemas = []
        if min(w, h) < MIN_LADO: problemas.append(f'baja resolución {w}x{h}')
        if len(b) < 8000: problemas.append(f'archivo muy liviano ({len(b)//1024} KB)')
        st = ImageStat.Stat(im.convert('L'))
        if st.stddev[0] < 6: problemas.append('imagen casi vacía/uniforme')
        return dict(codigo=p['codigo'], nombre=p['nombre'], marca=p['marca'], w=w, h=h, kb=len(b)//1024, problemas=problemas, foto=p['foto'])
    except Exception as e:
        return dict(codigo=p['codigo'], nombre=p['nombre'], marca=p['marca'], problemas=[f'rota/no descarga: {e}'], foto=p['foto'])

with cf.ThreadPoolExecutor(12) as ex: res = list(ex.map(revisar, P))
malas = [r for r in res if r['problemas']]
json.dump(malas, open(BASE / 'fotos_revision.json', 'w'), ensure_ascii=False, indent=2)
print(f'{len(res)} fotos revisadas, {len(malas)} con problemas')
import collections
print(collections.Counter(pr.split(' ')[0] + ' ' + pr.split(' ')[1] for r in malas for pr in r['problemas']))

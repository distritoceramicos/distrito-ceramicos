# Prepara la carpeta sitio/: copia los productos (campos necesarios) y descarga las fotos a sitio/fotos/
# Uso: python3 scraper/preparar_sitio.py
import json, re, pathlib, urllib.request, concurrent.futures as cf, io
from pathlib import Path as Path_
from PIL import Image

BASE = pathlib.Path(__file__).resolve().parent.parent
SITIO = BASE / 'sitio'
FOTOS = SITIO / 'fotos'
FOTOS.mkdir(parents=True, exist_ok=True)

datos = json.load(open(BASE / 'productos.json'))
# Reemplazos manuales de foto: {"codigo": "ruta/o/url"}  (sólo fotos aprobadas por vos)
reemplazos_f = BASE / 'fotos_reemplazo.json'
reemplazos = json.load(open(reemplazos_f)) if reemplazos_f.exists() else {}

# publicidades y logos revisados a mano (se reconocen por su huella)
DESCARTADAS = set(json.load(open(BASE / 'scraper' / 'fotos_descartadas.json'))['huellas'])

def huella(im):
    g = im.convert('L').resize((9, 8))
    px = list(g.tobytes())
    return ''.join('1' if px[r * 9 + c] > px[r * 9 + c + 1] else '0' for r in range(8) for c in range(8))

# Se compara "parecido" (no idéntico): la misma publicidad guardada con otra calidad igual se reconoce.
def descartada(h):
    return any(sum(a != b for a, b in zip(h, d)) <= 4 for d in DESCARTADAS)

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
        if descartada(huella(im)): return None  # foto genérica/publicidad del proveedor: no se guarda
        im.save(destino, 'JPEG', quality=88)
        return None
    except Exception as e:
        return f"{p['codigo']}: {e}"

with cf.ThreadPoolExecutor(12) as ex:
    errores = [e for e in ex.map(bajar, datos['productos']) if e]

campos = ['codigo', 'nombre', 'descripcion', 'tipo', 'marca', 'medida', 'calidad', 'unidad_venta',
          'm2_por_caja', 'unidad_medida', 'cantidad_por_unidad', 'precio', 'precio_por_m2', 'promocion_porcentaje', 'categorias']
# Fotos extra de la ficha de cada producto (scraper/fotos_extra.js): se bajan achicadas a sitio/fotos/extra/
# y se descartan las muy chicas y los logos de marca (la misma imagen repetida en muchos productos).
EXTRA = FOTOS / 'extra'
EXTRA.mkdir(exist_ok=True)
extra_f = BASE / 'fotos_extra.json'
extras = json.load(open(extra_f))['productos'] if extra_f.exists() else {}
MIN_LADO, MAX_LADO, LOGO_MIN_PRODUCTOS = 200, 1000, 10
def bajar_extra(url):
    nombre = url.rstrip('/').split('/')[-1].split('?')[0].rsplit('.', 1)[0] + '.jpg'
    destino = EXTRA / nombre
    try:
        if not destino.exists():
            with urllib.request.urlopen(url, timeout=30) as r: b = r.read()
            im = Image.open(io.BytesIO(b)).convert('RGB')
            if max(im.size) < MIN_LADO:
                return url, None, None
            im.thumbnail((MAX_LADO, MAX_LADO))
            im.save(destino, 'JPEG', quality=82, optimize=True, progressive=True)
        im = Image.open(destino)
        if max(im.size) < MIN_LADO:
            return url, None, None
        return url, f'fotos/extra/{nombre}', huella(im)
    except Exception as e:
        return url, None, None

urls = sorted({u for l in extras.values() for u in l})
with cf.ThreadPoolExecutor(12) as ex:
    bajadas = {u: (ruta, h) for u, ruta, h in ex.map(bajar_extra, urls)}
# logos/publicidades: los de la lista, o la misma imagen en 10 productos o más (casi siempre una publicidad)
from collections import defaultdict
prods_por_huella = defaultdict(set)
for c, l in extras.items():
    for u in l:
        ruta, h = bajadas.get(u, (None, None))
        if h: prods_por_huella[h].add(c)
logos = {h for h, cs in prods_por_huella.items() if len(cs) >= LOGO_MIN_PRODUCTOS or descartada(h)}
fotos_extra = {}
for c, l in extras.items():
    vistas, lista = set(), []
    for u in l:
        ruta, h = bajadas.get(u, (None, None))
        if ruta and h not in logos and h not in vistas:
            vistas.add(h); lista.append(ruta)
    if lista: fotos_extra[c] = lista
# se borran las fotos extra que no se muestran (también logos y publicidades: no deben quedar publicadas)
usadas = {Path_(r).name for l in fotos_extra.values() for r in l}
for f_ in EXTRA.glob('*.jpg'):
    if f_.name not in usadas: f_.unlink()
print(f"Fotos extra: {sum(map(len, fotos_extra.values()))} en {len(fotos_extra)} productos; descartados {len(logos)} logos")

# Filtros del proveedor (estilo, color, textura, tránsito...), leídos por scraper/filtros.js
filtros_f = BASE / 'filtros.json'
filtros = json.load(open(filtros_f))['productos'] if filtros_f.exists() else {}
# Enlaces a la página oficial del fabricante (enlaces_fabricante.json, revisados a mano)
enl_f = BASE / 'enlaces_fabricante.json'
enlaces = json.load(open(enl_f))['productos'] if enl_f.exists() else {}
# Nombres de marca mal escritos en el catálogo del proveedor. Se corrigen SOLO en lo que ve el cliente
# (sitio/productos.json). El productos.json de la raíz queda tal cual lo escribe el proveedor, y los precios
# y artículos nuevos se siguen por el código del producto, así que la corrección no los afecta.
MARCAS_CORREGIDAS = {'Embraco': 'Embramaco', 'Cerámica Albedi / Cerámica Paz': 'Cerámica Alberdi / Cerámica Paz'}
# Venta por metro lineal: marcas cuyas varillas/zócalos el cliente pide en metros y la página calcula cuántas tiras son.
MARCAS_METRO_LINEAL = {'Atrim'}
def largo_tira(r):
    """Largo en metros de cada tira, según el proveedor (unidad ML y largo por pieza). Si la medida dice un largo
    menor (ej. 2450 mm contra 2,5 m), se usa el menor para no quedarse corto. None si no se vende por metro."""
    if r.get('marca') not in MARCAS_METRO_LINEAL: return None
    med = (r.get('medida') or '').upper().replace(',', '.')
    nums = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', med)]
    del_medida = None
    if nums and max(nums) >= 900: del_medida = max(nums) / 1000          # milímetros (2440, 2500, 1000)
    elif re.fullmatch(r'[\d.]+X275X[\d.]+', med) and re.search(r'\b(inicio|final)\b', (r.get('nombre') or '').lower()):
        del_medida = 2.75                                                  # molduras Epsilon Wide: 275 cm
    prov = None
    if (r.get('unidad_medida') or '').upper().startswith('ML'):
        try: prov = float(r.get('cantidad_por_unidad') or 0) or None
        except ValueError: prov = None
    largos = [x for x in (prov, del_medida) if x]
    if not largos: return None
    if 'led' in (r.get('nombre') or '').lower() and 'tira' in (r.get('nombre') or '').lower(): return None  # rollo de luz, no varilla
    return round(min(largos), 3)

# Página de pedidos del proveedor (scraper/pedidos.py): tus precios reales y el stock.
# - Producto de la web que está en pedidos: precio de pedidos (por unidad de venta) y, si no hay stock, "agotado".
# - Producto de la web que NO está en pedidos: queda a la vista con "Consultar precio" (sin precio ni carrito).
# - Solo productos de 1ra calidad.
ped_f = BASE / 'pedidos.json'
pedidos = json.load(open(ped_f))['articulos'] if ped_f.exists() else None

salida = []
for p in datos['productos']:
    r = {k: p.get(k) for k in campos}
    if pedidos is not None:
        a = pedidos.get(p['codigo'])
        if (a['calidad'] if a else r.get('calidad')) != '1ra': continue
        if a and a.get('precio'):
            r['precio'] = a['precio']
            r['precio_por_m2'] = round(a['precio'] / r['m2_por_caja'], 2) if r.get('m2_por_caja') else None
            r['promocion_porcentaje'] = None
            if a.get('agotado'): r['agotado'] = True
        else:
            r['precio'] = r['precio_por_m2'] = r['promocion_porcentaje'] = None
            r['consultar'] = True
    # Se quitan espacios de más (el proveedor escribe "Roca " y "F.V. "), si no el filtro por marca no los encuentra.
    if r.get('marca'): r['marca'] = ' '.join(r['marca'].split())
    if r.get('marca') in MARCAS_CORREGIDAS: r['marca'] = MARCAS_CORREGIDAS[r['marca']]
    ml = largo_tira(r)
    if ml: r['ml'] = ml
    if filtros.get(p['codigo']): r['filtros'] = filtros[p['codigo']]
    if fotos_extra.get(p['codigo']): r['fotos_extra'] = fotos_extra[p['codigo']]
    if enlaces.get(p['codigo']): r['fab'] = enlaces[p['codigo']]
    r['foto'] = f"fotos/{p['codigo']}.jpg"
    salida.append(r)
# Productos que están solo en la página de pedidos (no en la web del proveedor): foto y m² de su ficha
# (fichas_pedidos.json, scraper/fichas_pedidos.py) y categoría/marca copiadas del producto más parecido.
fich_f = BASE / 'fichas_pedidos.json'
if pedidos is not None and fich_f.exists():
    import sys; sys.path.insert(0, str(BASE / 'scraper'))
    from nuevos_pedidos import armar
    nuevos, salteados = armar(pedidos, json.load(open(fich_f)), datos['productos'])
    for r in nuevos:
        r.pop('_parecido_a', None); r.pop('origen', None)
        if r.get('marca') in MARCAS_CORREGIDAS: r['marca'] = MARCAS_CORREGIDAS[r['marca']]
        ml = largo_tira(r)
        if ml: r['ml'] = ml
        if enlaces.get(r['codigo']): r['fab'] = enlaces[r['codigo']]
        r['foto'] = f"fotos/{r['codigo']}.jpg"
        r['solo_pedidos'] = True
        if not r.get('agotado'): r.pop('agotado', None)
        salida.append(r)
    print(f"Solo en pedidos: {len(nuevos)} agregados; salteados: {len(salteados)}")
# Filtros revisados (filtros_completados.json): "Uso" (piso / pared / exterior) de la página del fabricante,
# del proveedor o del nombre; y Color/Estilo/Textura que el proveedor no trae (sacados del nombre).
# Productos que el proveedor deja en "Otros" pero cuyo tipo dice claramente qué son:
# se ubican en la misma categoría que el resto de los productos de ese tipo.
OTROS_POR_TIPO = [
    (r'^VANITORY', 'Muebles de baño'),
    (r'^(BACHAS PARA BAÑO|MESADAS PARA BAÑO|INODORO)', 'Sanitarios'),
    (r'^(CORTADORA|GUIAS)', 'Complementos de instalación'),
    (r'LEVER', 'Griferías'),
    (r'^HIDROMASAJE', 'Hidromasajes'),
    (r'^PILETAS? ', 'Piletas y bachas'),
    (r'^(ADHESIVOS|LIMPIADOR)', 'Adhesivos y pastinas'),
    (r'^REFRACTARIOS', 'Refractarios'),
    (r'^(VARILLAS|PROTECTOR )', 'Piezas de terminación'),
]
for r in salida:
    if r.get('categorias') == ['Otros']:
        for rx, cat_ in OTROS_POR_TIPO:
            if re.search(rx, (r.get('tipo') or '').strip().upper()):
                r['categorias'] = [cat_]
                break

# Porcelanato o cerámica: solo si lo dice el proveedor o la página oficial del fabricante (material_fabricante.json).
# - Web del proveedor: su categoría vale, salvo que el fabricante diga otra cosa.
# - Solo en pedidos: vale si la descripción de pedidos dice PORCE/PORCELANICO, o lo que diga el fabricante.
# Si nadie lo dice o se contradicen: va a "Otros revestimientos", sin decir el material.
SIN_MATERIAL = 'Otros revestimientos'
mf_f = BASE / 'material_fabricante.json'
mat_fab = json.load(open(mf_f))['productos'] if mf_f.exists() else {}
A_CAT = {'Porcelanato': 'Porcelanatos', 'Cerámica': 'Cerámicos'}
sin_mat = 0
for r in salida:
    cats = r.get('categorias') or []
    if not cats or cats[0] not in A_CAT.values(): continue
    fab = (mat_fab.get(r['codigo']) or {}).get('material')
    if r.get('solo_pedidos'):
        d_ = ((pedidos or {}).get(r['codigo']) or {}).get('descripcion') or ''
        prov = 'Porcelanato' if re.search(r'\bPORCE|PORCELANICO|PORCELANATO', d_.upper()) else None
    else:
        prov = 'Porcelanato' if cats[0] == 'Porcelanatos' else 'Cerámica'
    if (prov and fab and prov != fab) or not (prov or fab):
        r['categorias'] = [SIN_MATERIAL] + cats[1:]
        r['tipo'] = ''
        sin_mat += 1
    elif r.get('solo_pedidos') and not prov and A_CAT[fab] != cats[0]:
        r['categorias'] = [A_CAT[fab]] + cats[1:]
        r['tipo'] = 'Porcelanato' if fab == 'Porcelanato' else 'Cerámico'
print(f"Sin dato seguro de porcelanato/cerámica (van a '{SIN_MATERIAL}'): {sin_mat}")

fc_f = BASE / 'filtros_completados.json'
completados = json.load(open(fc_f))['productos'] if fc_f.exists() else {}
for r in salida:
    c_ = completados.get(r['codigo'])
    if not c_: continue
    if c_.get('Uso'): r['uso'] = c_['Uso']
    fil = dict(r.get('filtros') or {})
    for g in ('Color', 'Estilo', 'Textura'):
        if c_.get(g) and not fil.get(g): fil[g] = c_[g]
    if fil: r['filtros'] = fil
# Lo que marcó el dueño a mano (marcado_dueno.json): manda sobre todo lo demás.
md_f = BASE / 'marcado_dueno.json'
marcado = json.load(open(md_f))['productos'] if md_f.exists() else {}
USO_D = {'Piso y pared': ['Pared', 'Piso'], 'Solo pared': ['Pared'], 'Solo piso': ['Piso']}
for r in salida:
    m_ = marcado.get(r['codigo'])
    if not m_: continue
    cats = r.get('categorias') or []
    if m_.get('material') and cats and cats[0] in ('Porcelanatos', 'Cerámicos', SIN_MATERIAL):
        r['categorias'] = [A_CAT[m_['material']]] + cats[1:]
        r['tipo'] = 'Porcelanato' if m_['material'] == 'Porcelanato' else 'Cerámico'
    if m_.get('uso'):
        r['uso'] = USO_D[m_['uso']] + (['Exterior'] if 'Exterior' in (r.get('uso') or []) else [])
# Línea Tendenza de Cañuelas: se muestra como "Cerámica Cañuelas / Tendenza" (pedido del dueño).
for r in salida:
    if r.get('marca') == 'Cerámica Cañuelas' and re.match(r'tendenza\b', r.get('nombre') or '', re.I):
        r['marca'] = 'Cerámica Cañuelas / Tendenza'
# Productos propios (de otros proveedores) de la planilla del dueño: propios.json (scraper/propios.py).
pr_f = BASE / 'propios.json'
ya = {r['codigo'] for r in salida}
n_pr = 0
for r in (json.load(open(pr_f))['productos'] if pr_f.exists() else []):
    if r['codigo'] in ya: print(f"Producto propio {r['codigo']}: el código ya existe, no se agrega"); continue
    r['foto'] = f"fotos/{r['codigo']}.jpg"
    salida.append(r); n_pr += 1
print(f"Productos propios agregados: {n_pr}")
# Fotos principales: si falta o es la foto genérica/publicidad del proveedor (con su nombre), NUNCA se publica.
# Se usa la primera foto extra del producto, o si no tiene, el dibujo "Foto no disponible".
sin_foto = 0
for r in salida:
    archivo = SITIO / r['foto']
    mala = True
    if archivo.exists():
        try: mala = descartada(huella(Image.open(archivo)))
        except Exception: pass
    if mala:
        if archivo.exists(): archivo.unlink()
        ex_ = r.get('fotos_extra') or []
        r['foto'] = ex_.pop(0) if ex_ else 'sin-foto.jpg'
        if not ex_: r.pop('fotos_extra', None)
        sin_foto += 1
# (también las que quedaron guardadas de productos que hoy no se muestran)
for f_ in FOTOS.glob('*.jpg'):
    try:
        if descartada(huella(Image.open(f_))): f_.unlink()
    except Exception: pass
print(f"Fotos genéricas del proveedor reemplazadas: {sin_foto}")
# Con la página de pedidos, todos los precios que se publican ya son de venta (con tu margen):
# la página y los avisos no le vuelven a sumar el margen.
json.dump({'fecha': datos['fecha'], 'precio_final': pedidos is not None, 'productos': salida}, open(SITIO / 'productos.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(f"{len(salida)} productos -> sitio/productos.json; fotos en sitio/fotos ({len(list(FOTOS.glob('*.jpg')))}); errores: {errores or 'ninguno'}")

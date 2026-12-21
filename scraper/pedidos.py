"""Lee la lista de artículos de la página de pedidos del proveedor (SOLO LECTURA).
Entra con usuario y clave (secretos de GitHub) y recorre el buscador de artículos
página por página, despacio. Nunca agrega al carrito, ni hace pedidos, ni cambia
nada de la cuenta: solo abre busqueda.asp (y, si se pide, detalleDelArticulo.asp).
Uso: python scraper/pedidos.py salida.json"""
import os, sys, re, json, time, html, pathlib, urllib.parse, requests

BASE = 'http://pedidos.laplataceramicos.com/'
PERMITIDAS = ('busqueda.asp', 'detalleDelArticulo.asp', 'foto.asp')   # las únicas páginas que se abren

def limpio(x): return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split())
def numero(s):
    s = s.strip().replace('.', '').replace(',', '.') if ',' in s else s.strip()
    try: return float(s)
    except ValueError: return None

class Pedidos:
    def __init__(self):
        u, c = os.environ.get('PEDIDOS_USUARIO'), os.environ.get('PEDIDOS_CLAVE')
        if not u or not c: sys.exit('Faltan los secretos PEDIDOS_USUARIO / PEDIDOS_CLAVE')
        self.s = requests.Session(); self.s.headers['Accept-Language'] = 'es-AR'
        self.s.get(BASE, timeout=30)
        r = self.s.post(BASE + 'Login.asp', data={'usuario': u, 'clave': c, 'submit': 'Ingresar'}, timeout=30)
        if 'logout.asp' not in r.text: sys.exit('No se pudo entrar a la página de pedidos (¿usuario o clave?)')
    def ver(self, archivo, consulta=None, **params):
        assert archivo in PERMITIDAS
        if consulta is not None: archivo, params = archivo + '?' + consulta, None
        for intento in range(4):
            try:
                time.sleep(1.5)
                r = self.s.get(BASE + archivo, params=params, timeout=60)
                r.encoding = 'latin-1'; self.ultima = r; return r.text
            except requests.RequestException:
                time.sleep(10 * (intento + 1))
        raise RuntimeError('La página de pedidos no responde')

def leer_lista(p, busqueda='%'):
    articulos, pag, vacias = {}, 1, 0
    while pag < 2000:
        b = urllib.parse.quote(busqueda)
        # la cuenta está configurada para mostrar 5000 artículos por página: normalmente alcanza con la 1ra
        t = (p.ver('busqueda.asp', f'valorABuscar={b}&selector=articulos&submit=Buscar') if pag == 1 else
             p.ver('busqueda.asp', f'pagina={pag}&valorABuscar={b}&selector=articulos'))
        nuevos = 0
        for tr in re.findall(r'(?is)<tr\b[^>]*>(.*?)</tr>', t):
            if 'detalleDelArticulo' not in tr: continue
            c = [limpio(x) for x in re.findall(r'(?is)<td\b[^>]*>(.*?)</td>', tr)]
            if len(c) < 9 or not re.fullmatch(r'\d{3,6}', c[0]): continue
            cod = c[0].zfill(5)
            if cod in articulos: continue
            articulos[cod] = {'codigo': cod, 'descripcion': c[1], 'precio': numero(c[2]),
                              'cant_d': numero(c[3]), 'cant_dm': numero(c[4]), 'unidad': c[5],
                              'proveedor': c[6], 'medida': c[7], 'calidad': c[8]}
            nuevos += 1
        if nuevos == 0:
            vacias += 1
            if vacias >= 2: break
        else: vacias = 0
        pag += 1
    return articulos, pag

def margen():
    """El margen de sitio/config.js (ej. margen: 8 -> 8 %)."""
    cfg = (pathlib.Path(__file__).resolve().parent.parent / 'sitio' / 'config.js').read_text()
    m = re.search(r'^\s*margen:\s*([\d.]+)', cfg, re.M)
    return float(m.group(1)) if m else 0.0

def venta(costo):
    # el repositorio es público: se guarda solo el precio de venta (el que ve el cliente), nunca tu costo
    return round(costo * (1 + margen() / 100), 2) if costo else None

if __name__ == '__main__':
    # Guarda SOLO lo que hace falta para la página: precio DE VENTA por unidad de venta, si está agotado, calidad,
    # unidad, descripción, medida y proveedor. Las cantidades de stock NO se guardan.
    salida = pathlib.Path(sys.argv[1])
    anterior = json.load(open(salida))['articulos'] if salida.exists() else {}
    p = Pedidos()
    arts, pags = leer_lista(p)
    print('Artículos leídos en la página de pedidos:', len(arts))
    if len(arts) < len(anterior) * 0.8 or not arts:
        sys.exit(f'Se leyeron muchos menos artículos que la vez anterior ({len(arts)} contra {len(anterior)}): no se actualiza.')
    # de los que no son de 1ra solo se guarda la calidad (no se venden, pero así se sabe que no hay que mostrarlos)
    out = {k: ({'precio': venta(a['precio']), 'agotado': not (a['cant_d'] or 0) > 0, 'calidad': a['calidad'], 'unidad': a['unidad'],
                'descripcion': a['descripcion'], 'medida': a['medida'], 'proveedor': a['proveedor']} if a['calidad'] == '1ra'
               else {'calidad': a['calidad']}) for k, a in sorted(arts.items())}
    # Stock de cada artículo SOLO en un archivo privado fuera del repositorio (para calcular lo más vendido).
    # Nunca se sube al repositorio público ni se muestra en los registros.
    privado = os.environ.get('STOCK_PRIVADO')
    if privado:
        stock = {k: a['cant_d'] for k, a in arts.items() if a['calidad'] == '1ra' and a['cant_d'] is not None}
        pathlib.Path(privado).parent.mkdir(parents=True, exist_ok=True)
        json.dump({'momento': time.strftime('%Y-%m-%dT%H:%M:%S'), 'stock': stock}, open(privado, 'w'))
    json.dump({'fecha': time.strftime('%Y-%m-%d'), 'precios': f'de venta (costo + {margen():g} %)', 'articulos': out}, open(salida, 'w'), ensure_ascii=False, indent=0)

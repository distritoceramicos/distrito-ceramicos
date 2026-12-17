"""Lee la lista de artículos de la página de pedidos del proveedor (SOLO LECTURA).
Entra con usuario y clave (secretos de GitHub) y recorre el buscador de artículos
página por página, despacio. Nunca agrega al carrito, ni hace pedidos, ni cambia
nada de la cuenta: solo abre busqueda.asp (y, si se pide, detalleDelArticulo.asp).
Uso: python scraper/pedidos.py salida.json"""
import os, sys, re, json, time, html, urllib.parse, requests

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
    def ver(self, archivo, consulta=None, desde=None, **params):
        assert archivo in PERMITIDAS
        # 'desde' = la página donde estaba el enlace (lo mismo que manda el navegador al tocar "siguiente")
        self.s.headers.pop('Referer', None)
        if desde: self.s.headers['Referer'] = desde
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
        # igual que la página: la 1ra vez se busca con el botón, después se usan sus enlaces de "siguiente"
        t = (p.ver('busqueda.asp', f'valorABuscar={b}&selector=articulos&submit=Buscar') if pag == 1 else
             p.ver('busqueda.asp', f'pagina={pag}&valorABuscar={b}&selector=articulos', desde=p.ultima.url))
        nuevos = 0
        if os.environ.get('DEPURAR') and pag <= 3:
            print('pag', pag, 'enlaces:', sorted(set(re.findall(r'(?i)href="(busqueda\.asp\?pagina=[^"]*)"', t))),
                  'codigos:', [m for m in re.findall(r'codArt=(\d+)', t)][:5],
                  'estado:', p.ultima.status_code, p.ultima.url.replace(BASE, ''), [h.status_code for h in p.ultima.history], len(t), 'logout' in t, 'tr:', t.lower().count('<tr'),
                  'palabras:', [w for w in ('error', 'Microsoft', 'expir', 'sesi', 'No se encontr', 'No hay') if w.lower() in t.lower()],
                  'indicador:', re.findall(r'(?is)<th\b[^>]*>\s*([\d\s]+/[\d\s]+)\s*</th>', t)[:2])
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

if __name__ == '__main__':
    p = Pedidos()
    if os.environ.get('DEPURAR'):
        for b in ('ROCA', 'PORCE'):
            a, n = leer_lista(p, b); print(b, '->', len(a), 'artículos en', n - 1, 'páginas')
    arts, pags = leer_lista(p)
    json.dump({'fecha': time.strftime('%Y-%m-%d'), 'paginas': pags, 'articulos': arts},
              open(sys.argv[1], 'w'), ensure_ascii=False, indent=0)
    print('Artículos leídos:', len(arts), 'en', pags - 1, 'páginas')

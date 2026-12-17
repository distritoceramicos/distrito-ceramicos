"""Exploración de SOLO LECTURA de la página de pedidos del proveedor.
Entra con usuario y clave (secretos de GitHub), mira las páginas indicadas
y guarda el HTML para revisarlo. Nunca agrega al carrito ni hace pedidos.
Lo que guarda se cifra antes de salir de GitHub (los precios son privados)."""
import os, sys, re, pathlib, time, urllib.parse, requests

BASE = 'http://pedidos.laplataceramicos.com/'
# Palabras que indican una acción (no solo mirar): esas páginas no se abren nunca.
PROHIBIDO = re.compile(r'agreg|carrit|confirm|envi|borr|elimin|quit|baja|alta|modific|cambi|clave|passw|salir|logout|cerrar|grabar|guardar|pedidoN|nuevo|cancel|anul', re.I)

def main():
    usuario, clave = os.environ.get('PEDIDOS_USUARIO'), os.environ.get('PEDIDOS_CLAVE')
    if not usuario or not clave:
        sys.exit('Faltan los secretos PEDIDOS_USUARIO / PEDIDOS_CLAVE')
    salida = pathlib.Path(sys.argv[1]); salida.mkdir(parents=True, exist_ok=True)
    extra = [u for u in os.environ.get('PAGINAS', '').split() if u]
    s = requests.Session(); s.headers['Accept-Language'] = 'es-AR'
    r = s.get(BASE, timeout=30); (salida/'00_portada.html').write_bytes(r.content)
    r = s.post(urllib.parse.urljoin(BASE, 'Login.asp'), data={'usuario': usuario, 'clave': clave, 'submit': 'Ingresar'}, timeout=30)
    (salida/'01_despues_login.html').write_bytes(r.content)
    (salida/'01_url.txt').write_text(r.url + '\n' + '\n'.join(x.url for x in r.history))
    for i, rel in enumerate(extra, 2):
        if PROHIBIDO.search(rel):
            (salida/f'{i:02d}_SALTEADA.txt').write_text(rel); continue
        time.sleep(2)
        x = s.get(urllib.parse.urljoin(BASE, rel), timeout=60)
        nombre = re.sub(r'[^A-Za-z0-9]+', '_', rel)[:80]
        (salida/f'{i:02d}_{nombre}.html').write_bytes(x.content)
    print('Páginas guardadas:', len(list(salida.iterdir())))

if __name__ == '__main__':
    main()

"""Muestra cómo está armada la ficha de un artículo de la página de pedidos, SIN datos privados:
solo etiquetas (rótulos cortos sin números), nombres de casilleros y direcciones de fotos.
Nunca precios, cantidades ni nombres de personas. Solo abre detalleDelArticulo.asp."""
import sys, re, html, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from pedidos import Pedidos
def limpio(x): return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split())
p = Pedidos()
for cod in sys.argv[1:]:
    t = p.ver('detalleDelArticulo.asp', f'codArt={int(cod)}')
    i = t.find(cod.lstrip('0')); t = t[max(0, i - 3000):] if i >= 0 else ''   # se salta el encabezado (nombre de usuario)
    t = re.sub(r'(?is)<(script|style)\b.*?</\1>', '', t)
    print(f'\n##### {cod} (largo {len(t)})')
    print('fotos:', sorted(set(re.findall(r'(?i)<img[^>]+src="([^"]+)"', t)))[:15])
    print('enlaces:', sorted(set(re.sub(r'\d+', '#', h) for h in re.findall(r'(?i)href="([^"]+)"', t)))[:25])
    print('casilleros:', sorted(set(re.findall(r'(?i)<(?:input|select|textarea)[^>]*name="([^"]+)"', t))))
    rot = [limpio(c) for c in re.findall(r'(?is)<t[dh]\b[^>]*>(.*?)</t[dh]>', t)]
    print('rótulos:', [r for r in dict.fromkeys(rot) if r and len(r) <= 30 and not re.search(r'\d', r)][:60])

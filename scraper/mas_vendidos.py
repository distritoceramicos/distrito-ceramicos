"""Los 10 productos de los que más stock salió en la página de pedidos (últimos 7 días).
Compara el stock de cada lectura con la anterior: si bajó, esa diferencia "salió" (lo vendió el proveedor
a todos sus clientes). Si subió (repuso), ese tramo no se cuenta.
El stock y el historial se guardan SOLO en una carpeta privada de GitHub Actions (caché), nunca en el
repositorio público ni en los registros. En el aviso solo van las cantidades que salieron (autorizado).
Uso: python scraper/mas_vendidos.py CARPETA_PRIVADA [nota.md]   (con nota.md agrega el ranking al aviso)"""
import json, sys, pathlib, datetime as dt, re

DIAS, TOP, GUARDAR_DIAS = 7, 10, 30
carpeta = pathlib.Path(sys.argv[1]); nota = sys.argv[2] if len(sys.argv) > 2 else None
BASE = pathlib.Path(__file__).resolve().parent.parent
hist_f, lect_f = carpeta / 'historial.json', carpeta / 'lectura.json'
if not lect_f.exists(): sys.exit('No hay lectura nueva del stock: no se calcula nada.')
hist = json.load(open(hist_f)) if hist_f.exists() else {'ultimo': None, 'salidas': [], 'desde': None}
lect = json.load(open(lect_f))
ahora = dt.datetime.fromisoformat(lect['momento'])
if hist['ultimo'] and hist['ultimo']['momento'] < lect['momento']:
    antes = hist['ultimo']['stock']
    for cod, n in lect['stock'].items():
        a = antes.get(cod)
        if a is not None and n < a:
            hist['salidas'].append([lect['momento'][:10], cod, round(a - n, 2)])
if not hist.get('desde'): hist['desde'] = lect['momento'][:10]
hist['ultimo'] = lect
corte = (ahora - dt.timedelta(days=GUARDAR_DIAS)).date().isoformat()
hist['salidas'] = [s for s in hist['salidas'] if s[0] >= corte]
json.dump(hist, open(hist_f, 'w'))
lect_f.unlink()
print('Historial de salidas actualizado (registros:', len(hist['salidas']), ')')

if nota:
    desde7 = (ahora - dt.timedelta(days=DIAS)).date().isoformat()
    suma = {}
    for d, cod, n in hist['salidas']:
        if d > desde7: suma[cod] = suma.get(cod, 0) + n
    sitio = {p['codigo']: p for p in json.load(open(BASE / 'sitio' / 'productos.json'))['productos']}
    ped = json.load(open(BASE / 'pedidos.json'))['articulos']
    url = re.search(r"urlCatalogo:\s*'([^']+)'", (BASE / 'sitio' / 'config.js').read_text()).group(1)
    # orden por lo que representa en plata (cantidad x precio de venta), para que no ganen siempre
    # las cosas baratas que se venden por unidad; sin precio, se ordena por cantidad al final
    def valor(c):
        pr = (sitio[c].get('precio') or (ped.get(c) or {}).get('precio') or 0)
        return (pr * suma[c], suma[c])
    top = sorted((c for c in suma if c in sitio), key=valor, reverse=True)[:TOP]
    dias = (ahora.date() - dt.date.fromisoformat(hist['desde'])).days
    lin = ['', f'## 🏆 Los {TOP} productos más vendidos en la página de pedidos (últimos {min(dias, DIAS)} días)', '']
    if dias < 1 or not top:
        lin.append('_Todavía se están juntando datos: el ranking aparece a partir de mañana._')
    else:
        if dias < DIAS: lin += [f'_Todavía hay solo {dias} día(s) de datos; desde el {DIAS}° día el ranking es de la semana completa._', '']
        for i, c in enumerate(top, 1):
            p = sitio[c]; n = suma[c]; u = ((ped.get(c) or {}).get('unidad') or p.get('unidad_venta') or '').lower()
            cant = f"{n:g} {'cajas' if u == 'caja' else 'piezas' if u == 'pieza' else u}".strip()
            if u == 'caja' and p.get('m2_por_caja'): cant += f" (≈ {n * p['m2_por_caja']:,.1f} m²)".replace(',', 'X').replace('.', ',').replace('X', '.')
            lin.append(f"{i}. **{p['nombre']}** (cód. {c}) — salieron {cant} · [ver]({url}?p={c})")
        lin += ['', '_Ordenados por lo que representan en plata (cantidad × precio), para que no ganen siempre las cosas baratas que se venden por unidad._', '', '_Es lo que vendió tu proveedor a todos sus clientes (cuánto bajó su stock), no tus ventas. Los días que repone stock ese producto no se cuenta._']
    with open(nota, 'a') as f: f.write('\n'.join(lin) + '\n')
    print('Ranking agregado al aviso.')

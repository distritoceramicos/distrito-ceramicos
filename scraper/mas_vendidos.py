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
            hist['salidas'].append([lect['momento'], cod, round(a - n, 2)])
if not hist.get('desde'): hist['desde'] = lect['momento'][:10]
hist['ultimo'] = lect
corte = (ahora - dt.timedelta(days=GUARDAR_DIAS)).date().isoformat()
hist['salidas'] = [s for s in hist['salidas'] if s[0] >= corte]
json.dump(hist, open(hist_f, 'w'))
lect_f.unlink()
print('Historial de salidas actualizado (registros:', len(hist['salidas']), ')')

if nota:
    sitio = {p['codigo']: p for p in json.load(open(BASE / 'sitio' / 'productos.json'))['productos']}
    ped = json.load(open(BASE / 'pedidos.json'))['articulos']
    url = re.search(r"urlCatalogo:\s*'([^']+)'", (BASE / 'sitio' / 'config.js').read_text()).group(1)
    dias = (ahora.date() - dt.date.fromisoformat(hist['desde'])).days

    def ranking(desde):
        suma = {}
        for m, cod, n in hist['salidas']:
            if m > desde: suma[cod] = suma.get(cod, 0) + n
        # orden por lo que representa en plata (cantidad x precio de venta), para que no ganen siempre
        # las cosas baratas que se venden por unidad
        valor = lambda c: ((sitio[c].get('precio') or (ped.get(c) or {}).get('precio') or 0) * suma[c], suma[c])
        top = sorted((c for c in suma if c in sitio), key=valor, reverse=True)[:TOP]
        lin = []
        for i, c in enumerate(top, 1):
            p = sitio[c]; n = suma[c]; u = ((ped.get(c) or {}).get('unidad') or p.get('unidad_venta') or '').lower()
            cant = f"{n:g} {'cajas' if u == 'caja' else 'piezas' if u == 'pieza' else u}".strip()
            if u == 'caja' and p.get('m2_por_caja'): cant += f" (≈ {n * p['m2_por_caja']:,.1f} m²)".replace(',', 'X').replace('.', ',').replace('X', '.')
            lin.append(f"{i}. **{p['nombre']}** (cód. {c}) — salieron {cant} · [ver]({url}?p={c})")
        return lin or ['_Sin datos todavía._']

    lin = ['', f'## 🏆 Los {TOP} más vendidos de AYER en la página de pedidos', '']
    if dias < 1:
        lin.append('_Todavía se están juntando datos: el ranking aparece a partir de mañana._')
    else:
        # desde la lectura de la mañana anterior (unas 24 h); 21 h deja afuera esa lectura aunque se atrase
        lin += ranking((ahora - dt.timedelta(hours=21)).isoformat(timespec='seconds'))
        lin += ['', f'## 📅 Los {TOP} más vendidos de la SEMANA (últimos {min(dias, DIAS)} días)', '']
        if dias < DIAS: lin += [f'_Todavía hay solo {dias} día(s) de datos; desde el {DIAS}° día es la semana completa._', '']
        lin += ranking((ahora - dt.timedelta(days=DIAS, hours=-3)).isoformat(timespec='seconds'))
        lin += ['', '_Ordenados por lo que representan en plata (cantidad × precio), para que no ganen siempre las cosas baratas que se venden por unidad._',
                '', '_Es lo que vendió tu proveedor a todos sus clientes (cuánto bajó su stock), no tus ventas. Los días que repone stock ese producto no se cuenta._']
    with open(nota, 'a') as f: f.write('\n'.join(lin) + '\n')
    print('Ranking agregado al aviso.')

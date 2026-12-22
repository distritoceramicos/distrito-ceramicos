"""Productos propios (de otros proveedores) cargados por el dueño en su planilla de Google.

Lee la pestaña «Productos» publicada como CSV (el enlace está en el secreto PLANILLA_PROPIOS, nunca en el repo),
revisa cada fila y guarda las que están bien en propios.json. La pestaña «Privado» (proveedor, costo) no se lee nunca.
Si no se puede bajar la planilla, se deja el propios.json anterior tal cual (no se borra nada de la página).
Uso: python3 scraper/propios.py [archivo_errores.md]
"""
import csv, io, json, os, re, sys, urllib.request, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
SALIDA = BASE / 'propios.json'
errores_f = sys.argv[1] if len(sys.argv) > 1 else None

CATS = {'Porcelanatos', 'Cerámicos', 'Revestimientos', 'Mallas, lápices y guardas', 'Piezas de terminación',
        'Adhesivos y pastinas', 'Niveladores', 'Complementos de instalación', 'Sanitarios', 'Griferías',
        'Accesorios de baño', 'Muebles de baño', 'Piletas y bachas', 'Mamparas', 'Hidromasajes', 'Campanas',
        'Refractarios', 'Ladrillos de vidrio'}
UNIDADES = {'caja': 'CAJA', 'pieza': 'PIEZA', 'unidad': 'UNIDAD', 'juego': 'JUEGO', 'bolsa': 'BOLSA',
            'kit': 'KIT', 'metro lineal': 'METRO', 'bidón': 'BIDON', 'bidon': 'BIDON'}
USO = {'piso y pared': ['Pared', 'Piso'], 'solo pared': ['Pared'], 'solo piso': ['Piso']}
CON_MATERIAL = {'Porcelanatos', 'Cerámicos'}


def numero(t):
    """'45.000' / '45000,50' / '$ 45.000,00' / '45,000.00' -> float. None si está vacío; ValueError si no es número."""
    t = re.sub(r'[\s$]', '', t or '')
    if not t: return None
    if ',' in t and '.' in t:
        t = t.replace('.', '').replace(',', '.') if t.rfind(',') > t.rfind('.') else t.replace(',', '')
    elif ',' in t:
        t = t.replace(',', '.')
    elif re.fullmatch(r'\d{1,3}(\.\d{3})+', t):
        t = t.replace('.', '')
    v = float(t)
    if v < 0: raise ValueError
    return v


def columna(fila, nombre):
    for k, v in fila.items():
        if k and k.replace('*', '').strip().lower() == nombre.lower(): return (v or '').strip()
    return ''


def main():
    url = os.environ.get('PLANILLA_PROPIOS', '').strip()
    if not url:
        print('Sin planilla de productos propios configurada.'); return
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'actualizador-catalogo'})
        texto = urllib.request.urlopen(req, timeout=60).read().decode('utf-8-sig')
        if texto.lstrip().startswith('<'): raise ValueError('no es CSV (¿la pestaña está publicada como CSV?)')
    except Exception as e:
        print(f'No se pudo leer la planilla de productos propios ({type(e).__name__}); se deja la lista anterior.')
        if errores_f:
            open(errores_f, 'a').write('⚠️ **Planilla de productos propios:** hoy no se pudo leer. '
                                       'La página sigue con los productos propios de la vez anterior.\n')
        return
    productos, problemas, vistos = [], [], set()
    for n, f in enumerate(csv.DictReader(io.StringIO(texto)), start=2):
        cod = columna(f, 'Código'); nombre = columna(f, 'Nombre')
        if not any((v or '').strip() for v in f.values() if isinstance(v, str)): continue
        mal = []
        cod = re.sub(r'[^A-Za-z0-9_-]', '', cod.replace(' ', '-')).upper()
        if not cod: mal.append('falta el código')
        elif cod in vistos: mal.append(f'el código {cod} está repetido')
        if not nombre: mal.append('falta el nombre')
        marca = ' '.join(columna(f, 'Marca').split())
        if not marca: mal.append('falta la marca')
        cat = columna(f, 'Categoría')
        if cat not in CATS: mal.append('falta la categoría' if not cat else f'la categoría «{cat}» no existe')
        uni = UNIDADES.get(columna(f, 'Unidad de venta').lower())
        if not uni: mal.append('falta la unidad de venta')
        try: precio = numero(columna(f, 'Precio'))
        except ValueError: precio = None; mal.append(f'el precio «{columna(f, "Precio")}» no es un número')
        try: m2 = numero(columna(f, 'm² por caja'))
        except ValueError: m2 = None; mal.append('los m² por caja no son un número')
        if uni == 'CAJA' and cat in CON_MATERIAL | {'Revestimientos'} and not m2: mal.append('faltan los m² por caja')
        estado = columna(f, 'Estado').lower()
        if estado not in ('disponible', 'agotado', 'consultar precio'): mal.append('falta el estado')
        if mal:
            problemas.append(f'- Fila {n}' + (f' ({nombre})' if nombre else '') + ': ' + ', '.join(mal) + '.')
            continue
        vistos.add(cod)
        r = {'codigo': cod, 'nombre': nombre, 'descripcion': columna(f, 'Descripción'), 'tipo': '', 'marca': marca,
             'medida': columna(f, 'Medida').upper().replace(' ', ''), 'calidad': '1ra', 'unidad_venta': uni,
             'm2_por_caja': m2 if uni == 'CAJA' and m2 else None, 'unidad_medida': 'M2' if uni == 'CAJA' and m2 else uni,
             'cantidad_por_unidad': m2 or 0, 'precio': None, 'precio_por_m2': None, 'promocion_porcentaje': None,
             'categorias': [cat], 'propio': True}
        if estado == 'consultar precio' or not precio:
            r['consultar'] = True
        else:
            r['precio'] = round(precio, 2)
            if r['m2_por_caja']: r['precio_por_m2'] = round(precio / r['m2_por_caja'], 2)
            if estado == 'agotado': r['agotado'] = True
        mat = columna(f, 'Material').lower()
        if cat in CON_MATERIAL:
            if mat == 'porcelanato': r['categorias'] = ['Porcelanatos']; r['tipo'] = 'Porcelanato'
            elif mat in ('cerámica', 'ceramica'): r['categorias'] = ['Cerámicos']; r['tipo'] = 'Cerámico'
            else: r['categorias'] = ['Otros revestimientos']
        # uso vacío = no se adivina nada por el nombre (solo lo que marcó el dueño)
        r['uso'] = USO.get(columna(f, 'Uso').lower(), [])
        link = columna(f, 'Página del fabricante')
        if re.match(r'https://', link): r['fab'] = {'fabricante': marca, 'url': link}
        productos.append(r)
    json.dump({'_explicacion': 'Productos propios de la planilla del dueño (pestaña Productos). Lo genera scraper/propios.py.',
               'productos': productos}, open(SALIDA, 'w'), ensure_ascii=False, indent=1)
    print(f'Productos propios: {len(productos)} publicados; filas con errores: {len(problemas)}')
    if problemas and errores_f:
        open(errores_f, 'a').write('📝 **Planilla de productos propios — filas que no se publicaron:**\n'
                                   + '\n'.join(problemas) + '\n\n')


if __name__ == '__main__':
    main()

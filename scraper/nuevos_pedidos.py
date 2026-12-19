"""Productos que están en la página de pedidos pero NO en la web del proveedor.
Se arman con los datos de pedidos (descripción, medida, unidad, precio, stock) y de su ficha (foto, m² por caja).
La categoría y la marca se copian del producto más parecido que ya está en el catálogo
(misma marca y línea); si no hay ninguno parecido, se deciden por palabras de la descripción.
No se inventan datos: lo que no se sabe queda vacío."""
import re

# artículos de la red del proveedor (ropa, folletos, bolsas, carteles): no son productos para vender
NO_VENTA = re.compile(r'^(MAXIS?\b|MAXI\s)', re.I)

# palabras de la descripción -> (categoría, tipo). Se revisan en este orden.
REGLAS = [
    # casos especiales primero (revisados a mano el 19/12)
    (r'PORCE.*MESADA|MESADA.*PORCE', 'Porcelanatos', 'Porcelanato'),          # placa de porcelanato para mesada
    (r'\bCONEX|\bMEZCLADOR\b|\bMANGA\b', 'Complementos de instalación', 'Herramienta / complemento'),
    (r'^F\.V\..*\bMONO\b', 'Griferías', 'Grifería'),                       # FV ... MONO BIDET = grifería, no sanitario
    (r'\bPILETON\b', 'Piletas y bachas', 'Pileta / bacha'),                 # "PILETON SIN MUEBLE" no es un mueble
    (r'^(?!.*\bPLATO\b)(?!.*\bSELLADOR\b).*(\bGRIFERIA\b|\bGRIF\.|\bDUCHA\b|\bLLAVE DE PASO\b|\bKIT SPA\b|\bCONJ\.DEC\b|\bFLEX\b)', 'Griferías', 'Grifería'),
    (r'\bTOALLERO\b|\bPORTARROLLO\b|\bPORTA ?ROLLO\b|\bPERCHA\b|\bJABONERA\b|\bPORTA ?VASO\b|\bAGARRADERA\b|\bREPISA\b|\bBARRAL\b|\bSILLA\b', 'Accesorios de baño', 'Accesorio de baño'),
    (r'\bBRAZO\b|\bMAMPARA', 'Mamparas', 'Mampara / accesorio'),
    (r'\bJUEGO \d+ PIEZAS\b|\bINODORO\b|\bBIDET\b|\bLAVATORIO\b|\bLAVAT\.|\bCOLUMNA\b(?!.*DUCHA)|\bDEPOSITO\b|\bMOCHILA\b|\bMINGITORIO\b|\bASIENTO\b|\bTAPA\b|\bMENSULA\b|\bPLATO\b', 'Sanitarios', 'Sanitario'),
    (r'\bVANITORY\b|\bMUEBLE\b|\bBOTIQUIN\b|\bANAQUEL\b|\bALACENA\b|\bDESPENSA\b|\bMESADA\b', 'Muebles de baño', 'Mueble'),
    (r'\bPILETA\b|\bPILETON\b|\bBACHA\b|\bESCURREPLATOS\b|\bCUBIERTERO\b', 'Piletas y bachas', 'Pileta / bacha'),
    (r'\bCAMPANA\b|\bEXTRACTOR\b|\bPURIFICADOR\b', 'Campanas', 'Campana / extractor'),
    (r'\bBAÑERA\b|\bHIDRO', 'Hidromasajes', 'Bañera'),
    (r'\bPASTINA\b|\bCOL\.|\bADHESIV|\bSELLADOR\b|\bMEMBRANA\b|\bPRIMER\b|\bEPOXI\b|\bMASILLA\b|\bCLAU\b', 'Adhesivos y pastinas', 'Adhesivo / pastina'),
    (r'\bLLANA\b|\bTENAZA\b|\bMAZO\b|\bESPONJA\b|\bCORTADORA\b|\bFRATACHO\b|\bRODILLERA\b|\bMANGA\b|\bMEZCLADOR\b|\bVENTOSA\b|\bSUCCION\b|\bREPUESTO\b|\bKIT INSTALACION\b|\bTEFLON\b|\bSELLAROSCAS\b|\bCONEX', 'Complementos de instalación', 'Herramienta / complemento'),
    (r'\bNIVELADOR|\bAUTONIVELANTE|\bESPACIADOR|\bPINZA\b|\bCLIP\b', 'Niveladores', 'Nivelador / espaciador'),
    (r'\bVARILLA\b|\bZOCALO\b|\bDESAGUE\b', 'Piezas de terminación', 'Pieza de terminación'),
    (r'\bMALLA\b|\bLAPIZ\b|\bGUARDA\b|\bLISTEL|\bMOSAICO\b|\bTACOS\b|\bFLECHA\b', 'Mallas, lápices y guardas', 'Malla / guarda'),
    (r'\bVINILICO\b|\bPLACA PVC\b|\bPANEL\b|\bLADRILLO DE VIDRIO\b', 'Revestimientos', 'Revestimiento'),
    (r'\bPORCE\.|\bPORCELANICO\b|\bPORCELANATO\b', 'Porcelanatos', 'Porcelanato'),
]
# marca según cómo empieza la descripción, cuando no hay un producto parecido en el catálogo
MARCAS = {'FERRUM': 'Ferrum', 'DELTA': 'Delta', 'ITAGRES': 'Itagres', 'LOIMAR': 'Loimar', 'CREGAR': 'Cregar',
          'CRETA': 'Creta', 'TENDENZA': 'Tendenza', 'IT': 'Itar', 'RICCHEZZE': 'Ricchezze', 'ALTO': 'Alto',
          'GLASSIC': 'Glassic', 'VL': 'Violini', 'SHIN': 'Shidanli', 'ROYAL': 'Royal', 'FOSHAN': 'Foshan',
          'PLUX': 'Porcelux', 'VPLUX': 'Vplux', 'JOHNSON': 'Johnson aceros', 'EMBRAMACO': 'Embramaco'}
ACENTOS = {'LAPIZ': 'lápiz', 'GRIFERIA': 'grifería', 'ZOCALO': 'zócalo', 'CERAMICA': 'cerámica', 'VINILICO': 'vinílico',
           'DEPOSITO': 'depósito', 'PORCELANICO': 'porcelánico', 'MENSULA': 'ménsula', 'BOTIQUIN': 'botiquín',
           'PILETON': 'piletón', 'DESAGUE': 'desagüe', 'HEXAGONO': 'hexágono', 'ELECTRICO': 'eléctrico',
           'ANGULO': 'ángulo', 'CALCAREO': 'calcáreo', 'PARQUET': 'parquet'}


# tipo genérico por categoría (cuando la descripción no dice nada más)
GENERICO = {'Porcelanatos': 'Porcelanato', 'Cerámicos': 'Cerámico', 'Mallas, lápices y guardas': 'Malla / guarda',
            'Piezas de terminación': 'Pieza de terminación', 'Revestimientos': 'Revestimiento', 'Sanitarios': 'Sanitario',
            'Griferías': 'Grifería', 'Accesorios de baño': 'Accesorio de baño', 'Muebles de baño': 'Mueble',
            'Piletas y bachas': 'Pileta / bacha', 'Adhesivos y pastinas': 'Adhesivo / pastina', 'Niveladores': 'Nivelador / espaciador',
            'Complementos de instalación': 'Herramienta / complemento', 'Campanas': 'Campana / extractor', 'Refractarios': 'Refractario'}


def tipo_griferia(desc):
    """'F.V.15/109 GRIFERIA ALLEGRO DUCHA CR' -> 'Grifería ducha' (solo con lo que dice la descripción)."""
    d = desc.upper()
    for pat, t in ((r'\bLAVADERO\b', 'Grifería lavadero'), (r'\bBIDET\b', 'Grifería bidet'), (r'\bBAÑERA\b|\bBAN\.', 'Grifería bañera'),
                   (r'\bDUCHA\b|DUCHAMATIC|\bDUCHADOR\b', 'Grifería ducha'), (r'\bCOCINA\b|\bCOC\.?\b', 'Grifería cocina'),
                   (r'\bLAV\b|\bLAVA?\.|\bLAVATORIO\b', 'Grifería lavatorio')):
        if re.search(pat, d): return t
    return 'Grifería'


def palabras(s):
    s = (s or '').upper().replace('PORCE.', 'PORCE ').replace('-', ' ')
    return [t for t in re.split(r'[^A-ZÑ0-9]+', s) if len(t) > 1 and not t.isdigit()]


def nombre_lindo(desc):
    """'VITE PORCE.ANTICO LIGHT GREY OUT' -> 'Vite Antico light grey out' (sin inventar nada)."""
    d = re.sub(r'\s*-E-\.?\s*$|\.+\s*$', '', desc.strip())
    d = re.sub(r'-?PORCE(LANICO)?\.?\s*', ' ', d)
    d = re.sub(r'^W\.', 'WEBER ', d)
    d = d.replace('F.V.', 'FV ').replace('S.G.', 'SG ').replace('S.C.', 'SC ').replace('VS.', 'VS ').replace('VL.', 'VL ')
    d = re.sub(r'(?<=[A-Z])-(?=[A-Z])', ' ', d)
    d = re.sub(r'(?<=[A-Z])\.(?=[A-Z0-9])', '. ', d)
    out = []
    for i, w in enumerate(d.split()):
        if re.search(r'\d', w) or w.rstrip('.,') in ('FV', 'SG', 'SC', 'VS', 'VL', 'TST', 'PVC', 'LED', 'EPS', 'II', 'III', 'CP', 'IT'):
            out.append(w)                       # códigos y siglas quedan como están
        else:
            w2 = ACENTOS.get(w.rstrip('.,'), w.lower())
            out.append(w2.capitalize() if i < 2 else w2)
    return ' '.join(out)


def con_marca(nombre, marca):
    """Si la marca es de una palabra y el nombre no la dice, se pone adelante (como en la web: 'Atrim Varilla ...')."""
    import unicodedata
    sin = lambda x: re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', x.lower()).encode('ascii', 'ignore').decode())
    m = (marca or '').split()
    if len(m) == 1 and sin(m[0])[:5] not in sin(nombre): return f'{m[0]} {nombre}'
    return nombre


def armar(pedidos, fichas, web, excluir_marcas=()):
    """pedidos: {cod: {descripcion, unidad, medida, proveedor, calidad, precio, agotado}} de la página de pedidos
    fichas: {cod: {descripcion, m2_unidad, foto}} de la ficha de cada artículo
    web: lista de productos del catálogo (de la web del proveedor), para copiar categoría, marca y tipo."""
    porcod = {p['codigo']: p for p in web}
    modelo = [(set(palabras(pedidos[c]['descripcion'])), palabras(pedidos[c]['descripcion'])[:1], porcod[c], pedidos[c])
              for c in pedidos if c in porcod]
    nuevos, salteados = [], {}
    for cod, a in pedidos.items():
        if cod in porcod: continue
        if a.get('calidad') != '1ra': salteados[cod] = 'no es 1ra'; continue
        f = fichas.get(cod) or {}
        desc = f.get('descripcion') or a['descripcion'].rstrip(' .')
        if NO_VENTA.search(desc): salteados[cod] = 'no es producto de venta'; continue
        if not f.get('foto'): salteados[cod] = 'sin foto'; continue
        T, primera = set(palabras(desc)), palabras(desc)[:1]
        mejor, puntaje = None, 0
        for S, F, w, va in modelo:
            if F != primera: continue          # solo productos de la misma marca/línea
            sc = len(T & S) / max(1, len(T | S)) + (0.2 if va['proveedor'] == a['proveedor'] else 0) + (0.1 if va['unidad'] == a['unidad'] else 0)
            if sc > puntaje: mejor, puntaje = w, sc
        regla = next(((c, t) for pat, c, t in REGLAS if re.search(pat, desc.upper())), None)
        cat_m = (mejor['categorias'] or ['Otros'])[0] if mejor else None
        TERMIN = ('Piezas de terminación', 'Mallas, lápices y guardas')
        try: m2 = float(str(f.get('m2_unidad') or '').replace(',', '.'))
        except ValueError: m2 = 0
        # El "tipo" (lo que se muestra como descripción corta) NUNCA se copia del producto parecido:
        # sale solo de las palabras de la descripción de este producto (si no, queda el genérico de su categoría).
        if regla and not (regla[0] in TERMIN and cat_m in TERMIN) and not (regla[0] == 'Porcelanatos' and cat_m == 'Porcelanatos'):
            categoria, tipo = regla                       # las palabras de la descripción mandan
        elif mejor and cat_m != 'Otros':
            categoria = cat_m                             # misma categoría que el producto parecido de la misma línea
            tipo = regla[1] if regla and regla[0] == categoria else GENERICO.get(categoria, '')
        elif a['unidad'] == 'CAJA' and m2 > 0:
            categoria, tipo = 'Cerámicos', 'Cerámico'     # se vende por caja con m²: piso o revestimiento cerámico
        else:
            categoria, tipo = 'Otros', ''
        if categoria == 'Griferías': tipo = tipo_griferia(desc)
        marca = mejor['marca'] if mejor else MARCAS.get(primera[0] if primera else '', ' '.join(a['proveedor'].replace('...', '').split()[:2]).title())
        if marca in excluir_marcas: salteados[cod] = f'marca {marca}'; continue
        caja_m2 = a['unidad'] == 'CAJA' and m2 > 0 and categoria in ('Porcelanatos', 'Cerámicos', 'Revestimientos', 'Mallas, lápices y guardas')
        nuevos.append({
            'codigo': cod, 'nombre': con_marca(nombre_lindo(desc), marca), 'descripcion': '', 'tipo': tipo, 'marca': marca,
            'medida': a.get('medida') or '', 'calidad': '1ra', 'unidad_venta': a['unidad'],
            'm2_por_caja': m2 if caja_m2 else None, 'unidad_medida': 'M2' if caja_m2 else a['unidad'],
            'cantidad_por_unidad': m2 if caja_m2 else 0, 'precio': a.get('precio'),
            'precio_por_m2': round(a['precio'] / m2, 2) if caja_m2 and a.get('precio') else None,
            'promocion_porcentaje': None, 'categorias': [categoria], 'foto': f['foto'],
            'agotado': bool(a.get('agotado')), 'origen': 'pedidos',
            '_parecido_a': mejor['codigo'] if mejor else None,
        })
    return nuevos, salteados

"""Para cada búsqueda guardada muestra solo: cuántas filas trae, hasta qué página
llega y qué valores aparecen en Unidad y Calidad. Nunca precios ni nombres de personas."""
import sys, re, html, pathlib, collections
def limpio(x): return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split())
for f in sorted(pathlib.Path(sys.argv[1]).glob('*busqueda*')):
    t = f.read_bytes().decode('latin-1')
    filas = [[limpio(c) for c in re.findall(r'(?is)<td\b[^>]*>(.*?)</td>', tr)] for tr in re.findall(r'(?is)<tr\b[^>]*>(.*?)</tr>', t) if 'detalleDelArticulo' in tr]
    pags = sorted({int(p) for p in re.findall(r'pagina=(\d+)', t)})
    print(f'\n## {f.name}: filas={len(filas)} páginas enlazadas={pags[-5:] if pags else []}')
    if filas:
        n = collections.Counter(len(r) for r in filas).most_common(1)[0][0]; print('celdas por fila:', n)
        for i in range(n):
            vals = collections.Counter(re.sub(r'\d', '#', r[i]) if i in (0,1,3,4,5) else r[i][:25] for r in filas if len(r) == n)
            if i in (2,): print(f'  col{i}: (descripciones, no se muestran)'); continue
            print(f'  col{i}:', vals.most_common(6))
    m = re.search(r'(?i)(\d+)\s*(art[ií]culos|resultados|registros)', limpio(t)); print('total mencionado:', m.group(0) if m else '-')

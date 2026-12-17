"""Arma pedidos_vista.json para la prueba: solo lo que se va a publicar
(precio de VENTA con +8 %, si está agotado o no, unidad, medida, calidad, descripción).
No guarda el precio de costo ni las cantidades de stock. Muestra en pantalla solo cantidades."""
import sys, json, collections
d = json.load(open(sys.argv[1])); MARGEN = 1.08
web = {p['codigo']: p for p in json.load(open('productos.json'))['productos']}
out = {}
for k, a in d['articulos'].items():
    out[k] = {'descripcion': a['descripcion'], 'unidad': a['unidad'], 'medida': a['medida'],
              'calidad': a['calidad'], 'proveedor': a['proveedor'],
              'precio_venta': round(a['precio'] * MARGEN, 2) if a['precio'] else None,
              'agotado': not (a['cant_d'] or 0) > 0, 'agotado_m': not (a['cant_dm'] or 0) > 0}
json.dump({'fecha': d['fecha'], 'margen': '8%', 'articulos': out}, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
A = d['articulos']
print('Total en pedidos:', len(A))
print('Calidad:', collections.Counter(a['calidad'] for a in A.values()).most_common())
print('Unidad:', collections.Counter(a['unidad'] for a in A.values()).most_common())
print('Sin precio:', sum(1 for a in A.values() if not a['precio']))
print('Agotados (cant_d=0):', sum(1 for v in out.values() if v['agotado']), '| (cant_dm=0):', sum(1 for v in out.values() if v['agotado_m']), '| distintos:', sum(1 for v in out.values() if v['agotado'] != v['agotado_m']))
en_web = [k for k in A if k in web]
print('En pedidos y en la web:', len(en_web), '| solo en pedidos:', len(A) - len(en_web), '| solo en la web:', len(set(web) - set(A)))
print('Unidad pedidos vs unidad web (coinciden en ambas):', collections.Counter((A[k]['unidad'], web[k]['unidad_venta']) for k in en_web).most_common(15))

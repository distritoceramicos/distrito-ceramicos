# Arma preview/: igual que sitio/ pero con las fotos agrupadas en hojas (para publicar como artifact)
import json, pathlib, shutil
from PIL import Image
BASE = pathlib.Path(__file__).resolve().parent.parent
S, P = BASE / 'sitio', BASE / 'preview'
shutil.rmtree(P, ignore_errors=True); (P / 'sprites').mkdir(parents=True)
for f in ['index.html', 'config.js', 'logo.png', 'logo-icono.png', 'encabezado.jpg']: shutil.copy(S / f, P / f)
d = json.load(open(S / 'productos.json'))
CELDA, COLS, FILAS = 220, 10, 10
prods = d['productos']
for h in range(0, len(prods), COLS * FILAS):
    lote = prods[h:h + COLS * FILAS]; n = h // (COLS * FILAS)
    hoja = Image.new('RGB', (CELDA * COLS, CELDA * FILAS), 'white')
    for i, p in enumerate(lote):
        im = Image.open(S / p['foto']).convert('RGB'); im.thumbnail((CELDA - 8, CELDA - 8))
        x, y = (i % COLS) * CELDA, (i // COLS) * CELDA
        hoja.paste(im, (x + (CELDA - im.width) // 2, y + (CELDA - im.height) // 2))
        p['sprite'] = [f'sprites/h{n}.jpg', i % COLS, i // COLS, COLS, FILAS]
    hoja.save(P / 'sprites' / f'h{n}.jpg', 'JPEG', quality=84)
json.dump(d, open(P / 'productos.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(list((P / 'sprites').glob('*.jpg'))), 'hojas')

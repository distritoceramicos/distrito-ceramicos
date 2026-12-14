# Catálogo web de Distrito Cerámicos

> Para el detalle de todo lo hecho y las decisiones: **NOTAS.md**. Para copias y cómo recuperar todo: **COPIA_DE_SEGURIDAD.md**.
> Página publicada: https://www.distritoceramicos.com.ar (se publica sola con GitHub Pages; los precios se actualizan todos los días).

## Qué hay en esta carpeta

| Archivo / carpeta | Para qué sirve |
|---|---|
| `productos.json` | Todos los productos sacados de ceramicoslaplata.com: nombre, medida, precio por caja (o unidad), precio por m², m² por caja, foto, marca, categoría. |
| `sitio/` | El catálogo listo para subir a internet (`index.html`, `config.js`, `productos.json`, `fotos/`). |
| `sitio/config.js` | **Tu número de WhatsApp**, el margen (%) sobre el precio del proveedor y el % de desperdicio. |
| `fotos_revision.md` | Fotos con problemas para que las revises. |
| `scraper/` | Los programas que recorren el sitio y arman todo de nuevo. |

## Antes de publicar

1. Abrí `sitio/config.js` y completá `whatsapp` (ej. `5492215551234`).
2. Si querés sumar ganancia a los precios del proveedor, poné el % en `margen`.

## Cómo publicarlo gratis

El catálogo es una página estática: se puede subir tal cual la carpeta `sitio/` a Netlify (arrastrar la carpeta en app.netlify.com/drop), GitHub Pages o cualquier hosting.
No funciona abriendo `index.html` con doble clic (el navegador bloquea la lectura de `productos.json`); para probarlo en tu compu:

```bash
cd sitio && python3 -m http.server 8000
```

y entrá a http://localhost:8000

## Actualizar precios y productos

```bash
npm install playwright   # sólo la primera vez
npx playwright install chromium   # sólo la primera vez
node scraper/scrape.js
python3 scraper/preparar_sitio.py
```

`scrape.js` recorre todas las páginas (scroll infinito) y las categorías, y reescribe `productos.json`.
`preparar_sitio.py` copia los datos al sitio y descarga las fotos nuevas.

## Cambiar una foto

Creá `fotos_reemplazo.json` con `{"código": "url-o-ruta-de-la-foto"}` (sólo fotos aprobadas de la página oficial del fabricante) y corré `python3 scraper/preparar_sitio.py`.

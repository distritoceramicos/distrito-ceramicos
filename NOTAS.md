# Distrito Cerámicos — Notas del catálogo web

Última actualización: 11/12/2026

- **Vista previa:** https://claude.ai/artifact/2i87Zujhe3gRiBKscBbKg3 (privada; se comparte desde esa página)
- **Carpeta del proyecto:** `/home/user/distrito-ceramicos` (espacio temporal de la sesión de Claude: **se borra al cerrar la sesión**)
- **Carpeta que se sube a internet:** `/home/user/distrito-ceramicos/sitio`

---

## Qué hicimos

### 1. Datos del proveedor
- Recorrimos **ceramicoslaplata.com** con un navegador automático (Playwright). La página carga con JavaScript y scroll infinito.
- Se leyeron las 265 páginas del listado general y las categorías principales: **1616 productos**.
- Por cada producto se guarda nombre, medida, marca, precio por caja o unidad, precio por m², m² por caja, foto, tipo y categoría. Todo queda en `productos.json`.
- Se descargaron las 1616 fotos a `sitio/fotos/`, así la página no depende de los links del proveedor.

### 2. Revisión de fotos (`fotos_revision.md`)
- Ninguna foto está rota, pero el proveedor solo las publica chicas: 263 px como máximo.
- Se marcaron 8 con problemas. Todavía **no se reemplazó ninguna**: hay que buscarlas en páginas oficiales de los fabricantes y avisar antes de usarlas.

### 3. Catálogo web (`sitio/`)
- **Buscador** por nombre, marca, medida o código; filtro por marca; orden por precio o nombre.
- **Botones de categoría** en este orden: Porcelanatos, Cerámicos, Revestimientos y después el resto.
- **Tarjetas de producto vendido por m²:** el precio por m² aparece grande y abajo, en chico, el precio de la caja y cuántos m² trae.
- **Casilla "Necesito ___ m²"** en la tarjeta. Calcula las cajas sumando un 10 % de desperdicio.
- **Carrito ("Mi pedido")**: cantidades por caja, calculadora de m², nombre y comentario de la clienta, total estimado. Queda guardado en el navegador de la clienta.
- **Botón "Enviar pedido por WhatsApp"**: arma el mensaje con cantidad, producto, código, m² y subtotales.
- **WhatsApp para consultas**: ícono redondo verde arriba, y otro flotante abajo, encima de "Mi pedido".
- **Diseño con la marca**: logo extraído del PDF, colores azul marino #1B2A41, dorado #B8945A y crema #FAF9F4, tipografías Cormorant Garamond y Jost.
- **Franja de datos**: "Punto de retiro: San Justo, La Matanza" y "Hacemos envíos a CABA y Gran Buenos Aires".
- **Foto de fondo en el encabezado** (tipo marca de agua): baño blanco con bañera exenta del Catálogo General Portobello Exportación, página 178.
- Probado en computadora, celular y modo oscuro, sin errores.

### 4. Actualización automática de precios (activa en GitHub)
- `.github/workflows/actualizar-precios.yml`: dos veces por día, 7:43 y 13:43 (hora Argentina, para que a las 8 y a las 14 ya esté listo), vuelve a leer el proveedor, actualiza precios y productos, y publica.
- `scraper/validar.js`: si un día se leen menos del 80 % de los productos de la vez anterior (por ejemplo, porque el proveedor está caído), no se publica nada.
- Está en GitHub: https://github.com/distritoceramicos/distrito-ceramicos. La página se publica en https://www.distritoceramicos.com.ar/ (antes https://distritoceramicos.github.io/distrito-ceramicos/) y cada cambio subido se publica solo en 1 o 2 minutos.
- Primera prueba completa (12/12/2026): leyó 1615 productos sin problemas desde GitHub.

### 5. Aviso diario por mail y WhatsApp
- **Mail (activo):** si hubo cambios, la tarea diaria crea una nota ("issue") en GitHub con la lista completa y menciona a la cuenta; GitHub manda el mail al correo elegido en github.com/settings/notifications ("Default notifications email"; probado y funcionando). Script `scraper/publicar_nota.sh`. Si la actualización falla, también avisa. Botón de prueba: Actions → "Probar avisos (WhatsApp y mail)".
- `scraper/avisar_cambios.js`: después de la actualización diaria, manda un resumen al número `whatsappAvisos` de `config.js` (provisorio +54 9 11 2383-3152). Incluye subas, bajas, productos nuevos y productos que ya no están; solo detalla productos visibles, con el precio de venta (+8 %). Si no hubo cambios, no manda nada. Si la actualización falla, avisa.
- Envía por CallMeBot (servicio gratuito). La clave va como secreto `WHATSAPP_APIKEY` en GitHub (Settings → Secrets and variables → Actions).

---

## Decisiones tomadas

| Tema | Decisión |
|---|---|
| Precio de venta | **Precio del proveedor + 8 %** (`margen: 8` en `config.js`). |
| Categorías ocultas (no borradas) | Hidromasajes, Mamparas, Campanas, Muebles de baño, Complementos de instalación, Piletas y bachas, Sanitarios, Accesorios de baño, Otros. Se reactivan sacando el nombre de `ocultarCategorias` en `config.js`. |
| Productos visibles | 1004 de 1616. |
| Excepción: Niveladores | Se muestran 7 productos Atrim en la categoría "Niveladores": 5 autonivelantes y 2 pinzas. Los Tplast quedaron ocultos. |
| Excepción: líneas de sanitarios y piletas | Se muestran por nombre (`habilitarPorNombre`): **Sanitarios** = Roca Capea Italiana + Capea kit + tapas Ariel (16); **Piletas y bachas** = Fango + Mi Pileta (24). Los productos nuevos de esas líneas aparecen solos. No se incluyó "Capea Dux accesorios" (es un set de accesorios de baño). |
| Cerámicos y porcelanatos | Separados con la clasificación del propio proveedor. Si el proveedor no lo clasifica, se decide por tipo de producto. |
| Tercera categoría de pisos | Se llama **"Revestimientos"**: placas PVC, piedra, murales, vinílicos y molduras. |
| Orden al entrar | Primero porcelanatos, después cerámicos, revestimientos y el resto. |
| WhatsApp | **Provisorio: +54 9 11 2383-3152.** |
| Desperdicio en la calculadora | 10 %. |
| Orden al entrar, cada día | Cambia todos los días (igual para todas durante el día), siempre dentro de cada grupo: primero porcelanatos, después cerámicos, etc. Se apaga con `mezclarCadaDia: false`. |
| Fotos externas | Solo de páginas oficiales de proveedores o fabricantes, y **siempre se consulta antes de usarlas**. No usamos la foto del local del proveedor en La Plata (parecería tu local) ni los banners de promociones. |
| Foto del encabezado | Elegida la de la página 178 del catálogo Portobello. Descartadas las de la web de Vite y de la web de Portobello. |
| Google | Título, descripción, datos del negocio (schema.org), robots.txt, sitemap.xml e imagen para compartir (compartir.jpg). Falta: Search Console y Perfil de Empresa de Google. |
| Info de cada producto | Debajo del nombre: tipo (Porcelanato, Cerámico, Grifería lavatorio…) y, solo si el proveedor lo dice, Piso / Pared / Piso y pared e Interior / Exterior. Abajo, la descripción del proveedor (`mostrarDescripcion`). Solo 114 de 423 pisos y revestimientos aclaran piso o pared; no se deduce. |
| Hosting definitivo | GitHub (gratis, con actualización diaria). El link de Claude es solo vista previa y **no se actualiza solo**. |

Sitios habilitados en la red de este entorno de Claude: ceramicoslaplata.com, api.ceramicoslaplata.com.ar, viteporcellanato.com, portobello.com.br, imagens.portobello.com.br, media.portobello.com.br.

---

## Qué falta

### En curso
- [x] **Dominio www.distritoceramicos.com.ar**: funcionando. DNS en Cloudflare (CNAME www → distritoceramicos.github.io y A @ → 185.199.108–111.153, nube gris; nameservers chase/liz.ns.cloudflare.com delegados en nic.ar). Cargado en GitHub → Settings → Pages con "Enforce HTTPS".
- [ ] **Activar el aviso de WhatsApp**: obtener la clave de CallMeBot desde el celular de avisos y cargarla como secreto `WHATSAPP_APIKEY` en GitHub.

### Pendiente de tu respuesta
- [ ] **Número de WhatsApp definitivo**, para reemplazar el provisorio en `config.js`.
- [ ] **Niveladores Tplast** (Tabiplast): ¿se habilitan junto a los Atrim?
- [ ] **Pinzas Atrim**: confirmar si quedan en "Niveladores".
- [ ] **Fotos con problemas que siguen visibles**: ¿se buscan reemplazos en páginas oficiales?
  - 19863 Allpa Snow (foto casi en blanco)
  - 20016 Vite Salina blanco natural (foto casi en blanco)
  - 11281, 11282, 11283 Lápices Fachia Vetro (tiras muy finas)
  - Las otras 3 marcadas (18740 TST Traful, 20779 y 20750 mesadas Campi) están en categorías ocultas.

### Más adelante
- [x] **distritoceramicos.ar** (vence 03/07/2027 en nic.ar): en Cloudflare, redirige al .com.ar (ver sección al final).
- [x] **distritoceramicos.com**: comprado en Cloudflare (se renueva solo), redirige al .com.ar (ver sección al final).
- [ ] **Vista previa de WhatsApp con la foto del producto**: hoy, al mandar un enlace de producto (?p=código), el cuadrito de WhatsApp muestra la imagen general de Distrito Cerámicos. Para que muestre la foto y el nombre del producto hay que generar una página chica por producto (p/<código>.html con su imagen y título) que lleve a ?p=código. Ojo: no generar páginas de productos de categorías ocultas.
- [ ] **"Ver en" para las marcas que quedaron pendientes** (Johnson, Mi Pileta, Rubi, Faravelli, Cordenons, TST, Siro Conte, Piú, etc.): preguntar una por una.
- [ ] Compartir el catálogo con clientas, una vez publicado en GitHub con dirección propia.
- [ ] Opcional: buscar fotos en mejor resolución para las marcas principales (Vite, Portobello, Alberdi, Cañuelas…).
- [ ] Opcional: revisar `LEEME.md`, que se escribió al principio y no menciona los cambios posteriores (categorías ocultas, niveladores, foto del encabezado).

---

## Dónde se cambia cada cosa (`sitio/config.js`)

| Qué | Campo |
|---|---|
| Número de WhatsApp | `whatsapp` |
| Usuario de Instagram (ícono arriba y franja al final) | `instagram` |
| Número que recibe el aviso diario de cambios | `whatsappAvisos` |
| Link que va en el aviso | `urlCatalogo` |
| % de ganancia | `margen` |
| % de desperdicio | `desperdicio` |
| Orden que cambia cada día | `mezclarCadaDia` |
| Categorías ocultas | `ocultarCategorias` |
| Productos habilitados a mano | `habilitar` (por código), `habilitarPorNombre` (por comienzo del nombre) |
| Foto del encabezado y qué parte se ve | `fotoEncabezado`, `fotoEncabezadoPosicion` |

## Fotos de ambientes del fabricante (prueba, 14/12)
- Vite y Portobello: 51 porcelanatos con botón "Ver ambientes" (120 fotos, en sitio/amb/, lista en sitio/ambientes.json).
- Solo fotos de las páginas oficiales, revisadas una por una: producto exacto y mismo acabado (se sacaron las pulidas para productos naturales y al revés, y las que mostraban otro producto).
- OCULTO desde el 14/12 (no le gustó cómo quedaba). Las fotos quedan guardadas. Para volver a mostrarlo: en config.js poner `fotosFabricante: true`.
- Si gusta: seguir con otros fabricantes (hay que habilitar sus páginas en la red).

## Filtros al costado (14/12)
- Panel "Filtrar" a la izquierda (en el celular, botón "Filtros"): Uso, Estilo, Color, Textura, Tránsito, Medida, y para griferías/sanitarios Tipo, Mecanismo, Material.
- Estilo, Color, Textura, Tránsito, Tipo, Mecanismo y Material salen de los filtros de la página del proveedor (scraper/filtros.js, todos los días; guarda filtros.json).
- Uso (piso/pared/patio-exterior/interior) sale de lo que dice el proveedor en el tipo y la descripción. "Patio / exterior" = productos que el proveedor describe como exterior/ext/fachada/piscina.
- La sección "Ambientaciones" del proveedor (Patio, Baño, etc.) no filtra nada: muestra lo mismo en todas.
- El buscador también encuentra por esos filtros (ej. "patio", "madera", "gris").
- Para sacarlo: en config.js `mostrarFiltros: false`.

## Sanitarios Roca (14/12)
- Habilitados todos los sanitarios de la marca Roca (incluye Capea) con `habilitarMarca` en config.js. Los nuevos que agregue el proveedor aparecen solos.

## Dominio distritoceramicos.ar (14/12)
- Agregado a Cloudflare (nameservers rajeev / rita, delegados en nic.ar). El .com.ar sigue con chase / liz.
- DNS: A @ y A www -> 192.0.2.1 con nube naranja (dirección de relleno, solo para que funcione la redirección).
- Regla "Ir a la página principal": todas las visitas -> https://www.distritoceramicos.com.ar (301).

## Dominio distritoceramicos.com (14/12)
- Comprado en Cloudflare Registrar, renovación automática encendida (vence 14/12/2027, se renueva solo).
- Misma configuración que el .ar: A @ y A www -> 192.0.2.1 con nube naranja + regla "Ir a la página principal" (301 a https://www.distritoceramicos.com.ar).
- La dirección principal sigue siendo www.distritoceramicos.com.ar (la que usa GitHub Pages); .com y .ar solo redirigen.

## Fotos extra y enlace al fabricante (15/12)
- Fotos extra de la ficha del proveedor (flechas y puntitos en cada producto; tocando se agranda). scraper/fotos_extra.js todos los días (nuevos) y semanal (todos). Publicidades y logos fuera: scraper/fotos_descartadas.json + regla "misma imagen en 10 productos o más".
- Mejorar fotos con programa (agrandar con IA): probado y DESCARTADO, en porcelanatos cambia la textura ("parece otro producto").
- Fotos de Vite: no sirven (paños de varias piezas, cada pieza más chica que la actual). Fotos de Portobello: sí sirven (ficha exacta por código, ~2x resolución) pero falta buscarlas; su web frena búsquedas seguidas.
- Botón "Ver en <fabricante>" (el nombre no es enlace) a la página OFICIAL del fabricante (NUNCA al proveedor). Lista: enlaces_fabricante.json (79: 62 Vite por línea, 17 Portobello ficha exacta). Para apagarlo: config.js `enlaceFabricante: false`.
- 15/12: sumados FV (129), Roca (52, sin griferías), Atrim (27) y San Lorenzo (9). Total 296 productos con botón.
  Cada uno verificado: misma línea/código, tipo, agujeros, versión y medida, y foto comparada.
- 15/12: +57 Portobello (total 74). Los 15 restantes no están en la web de Portobello o son dudosos: se dejan sin botón.
- 15/12 (2): +183 enlaces: Weber 50, Alberdi/Allpa 42, Ribesalbes 25, Cortines 20, Cañuelas 17, Angelgres 12,
  Grespania 10, griferías Roca 6, Incepa 1. Total 536. Tinax: el dueño NO quiere botón.
  Sin botón: Pamesa y Piú (sus webs bloquean el acceso automático), Porcelux y Acuarela (sin web oficial).
- Pendiente (viejo):
  y marcas sin web oficial confirmada (Alberdi, Cañuelas, Tinax, Weber, Porcelux, Ribesalbes, Cortines,
  Grespania, Incepa, Angelgres, Piú).

## 16/12
- Filtro por marca: el proveedor escribe "Roca " y "F.V. " con espacio al final; ahora se limpian (solo en lo que ve el cliente).
- Atrim: casillero "Necesito __ ML" en 88 productos por tira (largo de cada tira según el proveedor; si la medida dice menos, se usa el menor). Redondea para arriba, sin desperdicio. Se configura en MARCAS_METRO_LINEAL (scraper/preparar_sitio.py).
- Atrim: 57 botones "Ver en Atrim" más (84 en total) y SKU de Atrim en el detalle de esos 84 (sacado de la página oficial). El SKU también sirve para buscar.
- Atrim sin botón (no seguro): Arco 9 mm, Qfix (medida distinta), Quadra carbón 12x10, Arco PVC (en Atrim "Plus"), tira LED cálida, cuña chica, toalleros Medium/Small/IRAM, juntas, protectores de escalón, etc.
- Ventana de producto: tocar el nombre o la foto abre el producto grande con dirección propia (?p=código), botones "Enviar por WhatsApp" y "Copiar enlace". Se cierra con la X, tocando afuera o con Atrás.
- Los filtros (categoría, búsqueda, marca, orden, color, estilo, etc.) quedan en la dirección (ej. ?cat=Porcelanatos&color=Gris); botón "Copiar enlace de esta búsqueda".
- SKU Atrim revisado con fotos (proveedor vs. foto oficial): se sacaron botón y SKU a 9 donde el color no coincide seguro (20806, 20822, 19803, 19802, 00951, 01264, 18370, 20821, 02475). Quedan 75 con SKU. La dueña los está revisando.

## 17/12 — Página de pedidos como fuente de precios y stock
- **Botón "Ver Todo"** (opción D): dorado con iconito; elegido = azul con letra dorada.
- **Página de pedidos** (pedidos.laplataceramicos.com, solo HTTP): usuario y clave como secretos `PEDIDOS_USUARIO` / `PEDIDOS_CLAVE` en GitHub. **Solo lectura**: abre únicamente busqueda.asp, detalleDelArticulo.asp y foto.asp (`scraper/pedidos.py`). La cuenta tiene configurado "5000 artículos por página" (lo cambió el dueño).
- **Precios**: precio de pedidos (por unidad de venta) **+8 %** (`margen` de config.js, aplicado en la actualización diaria). En el repositorio (público) se guarda **solo el precio de venta**, nunca el costo, y no se guardan cantidades de stock (`pedidos.json`). `sitio/productos.json` trae `precio_final: true` y la página no vuelve a sumar el margen.
- **Productos de la web que no están en pedidos**: "Consultar precio" + botón "Consultar por WhatsApp" (mensaje con nombre, medida, marca, código y enlace).
- **Stock 0 en pedidos**: cartel "Agotado", botón apagado, no se puede agregar al carrito. Los productos solo de pedidos sin stock **también se muestran** (decisión del dueño).
- **Solo 1ra calidad** (web y pedidos).
- **Productos solo en pedidos** (~530): foto, descripción completa y m² por caja desde su ficha (`scraper/fichas_pedidos.py`, `fichas_pedidos.json`; cada día solo los nuevos). Categoría/marca/tipo copiados del producto más parecido de la misma marca y línea, o por palabras de la descripción (`scraper/nuevos_pedidos.py`). Se excluyen artículos de la red "Maxis" (ropa, folletos, bolsas). Pendiente: mejorar nombres con la página del fabricante, solo si es el producto exacto.
- **Todas las categorías visibles**: `ocultarCategorias` quedó comentado en config.js (se reactiva sacando las //).
- **Aviso diario por mail**: compara lo que ve el cliente: subas/bajas, nuevos, "se quedaron sin stock", "volvieron a tener stock", "pasan a Consultar precio". Si no puede leer pedidos, no toca nada y avisa.
- Primera actualización completa: 17/12/2026, sin errores (2145 productos; 376 consultar; 222 agotados).

## 18/12 — Mensaje de WhatsApp formal (opción C)
- "Mi pedido" pide: nombre y apellido, localidad, botones "Retiro en San Justo" / "Envío a domicilio" y comentario (todo opcional; se recuerda en el navegador del cliente, `dc_cliente`).
- El mensaje sale como "SOLICITUD DE COTIZACIÓN" con número `DC-ddmm-XXX` (al azar; se renueva al vaciar el pedido), fecha, datos del cliente, productos numerados (código, cantidad, m², subtotal), total, "(envío no incluido)" si elige envío, comentario y enlace "Ver mi pedido".
- "Ver mi pedido": `?pedido=códigoxcantidad-códigoxcantidad` carga esos productos en Mi pedido y lo abre.
- También en estilo formal (18/12): "Consultar por WhatsApp" (*CONSULTA DE PRECIO*, saludo, producto, código y enlace) y el ícono de arriba ("Buenas tardes, Distrito Cerámicos. Quisiera hacerles una consulta."). El saludo (días/tardes/noches) va según la hora de Argentina al tocar el botón.

## 18/12 — "Ver en" para productos nuevos de pedidos
- +115 enlaces (total 707): FV 27, Vite 25, Alberdi/Allpa 19, Atrim 17 (con SKU, cruzado por el número de la marca + nombre/color/medida), Cañuelas 7, Portobello 6, Cortines 6, Angelgres 5, Grespania 2, Roca 1.
- Mismas reglas: solo página oficial y producto exacto; FV sin discontinuados; si hay dos versiones posibles o la foto no coincide, sin botón.
- San Lorenzo y Weber ahora tienen protección anti-robots (Cloudflare): no se revisaron sus productos nuevos (no se esquiva).
- Pendiente: marcas sin botón todavía (Ferrum 73 nuevos, Johnson, Mi Pileta, etc.), consultar una por una.

## 18/12 — Nunca fotos con el nombre o publicidades del proveedor
- El proveedor usa una imagen genérica roja ("Elegí y retirá en el momento" + su logo) en productos sin foto. Se colaba como foto principal.
- Ahora `preparar_sitio.py` revisa TODAS las fotos (principales y extra) contra `scraper/fotos_descartadas.json` (comparación por parecido, no solo idéntica).
  Si la foto principal es una de esas, se usa la primera foto extra o el dibujo `sitio/sin-foto.jpg` (su logo + "Foto no disponible"), y el archivo se borra.
- Las publicidades/logos descartados ya no quedan guardados en `sitio/fotos/extra` (antes se guardaban aunque no se mostraran).
- Revisión completa con lector de texto (OCR) y búsqueda del logo en las ~4.000 fotos: no queda ninguna con el nombre del proveedor.
- Para agregar otra imagen a descartar: sumar su huella a `scraper/fotos_descartadas.json`.

## 18/12 — Filtros revisados (piso / pared / patio)
- `filtros_completados.json`: "Uso" (Piso, Pared, Exterior) por código, SOLO si lo dice la página oficial del fabricante o el proveedor. Si ninguno lo dice, no se pone nada (pedido del dueño).
- Si fabricante y proveedor no coinciden, se juntan los dos; pero si el fabricante dice "no transitable", "no apto para piso" o es solo pared, queda solo Pared.
- Patio / exterior: fabricante (exterior, piscina) o proveedor (descripción con exteriores/fachadas, o nombre con Exterior/Ext/Out).
- Color/Estilo/Textura: solo para productos que no los traen, sacados del nombre cuando lo dice claro.
- `preparar_sitio.py` lo aplica (campo `uso` en productos.json) y la página lo usa para el filtro "Uso" y la etiqueta de cada tarjeta.
- Corrección (18/12): los productos que están solo en pedidos traían un "tipo" (PISO/PARED) copiado de otro producto parecido; eso NO cuenta como dato del proveedor. Ahora para ellos solo vale lo que dice su descripción de pedidos o el fabricante (ej.: Cañuelas Sardegna 18600/18080 quedaron sin dato).

## Revisión completa de productos (19/12)
- Productos que están solo en la página de pedidos: el "tipo" ya no se copia de un producto parecido; se usa uno genérico de su categoría (o el que surge de su propia descripción). Se corrigieron categorías mal copiadas (platos de ducha, sellador, piletón, conexiones, etc.) con reglas en `scraper/nuevos_pedidos.py`.
- Productos que el proveedor deja en "Otros" pero cuyo tipo dice claramente qué son se ubican en su categoría (lista `OTROS_POR_TIPO` en `scraper/preparar_sitio.py`).
- Uso de nuevas series Ribesalbes (Cotto, Cosmopolitan = pared; Helena, Terra = piso y pared) según la página oficial.
- Color/Estilo/Textura sacados del nombre solo cuando el nombre lo dice literalmente.

## Porcelanato o cerámica (21/12)
- Solo se dice "Porcelanato" o "Cerámico" si lo dice el proveedor (web o "PORCE." en pedidos) o la página oficial del fabricante (`material_fabricante.json`).
- Si nadie lo dice, o proveedor y fabricante se contradicen, el producto va a la categoría "Otros revestimientos", sin material (bloque en `scraper/preparar_sitio.py`).

## Los 10 más vendidos en el aviso de la mañana (21/12)
- `scraper/mas_vendidos.py`: compara el stock de la página de pedidos entre lecturas; lo que baja "salió" (ventas del proveedor a todos sus clientes). Si sube (repone) no se cuenta. Dos rankings en el aviso de la mañana: los 10 de AYER (desde la lectura de la mañana anterior) y los 10 de la SEMANA (últimos 7 días), ordenados por cantidad × precio (solo la corrida programada de las 7:43).
- El stock y el historial viven SOLO en la caché privada de GitHub Actions (`/tmp/stock_privado`, pasos "Recuperar/Guardar historial privado de stock"); nunca en el repositorio. En el aviso (público) van solo las cantidades que salieron: autorizado por el dueño.
- Si la caché se pierde (GitHub la borra si pasan 7 días sin usarse) el ranking vuelve a empezar solo.

## Marcado a mano por el dueño (22/12)
- `marcado_dueno.json`: material y uso que marcó el dueño producto por producto (página "Marcar material y uso"). Manda sobre cualquier otro dato; lo aplica `scraper/preparar_sitio.py` en cada actualización. Los "No sé" no se guardan.

## Productos propios desde Google Sheets (22/12)
- El dueño carga productos de otros proveedores en su planilla de Google (pestañas «Productos», «Privado», «Cómo se usa»).
- La pestaña «Productos» está publicada como CSV; el enlace está SOLO en el secreto `PLANILLA_PROPIOS`. La pestaña «Privado» no se lee nunca.
- `scraper/propios.py` la lee en cada actualización → `propios.json` → `preparar_sitio.py` los agrega (marcados `propio: true`). El precio es el final (no se le suma nada).
- Filas con errores no se publican y se avisan en el mail de la mañana. Si no se puede bajar la planilla, queda la lista anterior.
- Fotos: `sitio/fotos/<CÓDIGO>.jpg` (si no hay, el logo). Solo fotos de páginas oficiales, mostradas antes al dueño.

## DISTRI, consejos automáticos (25/12)
- La mascota DISTRI (imágenes que dio el dueño, fondo recortado) aparece sola al lado del producto que el cliente está mirando
  (celular: 2,5 s quieto con el producto en el medio; compu: mouse encima). Máximo 1 consejo cada 20 s, uno por producto.
  Se cierra con la ✕; el dueño NO quiere opción de "No mostrar más" (no se puede apagar).
- Consejos solo con datos confirmados: agotado (avisar por WhatsApp), consultar precio, uso piso/pared/exterior,
  tránsito intenso, pulido, rectificado (descripción), símil madera. Y al agregar un cerámico al pedido: pegamento y pastina.
- Cada consejo tiene su pose en sitio/distri/<pose>.webp. El código está al final del script de sitio/index.html ("DISTRI: consejos").
- Por pedido del dueño, DISTRI NO va sobre el botón de WhatsApp por ahora.
- (25/12) Con mouse: aparece a 1 s de dejar el mouse quieto sobre el producto, sin pausa de 20 s, y se va al sacarlo.
  Consejos también para griferías, sanitarios, piletas, campanas, mamparas, hidromasajes, muebles, adhesivos, guardas,
  piezas de terminación y refractarios (función otros()), solo con filtros del catálogo o lo que el producto es por definición.
- (25/12) Opción D elegida por el dueño: DISTRI va AFUERA del producto (compu: al costado con flecha; celular: desde abajo de la pantalla), el producto se ilumina con borde dorado y el resto se oscurece (#dfondo, .dfoco). No tapar el producto.
- (25/12) Al abrir Mi pedido: si tiene cerámicos y no tiene adhesivos/pastinas, DISTRI grande (clase .carro) al costado del panel (celular: abajo, sobre el panel). Observa la clase 'on' de #cart.
- (25/12) DISTRI apoyado con el codo a la derecha del logo (sitio/distri/apoyado.webp, imagen del dueño). En celular el logo baja a 54 px de alto para que entre sin chocar con Instagram/WhatsApp.

## Banner de ambientes con DISTRI (26/12)
- Entre la barra azul y el buscador: fotos de ambientes que pasan solas cada 6 s (8 por visita, al azar, intercalando fabricantes), con DISTRI que cambia de pose en cada foto y botón "Ver <producto>" que abre la ficha.
- Lista en sitio/banner.json (una foto por producto, ≥1000 px). Solo muestra productos del catálogo que no están agotados ni en "consultar".
- Fotos nuevas en sitio/amb/ y sitio/ambientes.json: Alberdi, Cortines, San Lorenzo, Angelgres, Ribesalbes, Incepa (18 productos, 22 fotos), sacadas de la ficha oficial de cada producto y revisadas una por una (se descartaron las dudosas o compartidas entre colores). Se suman a las de Portobello.
- No entran: Vite (fotos de 590 px), Grespania y Embramaco (sus servidores de fotos no están habilitados en la red), Cañuelas/Tendenza (sin foto segura del producto exacto).
- DISTRI ya no está en el logo de arriba.
- (26/12) Poses de DISTRI regeneradas en más resolución (unos 600 px de alto, desde los recortes originales; agotado desde la imagen original). Antes eran de 260 px y se veían borrosas en el banner.
- (26/12) DISTRI un poco más chico en el banner (compu 275 px, celular 170 px).
- (26/12) Banner: la frase grande cambia con cada foto (8 frases elegidas por el dueño, FRASES_BAN en index.html). Texto fijo abajo: "Porcelanatos, cerámicos, griferías y sanitarios. Todo en un solo lugar." (sin lo de precios actualizados).
- (26/12) Banner: se suman 6 fotos de Embramaco (de grupoembramaco.com.br, donde la ficha oficial guarda las fotos; aprobadas por el dueño). Grespania no (el dueño no habilitó media.grespania.com). Siempre mostrarle al dueño las fotos antes de agregarlas.

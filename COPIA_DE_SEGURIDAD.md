# Copia de seguridad y cómo recuperar todo

## Dónde está guardado cada cosa

| Qué | Dónde | ¿Tiene copia? |
|---|---|---|
| La página (diseño, textos, botones, filtros) | GitHub: `sitio/index.html` | Sí, con historial de cada cambio |
| Configuración (WhatsApp, margen 8 %, categorías ocultas/habilitadas, Instagram…) | GitHub: `sitio/config.js` | Sí |
| Productos, precios y fotos | GitHub: `productos.json`, `sitio/productos.json`, `sitio/fotos/` | Sí (y se vuelven a leer del proveedor todos los días) |
| Filtros del proveedor | GitHub: `filtros.json` | Sí (se vuelven a leer todos los días) |
| Fotos de ambientes de fabricantes (ocultas) | GitHub: `sitio/amb/`, `sitio/ambientes.json` | Sí |
| Programas que leen el proveedor y mandan avisos | GitHub: `scraper/` | Sí |
| Actualización diaria y publicación | GitHub: `.github/workflows/` | Sí |
| Todo lo que decidimos y por qué | GitHub: `NOTAS.md` | Sí |
| Dominios y redirecciones | Cloudflare y nic.ar (fuera de GitHub) | Anotado abajo para rehacerlo |
| Correo de los avisos | GitHub → Settings → Notifications | Anotado abajo |
| Usuario y clave de la página de pedidos | GitHub → Settings → Secrets → Actions: `PEDIDOS_USUARIO`, `PEDIDOS_CLAVE` | No (secretos: guardarlos aparte) |
| Productos propios | Planilla de Google del dueño; su link en el secreto `PLANILLA_PROPIOS` | La planilla está en Google Drive; `propios.json` en GitHub |
| Mascota DISTRI (frases, poses) | GitHub: `sitio/index.html` y `sitio/distri/` | Sí (originales de las imágenes en la copia ZIP del 25/12) |

Además, en cualquier momento se puede bajar una copia completa: entrar a
https://github.com/distritoceramicos/distrito-ceramicos → botón verde **Code** → **Download ZIP**.
Conviene hacerlo de vez en cuando y guardarla en la compu y en Google Drive (o similar).

## Lo más importante: cuidar las cuentas

- **GitHub** (cuenta `distritoceramicos`): es donde vive todo. Activar la verificación en dos pasos
  (Settings → Password and authentication → Two-factor authentication) y guardar los códigos de recuperación.
- **Cloudflare**: maneja los tres dominios. Activar también la verificación en dos pasos.
- **nic.ar**: titular de distritoceramicos.com.ar y distritoceramicos.ar. Renovar a tiempo.
- Las contraseñas de estas tres cuentas guardarlas en un lugar seguro (no en este repositorio: es público).

## Si hubiera que rehacer todo desde cero

1. **GitHub**: crear el repositorio y subir el contenido de la copia (ZIP).
   - Settings → Pages → Source: **GitHub Actions**.
   - Settings → Pages → Custom domain: `www.distritoceramicos.com.ar` y marcar **Enforce HTTPS**.
   - Settings → Actions → General: permitir que las tareas escriban (Read and write permissions).
   - Settings → Secrets and variables → Actions: cargar `PEDIDOS_USUARIO`, `PEDIDOS_CLAVE` y `PLANILLA_PROPIOS`.
   - Correr a mano la tarea "Actualizar precios y publicar catálogo" (Actions → Run workflow).
2. **Cloudflare — distritoceramicos.com.ar** (nameservers `chase` y `liz` en nic.ar):
   - `CNAME` `www` → `distritoceramicos.github.io` (nube **gris**)
   - `A` `@` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` (nube **gris**)
3. **Cloudflare — distritoceramicos.ar** (nameservers `rajeev` y `rita` en nic.ar) y **distritoceramicos.com** (comprado en Cloudflare):
   - `A` `@` → `192.0.2.1` y `A` `www` → `192.0.2.1` (nube **naranja**)
   - Rules → Redirect Rules: "Ir a la página principal", *All incoming requests*, Static,
     `https://www.distritoceramicos.com.ar`, 301.
4. **Avisos por mail**: GitHub → Settings → Notifications → elegir el correo; Custom routing si se quiere otro.
5. **Aviso por WhatsApp** (opcional, no activado): clave de CallMeBot como secreto `WHATSAPP_APIKEY`.

## Para seguir trabajando con Claude en otra conversación

Decirle que lea `NOTAS.md` y este archivo del repositorio `distritoceramicos/distrito-ceramicos`:
ahí está todo lo hecho, las decisiones tomadas y lo que falta.

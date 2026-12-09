# App de menús – despliegue (Azure Portal)

1. Sube esta carpeta a un repo de GitHub (raíz = esta carpeta).
2. Portal → Crear recurso → **Static Web App** (plan Free), rg_bastidas.
   - Origen: GitHub, tu repo/rama.
   - Preset: Custom · App location: `/` · Api location: `api` · Output location: (vacío)
3. Cuando termine el despliegue: Static Web App → **Environment variables** → agrega
   `STORAGE_CONNECTION_STRING` = cadena de conexión de tu Storage Account
   (Storage → Access keys). La tabla `pedidos` se crea sola.
4. Abre la URL `https://<nombre>.azurestaticapps.net` y compártela con tus primos.

# Cuentas personales y registro de uso

Entrada con Google: quien tiene el enlace pide su cuenta y elige usuario, y una persona administradora la aprueba en `docs/uso.html`. Permiso de datos, registro de uso y página privada (`docs/uso.html`).
`docs/index.html` ya las carga: la app pide entrar. Para apagarlas, dejar vacío cualquier dato de `responsable` en `docs/cuenta-config.js`.

## Encenderlo
1. ~~Crear el proyecto en Supabase y correr `esquema.sql`.~~ Hecho el 24 dic 2026: proyecto `cuentas`, organización Velitas.
2. ~~Entrada solo con Google en Supabase, y cliente OAuth web en Google Cloud (proyecto Velitas), publicado.~~ Hecho el 24 dic 2026.
3. Agregar a la primera persona administradora desde el editor SQL de Supabase (no guardar su correo en este repositorio, que es público):
   `insert into invitados (correo, nombre, es_admin) values ('correo en minúsculas', 'Nombre', true);`
4. En GitHub, Settings > Secrets > Actions: `SUPABASE_SECRET_KEY`. El bot sube los datos desde que se relanza y avisa al teléfono de quien administra cuando alguien pide entrar.
5. La app lee los datos con `Cuenta.leer()`. No hay copia pública: con las cuentas apagadas, la app no muestra señales.
6. El bot guarda su memoria (avisos ya enviados, registro de cripto) en la tabla `estado_bot` con `estado_bot.py`. Si no puede traerla al arrancar, no sigue. Reemplaza a la rama `estado`, que era pública.

Si cambia `docs/privacidad.html`, cambiar también `version_politica` en la tabla `ajustes`: todos vuelven a aceptar.

## Pruebas
- `sh cuentas/pruebas/probar_esquema.sh`: permisos y funciones en un Postgres temporal.
- `node cuentas/pruebas/probar_app.js`: pantallas en un navegador, con un Supabase simulado.

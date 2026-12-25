# Cuentas personales y registro de uso

Entrada con Google solo para personas invitadas, permiso de datos, registro de uso y página privada (`docs/uso.html`).
La configuración de `docs/cuenta-config.js` ya está completa: las cuentas se encienden en cuanto `index.html` cargue `cuenta-config.js` y `cuenta.js`. Hasta entonces la app funciona como siempre.

## Encenderlo
1. ~~Crear el proyecto en Supabase y correr `esquema.sql`.~~ Hecho el 24 dic 2026: proyecto `cuentas`, organización Velitas.
2. En Supabase, Authentication: dejar **solo Google** (apagar Email) y poner como Site URL y Redirect URL la dirección de la app.
3. En Google Cloud, crear un cliente OAuth web. Su dirección de retorno es `https://ifmxoqcwektyyeimixgu.supabase.co/auth/v1/callback`.
4. Agregar a la primera persona administradora desde el editor SQL de Supabase (no guardar su correo en este repositorio, que es público):
   `insert into invitados (correo, nombre, es_admin) values ('correo en minúsculas', 'Nombre', true);`
5. En GitHub, Settings > Secrets > Actions: `SUPABASE_URL` y `SUPABASE_SECRET_KEY`. El bot sube los datos desde su próxima ronda.
6. En `docs/index.html`, antes de `app.js`: `cuenta.css`, `cuenta-config.js` y `cuenta.js`, y un botón que llame a `Cuenta.abrir()`.
7. En `docs/app.js`: si `Cuenta.activa`, esperar `Cuenta.lista` y leer con `Cuenta.leer("estado.json")` en vez de la dirección pública.
8. Llenar `docs/cuenta-config.js`.
9. **Hasta dejar de publicar `estado.json` y `cripto.json` en la rama `estado`, las señales siguen siendo públicas aunque la app pida entrar.**

Si cambia `docs/privacidad.html`, cambiar también `version_politica` en la tabla `ajustes`: todos vuelven a aceptar.

## Pruebas
- `sh cuentas/pruebas/probar_esquema.sh`: permisos y funciones en un Postgres temporal.
- `node cuentas/pruebas/probar_app.js`: pantallas en un navegador, con un Supabase simulado.

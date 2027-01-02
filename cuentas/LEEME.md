# Cuentas personales y registro de uso

Entrada con Google: quien llega pide acceso (nombre, quién le invitó, WhatsApp opcional y usuario) y una persona administradora lo aprueba en `docs/uso.html`. El enlace con `?i=` solo marca la solicitud; no hay que pegarlo. Apagarlo cierra las solicitudes nuevas. Permiso de datos, registro de uso y página privada (`docs/uso.html`).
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

## 📷 Análisis en vivo (leer fotos)
La app manda la foto a la función `leer-foto` (`cuentas/funciones/leer-foto`), que comprueba la cuenta y el límite con `pedir_foto()` y le pide a Claude que diga qué mercado y qué gráfico se ven. El consejo lo arma la app con nuestras señales, y los % salen de `pronosticos.json` (`investigacion/pronostico_medir.py`; resultados en `investigacion/pronostico_resultados.md`). Sin la función encendida, la pestaña funciona eligiendo el mercado a mano.
1. Correr `esquema.sql` y poner la versión nueva de la política: `update ajustes set valor = '2026-12-29' where clave = 'version_politica';` (hacerlo cuando `privacidad.html` ya esté publicada: todos vuelven a aceptar).
2. En Supabase, Edge Functions > Secrets: `ANTHROPIC_API_KEY`, creada en la consola de Anthropic con un límite de gasto. Nunca va en este repositorio.
3. Publicar la función `leer-foto` (archivos `index.ts`, `lector.ts` y `servir.ts`) con la verificación de JWT encendida.
- Límites por día (hora de Bogotá), en la tabla `ajustes`: `fotos_por_persona` (10) y `fotos_total` (100).
- Modelo: secreto opcional `MODELO_FOTO`; si no está, `claude-opus-5-6`.

## Pruebas
- `deno test --allow-net --allow-env --allow-read cuentas/pruebas/probar_foto.ts`: la función de fotos, con una IA simulada.
- `sh cuentas/pruebas/probar_esquema.sh`: permisos y funciones en un Postgres temporal.
- `node cuentas/pruebas/probar_app.js`: pantallas en un navegador, con un Supabase simulado.

## 🎁 Bonos, perfiles y rangos
- Pantallas: `docs/perfil.js` y `docs/perfil.css`. Montos de los bonos: `BONOS` en `perfil.js`. Si cambian, editar también `cuentas/tabla-bonos/tabla.html` y volver a crear la imagen con `node cuentas/tabla-bonos/hacer.js`.
- Rangos, requisitos y beneficios: tabla `rangos`. Se cambian con un `update`, sin publicar la app. Requisitos posibles: `lecciones`, `dias_demo`, `dias_activos`, `anotaciones`, `ayudas`, `elegido`.
- La comunidad suma ayudas con `interno.sumar(autor, 'ayudar', clave, 5)`.
- Cuando existan los pagos, `mis_referidos()` debe devolver también `pagan` (amigos que pagan hoy). Mientras falte, la pestaña dice que los bonos no han empezado.
- Las lecciones de Velitas se leen del navegador (misma dirección web). En iPhone con la app instalada no se comparten: la persona toca "Ya la hice".
- Para publicar: correr `esquema.sql`, publicar la app y poner `version_politica` en '2027-01-03' cuando `privacidad.html` ya esté publicada.

## 👥 Comunidad
- Pantallas: `docs/muro.js` y `docs/muro.css`. Base: `cuentas/muro.sql`, que se corre **después** de `esquema.sql` y se puede repetir.
- Modera quien tenga `es_admin` y los Mentores. Solo `es_admin` borra lo ajeno, fija publicaciones o saca a alguien.
- La primera publicación de cada persona y las frases típicas de estafa (`interno.muro_sospechoso`) esperan revisión. Dos reportes ocultan una publicación. Teléfonos, correos y enlaces no entran.
- El bot avisa a quien administra si hay algo por revisar y borra las fotos que ya no usa ninguna publicación (`publicar_privado.py`).
- La app publica una vez al día, a las 7 a. m. de Bogotá, con un tema por día de la semana (`publicaciones.py`). Ver la semana que viene: `python publicaciones.py --ver`. Para pausarla: `ajustes.muro_app_dia` = '9999-12-31'.
- Fotos: cajón privado `muro`, hasta 400 KB cada una. `ajustes.muro_fotos_total` = 4000 para no pasar de 1 GB, lo gratis de Supabase.
- Para publicar: correr `muro.sql`, publicar la app, poner `version_politica` en '2027-01-04' cuando `privacidad.html` ya esté publicada y reiniciar el ciclo del bot. Luego dar `es_admin` a las personas que van a moderar.

## Marca

- El nombre sale de `docs/marca.js`; el que se ve debajo del ícono, de `docs/manifest.webmanifest`. Al cambiarlo, edita los dos y corre `cuentas/tabla-bonos/hacer.js`.
- El ícono y la entrada salen de `cuentas/marca/entrada.jpg`: los dos con los brazos cruzados. **No usar la imagen donde salen juntos con las cabezas pegadas**: la persona pidió no mostrarla; juntos, solo en poses de acción. `textos.txt` guarda lo que se pidió en Google Flow. Para cambiar tamaños o encuadre, `python3 cuentas/marca/componer.py docs`. La insignia blanca de Android se dibujó aparte. Si cambia el ícono, cambia también el nombre del archivo, para que Chrome ofrezca la actualización.
- Mentores: `docs/mentores.js` tiene los nombres (Tora, él; Shizu, ella), las frases y qué pose sale en cada momento. Las poses son `docs/ninja-pose-*.webp` (`cuentas/marca/poses.py` las recorta). Son compañeros y guías, no una pareja romántica, y nunca empujan a operar: aun en «ahora» recuerdan el monto pequeño y que se puede dejar pasar.
- Movimiento: `docs/vida.js` dobla la misma imagen (no hay videos) para que respiren, parpadeen y hagan el gesto de su pose. Una pose nueva necesita sus medidas en `POSES`; sin ellas sale quieta. `Mentor.cierre()` es el saludo de los dos al anotar una práctica o terminar una lección: sale igual si se ganó o se perdió, y nunca al entrar a una operación.
- `docs/icono-192.png` y `docs/insignia-96.png` se conservan para los avisos que envíe un bot que todavía no se haya reiniciado.

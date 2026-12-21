# 🤖 Robot de Prueba real (Exnova)

Opera **solo** en Exnova cada señal probada del Lector: ⏰ Horarios, ⚡ Vela gigante, 🔄 Rebote 15m, 🧲 Rebote 30m
(y 🌙 cripto si lo activas). Una operación por señal, monto fijo, **nunca dobla** ni intenta "recuperar".

> ⚠️ Exnova no tiene API oficial. El robot usa una librería no oficial (`exnovaapi`), eso va contra los términos de
> Exnova y la cuenta puede quedar bloqueada o congelada. Además, opciones binarias = puedes perder todo lo que pongas.
> Las señales ganaron ~55-61% en pruebas; el equilibrio con pago 83% es 54,6%. La ventaja es pequeña.

## Qué hace
- Al cierre de cada vela de 5 min lee las velas **de la propia Exnova** y aplica las mismas reglas del registro.
  Entra en los primeros segundos (entrar a tiempo es lo que más importa).
- Solo entra si Exnova tiene el **vencimiento exacto** (1–5 min, o una hora fija :00 :15 :30 :45). Si no, la anota
  como "omitida" y por qué.
- **Límites del día** (hora de Bogotá): máximo de operaciones, y pérdida máxima del día contando **solo sus propias operaciones** (las que hagas a mano en la misma cuenta no cuentan).
- No opera si el pago es menor que `pago_minimo`, si llega tarde (> 30 s) o si el mercado real está cerrado (nunca OTC).
- Anota todo en `datos\operaciones.jsonl` (y `datos\robot.log`). Si pones código y token, lo sube **cifrado** a GitHub y
  la app lo muestra en **Eficiencia → 💵 Prueba real** (contador a 100 vs. equilibrio).

## Instalar (una vez)
1. Doble clic en `instalar_robot.bat`.
2. Abre `config.ini` con el Bloc de notas: tu correo y contraseña de Exnova. Deja `modo = PRACTICE`. Revisa `moneda` (COP), `monto` (2000) y el límite del día (50.000 de pérdida, solo con las operaciones del robot). Guarda.
   Este archivo se queda en tu PC: no lo mandes a nadie.
3. (Para verlo en la app) crea un token de GitHub que solo pueda escribir en este repositorio:
   github.com → foto → Settings → Developer settings → Personal access tokens → **Fine-grained tokens** → Generate new token.
   Repository access: *Only select repositories* → `lector-de-mercado`. Permissions → Repository → **Contents: Read and write**.
   Cópialo en `github_token =` y pon el código de miembros (u otro propio) en `codigo =`.

## Probar en PRÁCTICA (antes de dinero real)
1. `..\.venv-robot\Scripts\python.exe robot.py --revisar` → entra, muestra saldo, qué está abierto y cuánto paga. No opera.
2. `..\.venv-robot\Scripts\python.exe robot.py --compra-de-prueba` → abre UNA operación de 1 en práctica a 5 min y muestra el resultado.
3. `iniciar_robot.bat` con `modo = PRACTICE` uno o dos días: mira que las órdenes salgan a tiempo (columna "Entró: +X s").

## Pasar a REAL
En `config.ini`: `modo = REAL` y `monto = ` lo acordado. Cierra la ventana del robot y abre `iniciar_robot.bat` otra vez.

## Dejarlo solo
- `iniciar_robot.bat` se reinicia solo si algo falla. No cierres esa ventana.
- `arrancar_con_windows.bat` = arranca solo al prender la PC.
- La PC debe quedar **prendida y con internet** (el robot le pide a Windows que no se duerma; si cierras la tapa del
  portátil puede dormirse igual: Panel de control → Opciones de energía → "Al cerrar la tapa: no hacer nada").
- Si Exnova pide código por SMS al entrar, el robot lo pregunta en la ventana: alguien tiene que escribirlo.

## Apagar (un solo paso)
- En la PC: `detener_robot.bat` (crea `PARAR.txt`). Encender de nuevo: `reanudar_robot.bat`.
- Desde el teléfono: en GitHub abre `robot/interruptor.txt` (rama main), lápiz ✏️, cambia `ENCENDIDO` por `APAGADO`,
  Commit. El robot lo lee cada ~2 min. Las operaciones ya abiertas terminan solas en Exnova.

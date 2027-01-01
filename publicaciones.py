"""La publicación diaria de la app en Comunidad: una al día, a las 7 a. m. de Bogotá, con un tema por día de la semana.

    python publicaciones.py reg/operaciones.enc     (lo corre el bot en cada vuelta; la base no deja que salga dos veces)
    python publicaciones.py --ver [AAAA-MM-DD]      (muestra siete días sin publicar nada)

Lunes: noticias de la semana. Martes y viernes: preguntas. Miércoles: lección de Velitas. Jueves: error común.
Sábado: cómo salieron las señales, también en las semanas malas. Domingo: preparar la semana.
Los textos no prometen ganancias y las cifras salen del registro o de las lecciones. Máximo 1.000 letras."""
import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

BOG = timezone(timedelta(hours=-5))      # Colombia no cambia la hora
DESDE, HASTA = 7, 12                     # si el bot estuvo caído toda la mañana, ese día no publica
EQUILIBRIO = 54.1                        # % para no perder con pago de 85%
LUNES_CERO = date(2027, 1, 4)          # desde aquí se cuentan las semanas para rotar los textos
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
PAIS = {"USD": "EE. UU.", "EUR": "la zona euro", "GBP": "Reino Unido", "JPY": "Japón", "AUD": "Australia", "CAD": "Canadá", "CNY": "China"}
# Las noticias llegan en inglés: (lo que dice, cómo se cuenta). Gana la primera que coincida; las demás no se publican.
NOTICIAS = [("non-farm employment change", "empleos nuevos"), ("nonfarm payrolls", "empleos nuevos"), ("unemployment rate", "desempleo"), ("unemployment claims", "pedidos de subsidio por desempleo"), ("claimant count", "pedidos de subsidio por desempleo"),
            ("employment change", "empleos nuevos"), ("average hourly earnings", "salarios"), ("average earnings", "salarios"), ("jolts", "vacantes de empleo"), ("cpi", "inflación"), ("ppi", "precios al productor"), ("pce price", "inflación"),
            ("gdp", "crecimiento de la economía"), ("retail sales", "ventas del comercio"), ("meeting minutes", "actas del banco central"), ("federal funds rate", "decisión de intereses"), ("cash rate", "decisión de intereses"), ("official bank rate", "decisión de intereses"),
            ("overnight rate", "decisión de intereses"), ("policy rate", "decisión de intereses"), ("refinancing rate", "decisión de intereses"), ("rate statement", "decisión de intereses"), ("policy statement", "decisión de intereses"), ("fomc statement", "decisión de intereses"),
            ("press conference", "rueda de prensa del banco central"), ("speaks", "habla el banco central"), ("testifies", "habla el banco central"), ("pmi", "encuesta a empresas"), ("consumer confidence", "confianza de la gente"), ("consumer sentiment", "confianza de la gente")]

PREGUNTAS = [
    "¿Qué te cuesta más: esperar una buena entrada o aceptar una pérdida?\n\nCuéntanos qué haces cuando te pasa. A otra persona le puede servir.",
    "¿Qué palabra del trading todavía no entiendes bien?\n\nEscríbela abajo, sin pena. Entre todos la explicamos con palabras sencillas.",
    "Si pudieras volver a tu primer día, ¿qué consejo te darías?",
    "¿A qué hora practicas, y por qué a esa hora?\n\nNo todas las horas se mueven igual. Comparemos.",
    "¿Cuándo fue la última vez que decidiste no entrar?\n\nEsperar también es una decisión. Cuéntanos qué viste para quedarte por fuera.",
    "¿Cómo sabes que es hora de parar por hoy?\n\nAlgunas personas paran después de cierto número de operaciones. Otras, cuando se sienten molestas. ¿Y tú?",
    "¿Qué miras primero cuando abres una gráfica?",
    "¿Qué creías del trading antes de empezar y ya no crees?",
    "¿Anotas tus operaciones en demo? ¿Qué escribes?\n\nSi no anotas, cuéntanos qué te lo hace difícil.",
    "¿Qué parte de la app te confunde o te sobra?\n\nLo leemos para mejorarla.",
]
VIERNES = [
    "Termina la semana. Publica una operación en demo que te haya enseñado algo, aunque haya salido mal.\n\n¿Qué harías igual y qué cambiarías?",
    "¿Cuál fue tu mejor decisión de esta semana?\n\nNo la que más ganó. La mejor pensada, aunque haya perdido.",
    "¿Cumpliste tu plan esta semana?\n\nResponde sí, no o a medias, y cuéntanos qué pasó.",
    "¿Entraste alguna vez por afán esta semana?\n\nNos pasa a muchos. Cuéntanos qué viste y qué harás la próxima vez.",
    "Cuéntanos una cosa que aprendiste esta semana.\n\nPuede ser pequeña: una palabra, una hora, un error.",
    "¿Cuántos días practicaste esta semana?\n\nSi fueron cero, no pasa nada. ¿Qué día te queda más fácil la próxima?",
]
LECCIONES = [
    (1, "¿Sabes leer una vela? Cada una cuenta cuatro cosas: dónde empezó el precio, dónde terminó, qué tan alto llegó y qué tan bajo.\n\nEsta es la primera lección de Velitas. Si ya la hiciste, ayuda a alguien que esté empezando."),
    (4, "Después de una mala racha, ¿cuánto te queda? Depende más de cuánto arriesgas cada vez que de la señal que uses.\n\nEn esta lección mueves la barra y lo ves con 100 decisiones sobre precios reales."),
    (5, "Una señal que acertó 58 de cada 100 veces en Bitcoin bajó a 54 cuando la probamos en otros tres mercados.\n\nEn esta lección ves sus fallas, una por una, y por qué cuatro seguidas son normales."),
    (3, "¿Por qué el precio a veces se devuelve casi en el mismo lugar? A esos lugares les decimos pisos y techos.\n\nEn esta lección aprendes a verlos y también a no confiarte."),
    (9, "Una vela gigante da ganas de entrar ya. Contamos qué pasó 1.239 veces: el movimiento siguió apenas un poco más de la mitad.\n\nEsta lección se llama «Esperar también es decidir»."),
    (2, "Hay figuras que se ven muy claras en la gráfica y no avisan nada.\n\nEn esta lección aprendes a dudar de un patrón antes de confiarle tu dinero."),
    (6, "«La tendencia es tu amiga» suena bonito. Buscamos 1.729 tendencias claras y siguieron 49 de cada 100 veces, casi como una moneda.\n\nMira los datos en esta lección."),
    (7, "El mismo momento puede verse subiendo en una gráfica y bajando en otra. Cambia cuánto dura cada vela.\n\nEn esta lección lo comparas tú."),
    (8, "En Bitcoin, a las 9 de la mañana de Colombia el precio se mueve cerca del doble que en la madrugada.\n\nMás movimiento no quiere decir más ganancia: se mueve más para los dos lados. Aquí lo ves."),
    (10, "Cuando el precio cruza la línea de promedio, el movimiento ya empezó hace rato. La línea siempre llega después.\n\nEn esta lección ves cuánto tarda."),
    (11, "En 31 anuncios de intereses de Estados Unidos, Bitcoin se movió más de lo normal. Subió en 13 y bajó en 18.\n\nSabemos que se va a mover. Para dónde, no. Aquí están los datos."),
    (12, "Probamos 46 reglas de trading. Ninguna dejó dinero en los dos periodos que miramos, después de comisiones.\n\nEn esta lección armas la tuya y la pones a prueba."),
]
ERRORES = [
    "Error común: doblar después de perder.\n\nSi empiezas con $2.000 y doblas cada vez, después de seis pérdidas seguidas ya perdiste $126.000 y la próxima te pide $128.000. Las malas rachas llegan. Usa siempre el mismo monto pequeño.",
    "Error común: entrar tarde.\n\nLa señal tenía una hora y un precio. Si ya pasaron, es otra operación. Déjala ir y espera la siguiente.",
    "Error común: creer que después de varias pérdidas «ya toca» ganar.\n\nEl mercado no sabe que perdiste. La siguiente operación no te debe nada.",
    "Error común: pasar a dinero real después de una buena semana en demo.\n\nUna semana buena puede ser suerte. Mira muchas operaciones anotadas, también las malas, antes de decidir.",
    "Error común: mirar solo las operaciones ganadas.\n\nQuien te muestra solo ganancias te está escondiendo la mitad. Aquí publicamos las dos.",
    "Error común: operar por aburrimiento.\n\nSi no hay una razón para entrar, no entrar es lo correcto. Cierra la gráfica y vuelve después.",
    "Error común: cambiar de estrategia después de dos pérdidas.\n\nDos operaciones no dicen nada, ni buenas ni malas. Anota muchas antes de juzgar.",
    "Error común: subir el monto cuando te sientes segura o seguro.\n\nSentir confianza no cambia lo que va a hacer el precio. Un mismo monto pequeño te protege de ti en los días buenos y en los malos.",
    "Error común: entrar justo antes de una noticia grande.\n\nEl precio puede saltar para los dos lados en segundos. Mira el calendario antes de empezar.",
    "Error común: creer que acertar la mitad alcanza.\n\nSi te pagan 85% al acertar y pierdes 100% al fallar, necesitas acertar más de 54 de cada 100 solo para no perder.",
]
DOMINGOS = [
    "Mañana empieza otra semana. Antes de abrir una gráfica, decide tres cosas: qué días practicas, cuántas operaciones haces como máximo y cuándo paras.\n\n¿Cuál es tu plan?",
    "Hoy el mercado de divisas está quieto casi todo el día. Es buen momento para leer lo que anotaste esta semana.\n\n¿Ves algún error que se repita?",
    "Descansar también ayuda a decidir mejor.\n\n¿Qué haces tú para despejarte después de una semana de gráficas?",
    "Ponte una meta que dependa de ti, no del mercado. «Anotar todas mis operaciones» depende de ti. «Ganar cinco seguidas», no.\n\n¿Cuál es la tuya para esta semana?",
    "¿Practicaste menos de lo que querías? Empieza con algo pequeño: una lección o una sola operación en demo bien pensada.\n\n¿Qué vas a hacer el lunes?",
]


def rota(lista, dia):
    return lista[(dia - LUNES_CERO).days // 7 % len(lista)]


def hora(t):
    h = t.astimezone(BOG)
    return f"{h.hour % 12 or 12}:{h.minute:02d} {'a. m.' if h.hour < 12 else 'p. m.'}"


def noticias(dia, eventos):
    """Las noticias fuertes que quedan de la semana. eventos: lista de Forex Factory, o None si no se pudo leer."""
    filas = {}
    for e in eventos or []:
        nombre = next((es for en, es in NOTICIAS if en in e["title"].lower()), None)
        if e["impact"] != "High" or e["country"] not in PAIS or not nombre:
            continue
        t = datetime.fromisoformat(e["date"]).astimezone(BOG)
        if dia <= t.date() < dia + timedelta(days=5):
            filas.setdefault((t, e["country"]), [])
            if nombre not in filas[t, e["country"]]:
                filas[t, e["country"]].append(nombre)
    if not filas:
        return "Empieza la semana. Antes de practicar, mira si hay noticias fuertes ese día: el precio puede saltar para los dos lados.\n\n¿Qué mercado vas a mirar esta semana?"
    orden = sorted(filas.items())
    lineas = [f"• {DIAS[t.weekday()].capitalize()}, {hora(t)}: {' y '.join(n[:2])} ({PAIS[p]})" for (t, p), n in orden[:7]]
    mas = "\n• Y otras más en el calendario." if len(orden) > 7 else ""
    return "Noticias que pueden mover el mercado esta semana, en hora de Colombia:\n\n" + "\n".join(lineas) + mas + "\n\nNadie sabe para qué lado. Cerca de esas horas, esperar es buena idea.\n\n¿Cuál vas a mirar?"


def semana(dia, filas):
    """Cómo salieron las señales de lunes a viernes. filas: [(entrada en ISO, resultado)] del registro, o None si no se pudo leer."""
    lunes = dia - timedelta(days=dia.weekday())
    res = [r for t, r in filas or [] if lunes <= datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(BOG).date() < lunes + timedelta(days=5) and r in ("gano", "perdio")]
    if not res:
        return None
    n, g = len(res), res.count("gano")
    pct = 100 * g / n
    if n < 20:
        juicio = f"Son solo {n}: muy pocas para decir si fue una buena o una mala semana."
    elif pct < EQUILIBRIO:
        juicio = "Fue una semana mala: con pago de 85% hay que acertar más de 54 de cada 100 para no perder. También la publicamos."
    else:
        juicio = "Quedó por encima de 54 de cada 100, lo que hace falta para no perder con pago de 85%. Una semana buena no asegura la próxima."
    return f"Así salieron las señales de divisas y oro esta semana:\n\n✅ Acertaron: {g}\n❌ Fallaron: {n - g}\n\nAcertaron {pct:.0f} de cada 100. {juicio}\n\nEs lo que pasó con cada señal, no lo que ganó una persona. ¿Cómo te fue a ti en demo?"


def publicacion(dia, eventos=None, filas=None):
    """(tipo, texto, enlace) de ese día."""
    d = dia.weekday()
    if d == 0:
        return "comentario", noticias(dia, eventos), None
    if d == 2:
        n, t = rota(LECCIONES, dia)
        return "comentario", t, f"leccion-{n}"
    if d == 3:
        return "comentario", rota(ERRORES, dia), None
    if d == 5:
        t = semana(dia, filas)
        return ("comentario", t, None) if t else ("pregunta", rota(PREGUNTAS, dia + timedelta(days=35)), None)
    return ("comentario" if d == 6 else "pregunta"), rota({1: PREGUNTAS, 4: VIERNES, 6: DOMINGOS}[d], dia), None


def leer_noticias():
    import requests
    try:
        r = requests.get("https://nfs.faireconomy.media/ff_calendar_thisweek.json", timeout=20, headers={"User-Agent": "lector-mercado/1.0"})
        r.raise_for_status()
        return r.json()
    except Exception as e:                   # sin calendario sale el texto general
        print(f"calendario: {e!r}")
        return None


def leer_registro(ruta):
    try:
        import paper_trader
        r = paper_trader.cargar(Path(ruta), os.environ["CLAVE_REGISTRO"])
        return list(zip(r["entrada"], r["resultado"]))
    except Exception as e:                   # nunca el contenido: solo qué tipo de error fue
        print(f"registro: {type(e).__name__}")
        return None


def main(args):
    if args[:1] == ["--ver"]:
        hoy = date.fromisoformat(args[1]) if len(args) > 1 else datetime.now(BOG).date()
        for i in range(7):
            dia = hoy + timedelta(days=i)
            tipo, texto, enlace = publicacion(dia)
            print(f"== {DIAS[dia.weekday()]} {dia} · {tipo}{' · ' + enlace if enlace else ''}\n{texto}\n")
        return 0
    url, llave, ahora = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_SECRET_KEY"), datetime.now(BOG)
    if not url or not llave or not DESDE <= ahora.hour < HASTA:
        return 0
    from publicar_privado import pedir
    dia = ahora.date()
    if not pedir(url, llave, "rpc/muro_app", {"dia": dia.isoformat()}):
        return 0
    tipo, texto, enlace = publicacion(dia, leer_noticias() if dia.weekday() == 0 else None, leer_registro(args[0]) if dia.weekday() == 5 and args else None)
    salio = pedir(url, llave, "rpc/muro_app", {"dia": dia.isoformat(), "tipo_de": tipo, "texto_de": texto, "enlace_de": enlace})
    print(f"publicación del día: {tipo}, {'publicada' if salio else 'ya estaba'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

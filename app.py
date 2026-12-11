"""Lector de Mercado · opciones binarias en Exnova (educativo). streamlit run app.py"""
from datetime import datetime, timezone
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from analisis import leer_mercado, explicar, fmt, limite_bajo, proyeccion
from datos import (MERCADOS, MONEDAS, velas_5m, velas_1m, noticias, mercado_abierto, horario_sesiones,
                   cierre_semanal, SESIONES_POR_MERCADO)

st.set_page_config(page_title="Lector de Mercado", page_icon="📈", layout="centered")
BOG = "America/Bogota"
ORDEN = {"senal": 0, "cerca_piso": 1, "cerca_techo": 1, "senal_sin_ventaja": 2, "rompio_piso": 3, "rompio_techo": 3, "noticia": 3, "esperar": 4, "error": 5}
ETIQUETA = {"senal": "🟢 Señal con ventaja", "cerca_piso": "🟡 Cerca del piso: atenta a CALL",
            "cerca_techo": "🟡 Cerca del techo: atenta a PUT", "senal_sin_ventaja": "⚪ Señal sin ventaja: no entrar",
            "noticia": "🛑 Noticia fuerte: no operar", "rompio_piso": "🔻 Rompió el piso: esperar",
            "rompio_techo": "🔺 Rompió el techo: esperar", "esperar": "⏸️ Esperar", "error": "⚠️ Sin datos"}

st.markdown("""<style>
.block-container{padding-top:1.2rem;max-width:860px}
.tarjeta{border-radius:14px;padding:14px 16px;margin:6px 0 10px;background:rgba(127,127,127,.08);line-height:1.5}
.grande{font-size:1.15rem;font-weight:600}
</style>""", unsafe_allow_html=True)

st.title("📈 Lector de Mercado")
st.caption("Explica cómo se está moviendo el mercado y qué sería lo más sensato ahora. "
           "Es educativo: no es una recomendación de inversión ni una garantía.")


@st.cache_data(ttl=900, show_spinner=False)
def historia(inst):
    return velas_5m(inst, 20)


@st.cache_data(ttl=25, show_spinner=False)
def reciente(inst):
    return velas_5m(inst, 1)


@st.cache_data(ttl=600, show_spinner=False)
def calendario():
    return noticias()


def velas(inst):
    h, r = historia(inst), reciente(inst)
    df = pd.concat([h, r])
    df = df[~df.index.duplicated(keep="last")].sort_index()
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    return df[df.index + pd.Timedelta(minutes=5) <= ahora]   # solo velas cerradas


c1, c2, c3 = st.columns(3)
minutos = c1.selectbox("Vencimiento", [5, 15, 30, 60], index=1, format_func=lambda m: f"{m} minutos")
pago = c2.number_input("Pago de Exnova (%)", 50, 100, 85, step=1, help="Lo que paga Exnova si aciertas, en este activo y vencimiento.")
saldo = c3.number_input("Saldo (USD)", 5.0, 100000.0, 50.0, step=5.0)
equilibrio = 100 / (1 + pago / 100)
monto = max(1.0, round(saldo * 0.01, 2))
st.info(f"Con un pago de {pago}% necesitas acertar **más de {equilibrio:.1f}%** de tus operaciones solo para no perder. "
        f"Monto sugerido por operación: **{monto:.2f} USD** (1% del saldo; el mínimo de Exnova es 1 USD).")

def h(t):
    return t.strftime("%I:%M %p").lstrip("0").lower().replace("am", "a.m.").replace("pm", "p.m.")


DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
sesiones = horario_sesiones()
with st.expander("🕒 Horario de los mercados hoy (hora de Bogotá)", expanded=False):
    st.dataframe(pd.DataFrame([{"Sesión": n, "Abre": f"{DIAS[a.day_of_week]} {h(a)}", "Cierra": f"{DIAS[c.day_of_week]} {h(c)}",
                                "Ahora": "🟢 abierta" if ab else "cerrada"} for n, a, c, ab in sesiones]),
                 hide_index=True, width='stretch')
    cs = cierre_semanal()
    st.caption(f"El mercado real cierra el {DIAS[cs.day_of_week]} {h(cs)} y reabre el domingo a la misma hora. "
               "El oro además pausa una hora cada día a esa misma hora. Fuera de ese horario Exnova solo muestra OTC: no operar.")


def texto_sesiones(nombre):
    partes = []
    for n, a, c, ab in sesiones:
        if n in SESIONES_POR_MERCADO[nombre]:
            partes.append(f"{n} {h(a)}–{h(c)}" + (" (abierta)" if ab else ""))
    return "Lo mueven: " + " · ".join(partes) + f" · cierre semanal {DIAS[cierre_semanal().day_of_week]} {h(cierre_semanal())}"


@st.cache_data(ttl=15, show_spinner=False)
def minuto(inst):
    return velas_1m(inst, 4)


st.subheader("📺 En vivo (velas de 1 minuto)")
c4, c5 = st.columns([2, 1])
vivo = c4.selectbox("Mercado", list(MERCADOS), key="vivo")
mins_proy = c5.selectbox("Proyección", [30, 60], format_func=lambda m: f"próximos {m} min")


@st.fragment(run_every="20s")
def panel_vivo():
    if not mercado_abierto():
        st.warning("Mercado real cerrado: no hay velas en vivo (Exnova solo ofrece OTC ahora).")
        return
    try:
        m1 = minuto(MERCADOS[vivo])
    except Exception as ex:
        st.warning(f"No llegaron precios en vivo: {ex}")
        return
    if m1.empty:
        st.warning("Sin velas recientes.")
        return
    d = m1.iloc[-90:]
    lectura = st.session_state.get("lecturas", {}).get(vivo)
    sesgo = None
    if lectura and lectura.get("senal") and lectura["senal"]["ventaja"]:
        sesgo = (lectura["senal"]["dir"], lectura["stats"][lectura["senal"]["tipo"]]["acierto"])
    pr = proyeccion(m1, mins_proy)
    x = [t.tz_convert(BOG) for t in pr["tiempos"]]
    fig = go.Figure(go.Candlestick(x=d.index.tz_convert(BOG), open=d.open, high=d.high, low=d.low, close=d.close,
                                   name="Precio", increasing_line_color="#1a9e5a", decreasing_line_color="#d1495b"))
    fig.add_scatter(x=x + x[::-1], y=list(pr["b80"][1]) + list(pr["b80"][0])[::-1], fill="toself",
                    fillcolor="rgba(59,130,246,.12)", line=dict(width=0), name="80% de los casos")
    fig.add_scatter(x=x + x[::-1], y=list(pr["b50"][1]) + list(pr["b50"][0])[::-1], fill="toself",
                    fillcolor="rgba(59,130,246,.25)", line=dict(width=0), name="50% de los casos")
    fig.add_scatter(x=x, y=pr["centro"], line=dict(color="#3b82f6", dash="dot", width=1), name="Precio actual")
    if lectura:
        fig.add_hline(y=lectura["piso"], line=dict(color="#1a9e5a", dash="dash"), annotation_text="piso 5h")
        fig.add_hline(y=lectura["techo"], line=dict(color="#d1495b", dash="dash"), annotation_text="techo 5h")
    fig.update_layout(height=380, margin=dict(l=0, r=0, t=10, b=0), xaxis_rangeslider_visible=False,
                      legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig, width='stretch', key="grafico_vivo")
    lo, hi = pr["rango80"]
    p = lambda v: fmt(v, vivo)
    texto = (f"Precio {p(m1.close.iloc[-1])} (vela de las {h(m1.index[-1].tz_convert(BOG))}). "
             f"En los próximos {mins_proy} minutos, 8 de cada 10 veces el precio termina entre **{p(lo)}** y **{p(hi)}**. ")
    if sesgo:
        texto += f"Hay una señal con ventaja comprobada hacia **{sesgo[0]}** (acertó {sesgo[1]}% en los últimos días)."
    else:
        texto += "Ninguna dirección tiene ventaja comprobada ahora: la nube está centrada (50/50)."
    st.markdown(texto)
    st.caption(f"{texto_sesiones(vivo)}. Se actualiza solo cada 20 segundos; los precios gratuitos pueden llegar "
               "con hasta 1–2 minutos de retraso. Compara con el precio de Exnova.")


panel_vivo()
st.divider()

if st.button("🔍 Analizar ahora", type="primary", width='stretch'):
    st.session_state["pedido"] = datetime.now(timezone.utc)

if "pedido" not in st.session_state:
    st.write("Pulsa **Analizar ahora** cuando quieras una lectura. Tarda unos segundos la primera vez.")
    st.stop()

ahora = pd.Timestamp(datetime.now(timezone.utc))
if not mercado_abierto(ahora):
    st.error("El mercado real de divisas está cerrado (viernes 4–5 p.m. a domingo 4–5 p.m., hora de Bogotá). "
             "Exnova solo ofrece activos **OTC**, que no siguen el mercado real: no operar.")
    st.stop()

cal = calendario()
resultados = []
barra = st.progress(0.0, text="Leyendo precios en vivo...")
for k, (nombre, inst) in enumerate(MERCADOS.items()):
    barra.progress((k + 1) / len(MERCADOS), text=f"Analizando {nombre}...")
    try:
        df = velas(inst)
        if len(df) < 300:
            raise ValueError("pocos datos")
        r = leer_mercado(df, minutos, pago)
        r["nombre"], r["hora_datos"] = nombre, df.index[-1] + pd.Timedelta(minutes=5)
        st.session_state.setdefault("lecturas", {})[nombre] = {k: r[k] for k in ("senal", "stats", "piso", "techo")}
        if cal is not None:
            cerca = cal[cal.country.isin(MONEDAS[nombre]) & (cal.hora >= ahora - pd.Timedelta(minutes=15)) &
                        (cal.hora <= ahora + pd.Timedelta(minutes=max(30, minutos + 15)))]
            if len(cerca):
                e = cerca.iloc[0]
                r["estado"] = "noticia"
                r["noticia"] = f"{e.title} ({e.country}) a las {e.hora.tz_convert(BOG):%I:%M %p}"
    except Exception as ex:
        r = {"nombre": nombre, "estado": "error", "error": str(ex)}
    resultados.append(r)
barra.empty()
resultados.sort(key=lambda r: ORDEN[r["estado"]])

hora_b = ahora.tz_convert(BOG)
st.subheader(f"Lectura de las {hora_b:%I:%M %p} (Bogotá) · vencimiento {minutos} min")
if cal is None:
    st.warning("No pude leer el calendario de noticias. Revísalo a mano antes de operar.")

resumen = []
for r in resultados:
    resumen.append({"Mercado": r["nombre"], "Estado": ETIQUETA[r["estado"]],
                    "Dirección": (r.get("senal") or {}).get("dir", "—"),
                    "Tendencia 5 min": r.get("tendencia", "—")})
st.dataframe(pd.DataFrame(resumen), hide_index=True, width='stretch')

texto_whatsapp = [f"📈 Lector de Mercado · {hora_b:%d/%m %I:%M %p} (Bogotá) · vencimiento {minutos} min"]
for r in resultados:
    nombre = r["nombre"]
    with st.expander(f"{ETIQUETA[r['estado']]} · {nombre}", expanded=r["estado"] in ("senal", "cerca_piso", "cerca_techo")):
        if r["estado"] == "error":
            st.write(f"No llegaron precios: {r['error']}")
            continue
        p = lambda x: fmt(x, nombre)
        lineas, accion = explicar(r, nombre, minutos)
        if r["estado"] == "noticia":
            accion = f"No operar ahora: noticia fuerte {r['noticia']}. Los precios saltan sin aviso alrededor de las noticias."
        st.markdown(f"<div class='tarjeta'><div class='grande'>{accion}</div></div>", unsafe_allow_html=True)
        for l in lineas:
            st.write("• " + l)
        st.write("• " + texto_sesiones(nombre))
        if r["encima"] or r["debajo"]:
            st.write("Techos cercanos: " + (", ".join(f"{p(x)} ({n} toques)" for x, n in r["encima"]) or "—"))
            st.write("Pisos cercanos: " + (", ".join(f"{p(x)} ({n} toques)" for x, n in r["debajo"]) or "—"))
        d = r["df"].iloc[-120:]
        fig = go.Figure(go.Candlestick(x=d.index.tz_convert(BOG), open=d.open, high=d.high, low=d.low, close=d.close,
                                       name="Precio", increasing_line_color="#1a9e5a", decreasing_line_color="#d1495b"))
        fig.add_scatter(x=d.index.tz_convert(BOG), y=d.ema20, name="Media 20", line=dict(width=1.3, color="#3b82f6"))
        fig.add_scatter(x=d.index.tz_convert(BOG), y=d.ema50, name="Media 50", line=dict(width=1.3, color="#f59e0b"))
        fig.add_hline(y=r["piso"], line=dict(color="#1a9e5a", dash="dash"), annotation_text="piso 5h")
        fig.add_hline(y=r["techo"], line=dict(color="#d1495b", dash="dash"), annotation_text="techo 5h")
        for x, _ in r["encima"] + r["debajo"]:
            fig.add_hline(y=x, line=dict(color="rgba(127,127,127,.5)", width=1))
        fig.update_layout(height=360, margin=dict(l=0, r=0, t=10, b=0), xaxis_rangeslider_visible=False,
                          legend=dict(orientation="h", y=1.08), showlegend=True)
        st.plotly_chart(fig, width='stretch')
        st.caption("Prueba de los últimos 20 días con vencimiento de "
                   f"{minutos} min: " + " · ".join(
                       f"{'Rebote' if c == 'rebote' else 'Continuación'}: {s['acierto']}% en {s['n']} casos"
                       if s["n"] else f"{c}: sin casos" for c, s in r["stats"].items()) +
                   f" · Precios hasta las {r['hora_datos'].tz_convert(BOG):%I:%M %p}. "
                   "Compara siempre con el precio de Exnova antes de decidir.")
        if r["estado"] in ("senal", "cerca_piso", "cerca_techo", "noticia"):
            texto_whatsapp.append(f"\n*{nombre}*: {accion}")
        if r["estado"] in ("senal", "senal_sin_ventaja"):
            reg = st.session_state.setdefault("registro", [])
            clave = (nombre, str(r["df"].index[-1]), minutos)
            if clave not in {x["clave"] for x in reg}:
                reg.append({"clave": clave, "hora_bogota": f"{hora_b:%Y-%m-%d %H:%M}", "mercado": nombre,
                            "direccion": r["senal"]["dir"], "tipo": r["senal"]["tipo"], "con_ventaja": r["senal"]["ventaja"],
                            "precio": r["precio"], "vencimiento_min": minutos, "pago_pct": pago})

texto_whatsapp.append("\nEducativo, no es recomendación de inversión. Solo mercado real, nunca OTC.")
st.divider()
st.subheader("Para WhatsApp")
st.code("\n".join(texto_whatsapp) if len(texto_whatsapp) > 2 else
        texto_whatsapp[0] + "\n\nNingún mercado muestra una entrada clara ahora. Hoy la mejor jugada es esperar.\n" + texto_whatsapp[-1],
        language=None)
reg = st.session_state.get("registro", [])
if reg:
    st.subheader("Registro de señales de esta sesión")
    tabla = pd.DataFrame(reg).drop(columns="clave")
    st.dataframe(tabla, hide_index=True, width='stretch')
    st.download_button("Descargar registro (CSV)", tabla.to_csv(index=False).encode("utf-8"), "registro_senales.csv", "text/csv")
st.caption("Fuente de precios: Dukascopy (gratis, casi igual a Exnova). Noticias: Forex Factory. "
           "Las opciones binarias pierden dinero para la mayoría de personas; usa montos pequeños.")

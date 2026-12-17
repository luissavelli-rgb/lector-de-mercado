"""Lector de Mercado · opciones binarias en Exnova (educativo). streamlit run app.py"""
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
import importlib, os
import datos as _datos, analisis as _analisis, lectura as _lectura, horarios as _horarios, rebote15 as _rebote15, historial as _historial

# En Streamlit Cloud, al subir código nuevo los módulos ya importados no se recargan solos.
for _mod in (_datos, _analisis, _lectura, _horarios, _rebote15, _historial):
    _mt = os.path.getmtime(_mod.__file__)
    _antes = getattr(_mod, "_mtime", None)
    if (_antes is None and _mod is not _datos) or (_antes is not None and _mt > _antes):
        importlib.reload(_mod)
    _mod._mtime = _mt
from analisis import leer_mercado, explicar, fmt, limite_bajo, proyeccion, MIN_CASOS
from datos import (MERCADOS, MONEDAS, velas_5m, velas_1m, noticias, mercado_abierto, horario_sesiones,
                   cierre_semanal, SESIONES_POR_MERCADO, SESIONES)
from horarios import proximos, en_vivo, HORARIOS, del_dia, dia_habil, MENSUAL, NOTAS, LONDRES
from historial import senales as senales_hist, marcador
from rebote15 import estado as estado_rebote, VENC as VENC_REB, PRUEBA as PRUEBA_REB, en_ventana
from lectura import wilson, probabilidades, nube, stats_patrones, razones, niveles_5m, zonas_entrada, texto_zona, ZONAS, radar_mercado, proximos_niveles, marcar_patrones, NOMBRES

st.set_page_config(page_title="Lector de Mercado", page_icon="📈", layout="centered")
BOG = "America/Bogota"
ORDEN = {"senal": 0, "cerca_piso": 1, "cerca_techo": 1, "senal_sin_ventaja": 2, "rompio_piso": 3, "rompio_techo": 3, "noticia": 3, "esperar": 4, "error": 5}
ETIQUETA = {"senal": "🟢 Señal con ventaja", "cerca_piso": "🟡 Cerca del piso: atenta a CALL",
            "cerca_techo": "🟡 Cerca del techo: atenta a PUT", "senal_sin_ventaja": "⚪ Señal sin ventaja: no entrar",
            "noticia": "🛑 Noticia fuerte: no operar", "rompio_piso": "🔻 Rompió el piso: esperar",
            "rompio_techo": "🔺 Rompió el techo: esperar", "esperar": "⏸️ Esperar", "error": "⚠️ Sin datos"}

st.markdown("""<style>
.block-container{padding-top:3.4rem;max-width:860px}
.tarjeta{border-radius:14px;padding:14px 16px;margin:6px 0 10px;background:rgba(127,127,127,.08);line-height:1.5}
.grande{font-size:1.15rem;font-weight:600}
.ya{border-radius:14px;padding:10px 12px;text-align:center;border:2px solid transparent;animation:flash 1.4s ease-out}
@keyframes flash{0%{box-shadow:0 0 0 4px #60a5fa,0 0 18px #60a5fa;transform:scale(1.04)}100%{transform:scale(1)}}
.ya-c{background:rgba(22,163,74,.16)}.ya-p{background:rgba(220,38,38,.16)}.ya-best{border-color:#facc15;box-shadow:0 0 12px rgba(250,204,21,.45)}
.ya-num{font-size:2rem;font-weight:900;line-height:1.1}
.radar{border-radius:12px;padding:10px 14px;margin:4px 0;border-left:8px solid}
.r-call{background:rgba(22,163,74,.18);border-color:#16a34a}.r-put{background:rgba(220,38,38,.18);border-color:#dc2626}
.r-gris{opacity:.62}.r-top{font-size:1.08rem;font-weight:800}
.chip{display:inline-block;padding:4px 11px;border-radius:999px;margin:3px 4px 3px 0;font-size:.92rem}
.on{background:rgba(34,197,94,.20);font-weight:700}
.off{background:rgba(127,127,127,.10);color:#8b8b8b;opacity:.55;text-decoration:line-through}
.veredicto{border-radius:14px;padding:14px 16px;margin:8px 0;line-height:1.45}
.v-alc{background:rgba(34,197,94,.16);border:2px solid #22c55e}
.v-baj{background:rgba(239,68,68,.14);border:2px solid #ef4444}
.v-neu{background:rgba(127,127,127,.10);border:2px solid rgba(127,127,127,.45)}
.barra{display:flex;height:26px;border-radius:8px;overflow:hidden;margin-top:8px;font-weight:700;font-size:.9rem;color:#fff}
.barra div{display:flex;align-items:center;justify-content:center}
[data-testid=stLayoutWrapper]:has(> .st-key-avisos){position:sticky;top:64px;z-index:999}
.st-key-avisos{background:#0f172a;border:1px solid #334155;border-radius:12px;
 padding:6px 10px;box-shadow:0 6px 16px rgba(0,0,0,.35);color:#e2e8f0}
.aviso-vacio span{font-weight:400;font-size:.75rem;color:#94a3b8}
.aviso-vacio{color:#cbd5e1;font-size:.9rem;padding:4px 2px}
.av-card{touch-action:pan-y;user-select:none;-webkit-user-select:none;cursor:pointer;border-radius:12px;padding:8px 12px;
 border:2px solid;position:relative;color:#fff}
.av-c{background:rgba(22,163,74,.26);border-color:#16a34a}.av-p{background:rgba(220,38,38,.26);border-color:#dc2626}
.av-top{display:flex;justify-content:space-between;gap:8px;font-size:.8rem;color:#e2e8f0;padding-right:26px}
.av-main{font-size:1.08rem;font-weight:800;margin:2px 0;line-height:1.3}
.av-sub{font-size:.72rem;color:#cbd5e1;opacity:.85}
.av-cerrar{position:absolute;top:2px;right:6px;font-size:1.1rem;color:#e2e8f0;padding:2px 7px}
.av-nuevo{animation:pulso 1.1s ease-in-out 4}
@keyframes pulso{50%{box-shadow:0 0 0 4px #facc15,0 0 16px #facc15}}
.parpadea{animation:parpadeo 1s ease-in-out infinite}
@keyframes parpadeo{50%{background:rgba(250,204,21,.55);border-color:#facc15;box-shadow:0 0 0 3px #facc15,0 0 18px #facc15}}
@media (pointer:coarse){.st-key-av_btns{display:none}}
.st-key-av_btns [data-testid=stHorizontalBlock]{flex-wrap:nowrap!important;gap:.4rem}
.op-head{border-radius:14px;padding:12px 16px;border:2px solid;display:flex;align-items:center;gap:16px;color:#fff}
.op-dir{font-size:2rem;font-weight:900;line-height:1}
.op-c{background:#15803d;border-color:#22c55e}.op-p{background:#b91c1c;border-color:#ef4444}
.op-estado{border-radius:14px;padding:12px 16px;margin:10px 0;background:#0f172a;border:2px solid #334155;color:#e2e8f0;text-align:center}
.op-estado .big{font-size:1.9rem;font-weight:900;color:#fff;font-variant-numeric:tabular-nums}
.calc{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0}
.calc div{background:rgba(127,127,127,.10);border-radius:12px;padding:10px 12px}
.calc span{display:block;font-size:.8rem;opacity:.75}.calc b{font-size:1.5rem}
.cuenta{font-variant-numeric:tabular-nums}
</style>""", unsafe_allow_html=True)

def _p_vivo(): pass
def _p_hor(): pass
def _p_hist(): pass
def _p_det(): pass
def _p_op(): pass
def _p_calc(): pass


PAG_VIVO = st.Page(_p_vivo, title="En vivo", icon="📺", default=True)
PAG_OP = st.Page(_p_op, title="Operar", icon="🎯", url_path="operar")
PAG_CALC = st.Page(_p_calc, title="Calculadora", icon="🧮", url_path="calculadora")
PAG_HOR = st.Page(_p_hor, title="Horarios de hoy", icon="⏰", url_path="horarios")
PAG_HIST = st.Page(_p_hist, title="Historial", icon="📒", url_path="historial")
PAG_DET = st.Page(_p_det, title="Detalle de señal", icon="🔎", url_path="detalle")
_pg = st.navigation([PAG_VIVO, PAG_OP, PAG_HOR, PAG_HIST, PAG_DET, PAG_CALC], position="top")
_pg.run()
PAGINA = _pg.title
# La app está en español: que Chrome no la "traduzca" (cambiaba CALL por LLAMAR)
components.html(r"""<script>try{
const w=window.parent,d=w.document;d.documentElement.lang='es';d.documentElement.setAttribute('translate','no');
if(!d.querySelector('meta[name=google]')){const m=d.createElement('meta');m.name='google';m.content='notranslate';d.head.appendChild(m);}
if(!w.__lectorV2){w.__lectorV2=1;
 const f2=x=>String(x).padStart(2,'0');
 const fmt=s=>{s=Math.max(0,Math.ceil(s));const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;return h?h+' h '+f2(m)+' min':m+':'+f2(x)};
 // cuentas regresivas: <b class="cuenta cu-MILISEGUNDOS">; a 2 min o menos parpadea en amarillo
 w.setInterval(()=>{const now=Date.now();let urge=false;
  d.querySelectorAll('.cuenta').forEach(e=>{const m=e.className.match(/cu-(\d+)/);if(!m)return;
   const s=(+m[1]-now)/1000;e.textContent=s>0?fmt(s):'¡ya!';
   const caja=e.closest('.urge-box');
   if(caja&&!e.classList.contains('nourge')){const u=s>0&&s<=120;caja.classList.toggle('parpadea',u);urge=urge||u;}});
  const av=d.querySelector('.st-key-avisos');if(av)av.classList.toggle('parpadea',!!(av.querySelector('.av-card.parpadea')));
 },500);
 // aviso de arriba: tocar = abrir; deslizar a un lado = descartar y ver el siguiente
 let card=null,sx=0,sy=0,moved=false;
 const btn=k=>{const b=d.querySelector('.st-key-'+k+' button');if(b)b.click();};
 d.addEventListener('pointerdown',e=>{const c=e.target.closest&&e.target.closest('.av-card');if(!c)return;
  if(e.target.closest('.av-cerrar')){btn('av_x');return;}
  card=c;sx=e.clientX;sy=e.clientY;moved=false;c.style.transition='none';},true);
 d.addEventListener('pointermove',e=>{if(!card)return;const dx=e.clientX-sx;if(Math.abs(dx)>8)moved=true;
  if(moved){card.style.transform='translateX('+dx+'px)';card.style.opacity=String(Math.max(.25,1-Math.abs(dx)/320));}},true);
 d.addEventListener('pointerup',e=>{if(!card)return;const c=card;card=null;const dx=e.clientX-sx;
  c.style.transition='transform .18s,opacity .18s';
  if(Math.abs(dx)>70){c.style.transform='translateX('+(dx>0?420:-420)+'px)';c.style.opacity='0';w.setTimeout(()=>btn('av_x'),170);const t0=c.textContent,ini=Date.now();const vuelve=()=>{const nuevo=d.querySelector('.av-card');if(nuevo!==c||c.textContent!==t0||Date.now()-ini>4000){c.style.transition='none';c.style.transform='';c.style.opacity='';}else w.setTimeout(vuelve,100);};w.setTimeout(vuelve,250);}
  else{c.style.transform='';c.style.opacity='';if(!moved&&Math.abs(e.clientY-sy)<10)btn('av_abrir');}},true);
 d.addEventListener('pointercancel',()=>{if(card){card.style.transform='';card.style.opacity='';card=null;}},true);
}}catch(x){}</script>""", height=1)
ZONA_AVISOS = st.container(key="avisos")   # barra de oportunidades: siempre lo primero

st.markdown("<div style='font-size:1.5rem;font-weight:800;margin:4px 0 0'>📈 Lector de Mercado</div>", unsafe_allow_html=True)
st.caption("Educativo: no es una recomendación de inversión ni una garantía.")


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


VENCS = [5, 10, 15, 30, 60]
_DEF = {"min": 15, "pago": 85, "saldo": 50.0}


def _cfg_inicial():
    """Ajustes guardados en el enlace (así sobreviven si se recarga la página)."""
    q = st.query_params

    def num(k, d, lo, hi, tipo):
        try:
            v = tipo(q.get(k, d))
            return v if lo <= v <= hi else d
        except Exception:
            return d
    c = {"min": num("v", 15, 5, 60, int), "pago": num("p", 85, 50, 100, int), "saldo": num("s", 50.0, 5.0, 100000.0, float)}
    if c["min"] not in VENCS:
        c["min"] = 15
    try:
        c["ex_m"] = [list(MERCADOS)[int(i)] for i in q.get("ex_m", "").split(",") if i != ""] if "ex_m" in q else list(MERCADOS)
        c["ex_v"] = [int(v) for v in q.get("ex_v", "").split(",") if v != "" and int(v) in VENCS] if "ex_v" in q else list(VENCS)
    except Exception:
        c["ex_m"], c["ex_v"] = list(MERCADOS), list(VENCS)
    return c


if "cfg" not in st.session_state:
    st.session_state["cfg"] = _cfg_inicial()
CFG = st.session_state["cfg"]


def _a_url():
    """Escribe en el enlace solo lo que no es el valor de siempre."""
    q = {"v": str(CFG["min"]), "p": str(CFG["pago"]), "s": f"{CFG['saldo']:g}",
         "ex_m": ",".join(str(list(MERCADOS).index(m)) for m in CFG["ex_m"]), "ex_v": ",".join(str(v) for v in CFG["ex_v"])}
    base = {"v": "15", "p": "85", "s": "50", "ex_m": ",".join(str(i) for i in range(len(MERCADOS))),
            "ex_v": ",".join(str(v) for v in VENCS)}
    for k, v in q.items():
        if v == base[k]:
            if k in st.query_params:
                del st.query_params[k]
        elif st.query_params.get(k) != v:
            st.query_params[k] = v


_a_url()
minutos, pago, saldo = CFG["min"], CFG["pago"], CFG["saldo"]
EX_MERC = set(CFG["ex_m"])
EX_MIN = set(CFG["ex_v"])


def puedo(m, mins=None):
    """¿Se puede operar en Exnova ahora este mercado (y este vencimiento)?"""
    return m in EX_MERC and (mins is None or mins in EX_MIN)


equilibrio = 100 / (1 + pago / 100)
monto = max(1.0, round(saldo * 0.01, 2))


def pagina_calculadora():
    st.header("🧮 Calculadora")

    def guardar():
        for k in ("min", "pago", "saldo", "ex_m", "ex_v"):
            if f"w_{k}" in st.session_state:
                CFG[k] = st.session_state[f"w_{k}"]
        _a_url()
    for k in ("min", "pago", "saldo", "ex_m", "ex_v"):
        if f"w_{k}" not in st.session_state:
            st.session_state[f"w_{k}"] = CFG[k]
    c1, c2 = st.columns(2)
    c1.number_input("Pago de Exnova (%)", 50, 100, step=1, key="w_pago", on_change=guardar,
                    help="Lo que paga Exnova si aciertas, en ese activo y vencimiento.")
    c2.number_input("Mi saldo (USD)", 5.0, 100000.0, step=5.0, key="w_saldo", on_change=guardar)
    ganas = monto * pago / 100
    st.markdown(f"<div class='calc'><div><span>Necesitas acertar más de</span><b>{equilibrio:.1f}%</b></div>"
                f"<div><span>Monto por operación (1%)</span><b>{monto:.2f} USD</b></div>"
                f"<div><span>Si aciertas</span><b style='color:#22c55e'>+{ganas:.2f}</b></div>"
                f"<div><span>Si fallas</span><b style='color:#ef4444'>−{monto:.2f}</b></div></div>", unsafe_allow_html=True)
    st.caption(f"Con {pago}% de pago, de cada 100 operaciones necesitas ganar {int(equilibrio) + 1} solo para no perder. "
               "Nunca más del 1–2% del saldo por operación, y nada de martingala (doblar después de perder).")
    with st.expander("🏦 Lo que Exnova ofrece ahora"):
        st.caption("Desmarca lo que Exnova tenga cerrado o no deje elegir: los avisos solo mostrarán lo que puedes operar.")
        st.multiselect("Mercados disponibles en Exnova", list(MERCADOS), key="w_ex_m", on_change=guardar)
        st.multiselect("Vencimientos que ofrece", VENCS, key="w_ex_v", on_change=guardar, format_func=lambda v: f"{v} min")
        st.selectbox("Vencimiento para 'Analizar ahora'", VENCS, key="w_min", on_change=guardar,
                     format_func=lambda m: f"{m} minutos")
    st.caption("Se guarda solo, en este enlace.")


def h(t):
    return t.strftime("%I:%M %p").lstrip("0").lower().replace("am", "a.m.").replace("pm", "p.m.")


DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
sesiones = horario_sesiones()
abiertas = {n for n, a, c, ab in sesiones if ab}
PARES_SESION = {s: [m for m, ss in SESIONES_POR_MERCADO.items() if s in ss] for s in SESIONES}
activos = [m for m in MERCADOS if set(SESIONES_POR_MERCADO[m]) & abiertas]
inactivos = [m for m in MERCADOS if m not in activos]
if not activos:          # por si acaso: nunca dejar la app vacía
    activos, inactivos = list(MERCADOS), []

def panel_sesiones():
    with st.expander("🕒 Sesiones y pares que se mueven ahora (hora de Bogotá)", expanded=False):
        tabla_s = pd.DataFrame([{"Sesión": n, "Abre": f"{DIAS[a.day_of_week]} {h(a)}", "Cierra": f"{DIAS[c.day_of_week]} {h(c)}",
                                 "Ahora": "🟢 abierta" if ab else "cerrada", "Pares que mueve": ", ".join(PARES_SESION[n])}
                                for n, a, c, ab in sesiones])
        gris = lambda fila: ["color:#7c7c7c" if fila["Ahora"] == "cerrada" else "font-weight:bold" for _ in fila]
        st.dataframe(tabla_s.style.apply(gris, axis=1), hide_index=True, width='stretch')
        st.markdown("**Pares para operar ahora:** " + "".join(f"<span class='chip on'>🟢 {m}</span>" for m in activos) +
                    ("<br><span style='font-size:.85rem;opacity:.7'>Fuera de su sesión (poco movimiento, mejor no):</span> " +
                     "".join(f"<span class='chip off'>{m}</span>" for m in inactivos) if inactivos else ""),
                    unsafe_allow_html=True)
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


@st.cache_data(ttl=25, show_spinner=False)
def precio_rapido(inst):
    return velas_1m(inst, 1)


@st.cache_data(ttl=900, show_spinner=False)
def minuto_hist(inst):
    return velas_1m(inst, 72)


def velas1(inst):
    df = pd.concat([minuto_hist(inst), minuto(inst)])
    df = df[~df.index.duplicated(keep="last")].sort_index()
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    return df[df.index + pd.Timedelta(minutes=1) <= ahora]   # solo velas cerradas


def _refrescar():
    """Botón Actualizar: borra los precios guardados para pedirlos de nuevo ya."""
    for f in (minuto, precio_rapido, reciente, prob_cache):
        try:
            f.clear()
        except Exception:
            pass
    st.session_state["refrescos"] = st.session_state.get("refrescos", 0) + 1


def velas_parcial(inst):
    """Velas de 5 min cerradas + la vela de 5 min que se está formando (armada con las velas de 1 min)."""
    m5 = velas(inst)
    try:
        m1 = velas1(inst)
    except Exception:
        return m5
    if len(m5) == 0 or len(m1) == 0:
        return m5
    t = m5.index[-1] + pd.Timedelta(minutes=5)
    r = m1[m1.index >= t]
    if len(r) == 0:
        return m5
    parcial = pd.DataFrame({"open": [r.open.iloc[0]], "high": [r.high.max()], "low": [r.low.min()],
                            "close": [r.close.iloc[-1]]}, index=pd.DatetimeIndex([t]))
    return pd.concat([m5, parcial])


@st.cache_data(ttl=60, show_spinner=False)
def prob_cache(inst, ultima, mins):
    return probabilidades(velas_parcial(inst), mins)


@st.cache_data(ttl=300, show_spinner=False)
def zonas_cache(inst, ultima, eq):
    return zonas_entrada(velas(inst), eq)


@st.cache_data(ttl=900, show_spinner=False)
def patrones_cache(inst, mins):
    return stats_patrones(minuto_hist(inst), mins)


def reloj():
    """Hora de Bogotá con segundos y cuenta regresiva del cierre de cada vela (corre en el navegador)."""
    components.html("""
<div id="r" style="font-family:'Source Sans Pro',sans-serif;display:flex;flex-wrap:wrap;gap:6px"></div>
<script>
const f2=x=>String(x).padStart(2,'0'), mmss=s=>Math.floor(s/60)+':'+f2(s%60);
const pill=(t,v,c)=>`<div style="background:${c};color:#fff;border-radius:10px;padding:4px 11px">
 <div style="font-size:11px;opacity:.85">${t}</div><b style="font-size:19px;font-variant-numeric:tabular-nums">${v}</b></div>`;
const opt={timeZone:'America/Bogota',hour:'numeric',minute:'2-digit',hour12:true};
function tick(){const n=new Date(),s=n.getUTCSeconds(),m=n.getUTCMinutes();
 const hora=n.toLocaleTimeString('es-CO',{...opt,second:'2-digit'});
 const ini=new Date(Math.floor(n.getTime()/60000)*60000).toLocaleTimeString('es-CO',opt);
 const r1=60-s,r5=(4-m%5)*60+60-s,r15=(14-m%15)*60+60-s;
 document.getElementById('r').innerHTML=pill('Hora Bogotá',hora,'#111827')+
  pill('Vela 1 min ('+ini+') cierra en',mmss(r1),r1<=10?'#b91c1c':'#1d4ed8')+
  pill('Vela 5 min cierra en',mmss(r5),'#334155')+pill('Vela 15 min cierra en',mmss(r15),'#334155');}
tick();setInterval(tick,250);
</script>""", height=62)


def calc_radar():
    """Mercados abiertos tocando (o a punto de tocar) su piso o techo."""
    todos = []
    for m in activos:
        if not puedo(m):
            continue
        inst = MERCADOS[m]
        try:
            m5 = velas(inst)
            if len(m5) < 300:
                continue
            zs = zonas_cache(inst, str(m5.index[-1]), round(equilibrio, 1))
            pr_now = precio_rapido(inst)
            precio = float(pr_now.close.iloc[-1]) if len(pr_now) else float(m5.close.iloc[-1])
            for a in radar_mercado(m5, zs, precio):
                a["mercado"] = m
                z = zs.get(a.get("clave"))
                if z:   # el mejor vencimiento entre los que Exnova ofrece
                    val = [f for f in z["filas"] if f["n"] >= 25 and f["min"] in EX_MIN]
                    a["mejor"] = max(val, key=lambda f: f["lim"]) if val else None
                todos.append(a)
        except Exception:
            continue
    bueno = lambda a: a["mejor"] is not None and a["mejor"]["ventaja"]
    todos.sort(key=lambda a: (not bueno(a), a["tipo"] != "senal", a.get("dist", 0)))
    return todos


@st.fragment(run_every="30s")
def radar():
    """Mira todos los mercados abiertos a la vez y avisa dónde hay una entrada o una a punto de darse."""
    if not mercado_abierto():
        return
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    seg = int((ahora.ceil("5min") - ahora).total_seconds())
    todos = calc_radar()
    bueno = lambda a: a["mejor"] is not None and a["mejor"]["ventaja"]
    with st.expander("📡 Radar: mercados tocando su piso o techo"):
        st.caption(f"Próxima vela de 5 min cierra en {seg // 60}:{seg % 60:02d}")
        if not todos:
            st.caption("Ningún mercado abierto está tocando ni a punto de tocar su piso o techo. Se revisa solo cada 30 s.")
            return
        for i, a in enumerate(todos[:8]):
            m = a["mejor"]
            stats = (f"mejor vencimiento <b>{m['min']} min</b> · acertó {m['acierto']:.0f}% en {m['n']} casos · "
                     + ("✅ vale la pena" if bueno(a) else "❌ sin ventaja comprobada")) if m else "pocos casos para medir"
            flecha = "⬆️ CALL" if a["dir"] == "CALL" else "⬇️ PUT"
            clase = ("r-call" if a["dir"] == "CALL" else "r-put") + ("" if bueno(a) else " r-gris")
            if a["tipo"] == "senal":
                cab = f"🔔 {a['mercado']} · {flecha} · {a['titulo']} AHORA"
                cuerpo = f"Pasó en la vela de 5 min que acaba de cerrar. Vale hasta que cierre la próxima ({seg // 60}:{seg % 60:02d})."
            else:
                nivel = fmt(a["nivel"], a["mercado"])
                cab = f"⏳ {a['mercado']} · posible {flecha} · {a['titulo']}"
                cuerpo = f"El precio está a {a['dist']:.1f} ATR de {nivel}. Solo cuando {a['regla']}."
            c1, c2 = st.columns([5, 1])
            c1.markdown(f"<div class='radar {clase}'><div class='r-top'>{cab}</div><div>{cuerpo}</div>"
                        f"<div style='font-size:.88rem;margin-top:3px'>{stats}</div></div>", unsafe_allow_html=True)
            if c2.button("Ver ▶", key=f"radar_{i}_{a['mercado']}_{a['clave']}", width='stretch'):
                st.session_state["ir_a"] = a["mercado"]
                st.rerun()
        st.caption("✅ = esa entrada superó tu equilibrio en los últimos 20 días; gris = no lo superó (solo demo). "
                   "Pulsa 'Ver' para abrir ese mercado en el gráfico. Se revisa solo cada 30 s.")


def calc_rebote():
    """🔄 Rebote 15 min: mercados que acaban de dar un salto grande (o se están estirando) de 7 a 11 a.m."""
    filas = []
    if VENC_REB not in EX_MIN:
        return filas
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    for m in activos:
        if not puedo(m):
            continue
        try:
            e = estado_rebote(velas(MERCADOS[m]), ahora)
            if e and e["tipo"] in ("senal", "cerca"):
                e["mercado"] = m
                e["vale"] = e["n"] >= 30 and e["lim"] is not None and e["lim"] > equilibrio
                filas.append(e)
        except Exception:
            continue
    filas.sort(key=lambda e: (e["tipo"] != "senal", -abs(e["mov"])))
    return filas


def texto_rebote(e, seg=None):
    """(cabecera, cuerpo, estadística) en palabras sencillas."""
    m = e["mercado"]
    subio = e["mov"] > 0
    flecha = _flecha(e["dir"])
    if e["tipo"] == "senal":
        cab = f"🔔 {m} · {flecha} 15 min AHORA"
        cuerpo = (f"En los últimos 15 min {'subió' if subio else 'bajó'} {abs(e['mov']):.1f} veces lo normal. "
                  f"Después de saltos así, a esta hora, el precio suele {'bajar' if subio else 'subir'} un poco. Vence en 15 min."
                  + (f" Vale hasta que cierre la próxima vela ({seg // 60}:{seg % 60:02d})." if seg is not None else ""))
    else:
        cab = f"⏳ {m} · se está estirando: posible {flecha} 15 min"
        cuerpo = (f"Ya {'subió' if subio else 'bajó'} {abs(e['mov']):.1f} veces lo normal en 15 min (la señal es a partir de 2). "
                  f"Si la próxima vela de 5 min cierra {'por encima' if subio else 'por debajo'} de <b>{fmt(e['disparo'], m)}</b>, "
                  f"entonces {flecha} 15 min.")
    if e["regreso_tipico"] is not None and e["regreso_tipico"] > 0:
        cuerpo += f" Regreso típico en estos 20 días: unos {fmt(e['regreso_tipico'], m)} en 15 min."
    est = (f"10 meses, 7 mercados: {PRUEBA_REB['prueba']:.0f}% en {PRUEBA_REB['n_prueba']:,} casos de prueba".replace(",", ".")
           + f" (necesitas {equilibrio:.0f}%) · 🧪 ventaja muy pequeña, en prueba en vivo")
    if e["n"]:
        est += f" · últimos 20 días: {e['acierto']:.0f}% en {e['n']}"
    return cab, cuerpo, est


@st.fragment(run_every="30s")
def rebote_panel():
    """🔄 Rebote 15 min: aviso cuando un mercado se estira y señal cuando el salto pasa de 2 veces lo normal."""
    if not mercado_abierto():
        return
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    seg = int((ahora.ceil("5min") - ahora).total_seconds())
    filas = calc_rebote()
    with st.expander("🔄 Rebote 15 min (7-11 a.m., en prueba)" + (f" · {len(filas)} para mirar" if filas else ""), expanded=bool(filas)):
        if VENC_REB not in EX_MIN:
            st.caption("Marcaste que Exnova no ofrece 15 min ahora (en Ajustes), así que no se muestra.")
            return
        if not en_ventana(ahora):
            st.caption("Solo funciona cuando Londres y Nueva York están abiertas a la vez: de 7 a 11 a.m. (hora de Bogotá), lunes a viernes.")
        elif not filas:
            st.caption("Ningún mercado ha dado un salto grande en los últimos 15 min. Se revisa solo cada 30 s.")
        for i, e in enumerate(filas[:7]):
            cab, cuerpo, est = texto_rebote(e, seg)
            clase = ("r-call" if e["dir"] == "CALL" else "r-put") + ("" if e["tipo"] == "senal" else " r-gris")
            c1, c2 = st.columns([5, 1])
            c1.markdown(f"<div class='radar {clase}'><div class='r-top'>{cab}</div><div>{cuerpo}</div>"
                        f"<div style='font-size:.88rem;margin-top:3px'>{est}</div></div>", unsafe_allow_html=True)
            if c2.button("Ver ▶", key=f"reb_{i}_{e['mercado']}", width='stretch'):
                st.session_state["ir_a"] = e["mercado"]
                st.rerun()
        st.caption("Por qué esta y no 'seguir la tendencia': en 10 meses de datos, seguir la tendencia a 15 min ganó 48% (pierde). "
                   "Ir en contra de un salto grande, de 7 a 11 a.m., ganó 54-55% en todos los mercados. Es muy poco: solo paga si "
                   "Exnova da 87% o más. Cada señal se anota sola en el registro.")


@st.fragment(run_every="30s")
def horarios_panel():
    """Próximas señales por horario, en orden. 'Ver' abre la explicación completa de esa señal."""
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    prox = [x for x in proximos(ahora, horas=96) if puedo(x["mercado"], x["min"])]
    st.markdown("#### 📅 Próximas señales")
    if not prox:
        st.caption("No hay señales en las próximas horas (fin de semana o nada disponible en tu Exnova).")
        return
    for i, x in enumerate(prox[:4]):
        merc = x["mercado"]
        e = x["entrada"].tz_convert(BOG)
        dia_txt = "" if e.date() == ahora.tz_convert(BOG).date() else DIAS[e.dayofweek] + " "
        f = int(x["falta"])
        if f <= 60:
            cuando = "🟢 <b>ENTRA AHORA</b>"
        elif f <= 6 * 3600:
            cuando = "⏳ entra en " + cuenta(x["entrada"])
        else:
            cuando = f"entra {dia_txt or 'hoy '}a las {h(e)}"
        clase = ("r-call" if x["dir"] == "CALL" else "r-put") + ("" if i == 0 or f <= 15 * 60 else " r-gris")
        c1, c2 = st.columns([5, 1], vertical_alignment="center")
        c1.markdown(f"<div class='radar {clase} urge-box'><div class='r-top'>{dia_txt}{h(e)} · {merc} · "
                    f"{_flecha(x['dir'])} {x['min']} min · {x['win']:.0f}%</div><div style='font-size:.9rem'>{cuando} · "
                    f"vence {h(x['vence'].tz_convert(BOG))}</div></div>", unsafe_allow_html=True)
        if c2.button("Ver ▶", key=f"hor_{i}_{merc}_{x['slot']}", width='stretch', help="Por qué esta señal, a esta hora"):
            st.session_state["detalle"] = (merc, x["slot"])
            st.switch_page(PAG_DET)
    c1, c2 = st.columns(2)
    c1.page_link(PAG_HOR, label="Todas las de hoy", icon="⏰")
    c2.page_link(PAG_CALC, label="Calculadora", icon="🧮")


def calc_ranking():
    """Todas las opciones (CALL/PUT, 5-60 min) por encima de 50% en los mercados abiertos."""
    cal = calendario()
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    filas = []
    for m in activos:
        if not puedo(m):
            continue
        inst = MERCADOS[m]
        try:
            m5 = velas(inst)
            if len(m5) < 300:
                continue
            ultima = str(m5.index[-1])
            ops = []
            for mm in [v for v in (5, 10, 15, 30, 60) if v in EX_MIN]:
                q = prob_cache(inst, ultima, mm)
                if not q or q["n"] == 0:
                    continue
                # 10 opciones por mercado y nos quedamos con la mejor: margen más estricto (z=2.6) para no premiar la suerte
                for d_, pct in (("CALL", q["sube"]), ("PUT", q["baja"])):
                    lo = wilson(pct / 100 * q["n"], q["n"], 2.6)[0]
                    ops.append({"dir": d_, "min": mm, "pct": pct, "peor": lo, "n": q["n"]})
            if not ops:
                continue
            noticia = bool(cal is not None and len(cal) and len(cal[
                cal.country.isin(MONEDAS[m]) & (cal.hora >= ahora - pd.Timedelta(minutes=15)) &
                (cal.hora <= ahora + pd.Timedelta(minutes=30))]))
            for o in ops:
                if o["pct"] > 50:
                    o["mercado"] = m
                    o["vale"] = o["peor"] > equilibrio
                    o["noticia"] = noticia
                    filas.append(o)
        except Exception:
            continue
    return filas


def calc_gigantes():
    """Velas de 5 min gigantes recién cerradas (para el rebote de 30 min)."""
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    # ⚡ rebote después de una vela gigante (10 meses, 7 mercados juntos: 56.6% a 30 min en 1.263 casos)
    gigantes = []
    if 30 not in EX_MIN:      # el rebote se mide a 30 min
        return gigantes
    for m in activos:
        if not puedo(m):
            continue
        try:
            m5 = velas(MERCADOS[m])
            if len(m5) < 30:
                continue
            o_, h_, l_, c_ = (m5[x].values for x in ("open", "high", "low", "close"))
            pc = np.r_[c_[0], c_[:-1]]
            tr = np.maximum(h_ - l_, np.maximum(abs(h_ - pc), abs(l_ - pc)))
            atr = tr[-15:-1].mean()
            cuerpo = c_[-1] - o_[-1]
            t_ult = m5.index[-1]
            fresca = (ahora - (t_ult + pd.Timedelta(minutes=5))).total_seconds() < 5 * 60
            t_ny = t_ult.tz_convert("America/New_York")
            de_noticia = (t_ny.hour * 100 + t_ny.minute) in (830, 1000, 1400)
            if fresca and 6 <= t_ult.hour < 20 and abs(cuerpo) > 2.5 * atr and not de_noticia:
                gigantes.append((m, cuerpo, abs(cuerpo) / atr, t_ult))
        except Exception:
            continue
    return gigantes


@st.fragment(run_every="60s")
def ranking():
    """Tabla: en cada mercado abierto, la opción con más % ahora (CALL/PUT, 5 a 60 min)."""
    if not mercado_abierto():
        return
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    filas = calc_ranking()
    gigantes = calc_gigantes()
    if gigantes:
        st.markdown("### ⚡ Vela gigante: posible rebote")
        for j, (m, cuerpo, veces, t_ult) in enumerate(gigantes):
            dirc = "PUT" if cuerpo > 0 else "CALL"
            flecha = "⬇️ PUT" if dirc == "PUT" else "⬆️ CALL"
            vence = t_ult + pd.Timedelta(minutes=35)
            c1, c2 = st.columns([5, 1])
            c1.markdown(f"<div class='radar {'r-put' if dirc == 'PUT' else 'r-call'}'><div class='r-top'>⚡ {m} · {flecha} 30 min</div>"
                        f"<div>La vela de 5 min de las {t_ult.tz_convert(BOG):%I:%M %p} {'subió' if cuerpo > 0 else 'bajó'} "
                        f"{veces:.1f} veces lo normal. Después de velas así el precio volvió hacia atrás en 30 min el "
                        f"<b>57%</b> de 1.263 casos (10 meses, 7 mercados; 58% sin contar velas de noticias). Vale hasta que cierre la próxima vela.</div>"
                        f"<div style='font-size:.88rem;margin-top:3px'>⚠️ Ventaja pequeña: con 85% de pago ganas ~5 de cada 100 "
                        f"apostados a la larga. Si hay noticia fuerte en curso, mejor no.</div></div>", unsafe_allow_html=True)
            if c2.button("Ver ▶", key=f"gig_{j}_{m}", width='stretch'):
                st.session_state["ir_a"] = m
                st.rerun()
    with st.expander("🏆 Dónde está el % más alto ahora (todos los mercados)"):
        if not filas:
            st.caption("Sin datos suficientes ahora.")
            return
        filas.sort(key=lambda x: (x["vale"] and not x["noticia"], x["pct"]), reverse=True)
        muestra = filas[:8]
        for i, o in enumerate(muestra):
            flecha = "⬆️ CALL" if o["dir"] == "CALL" else "⬇️ PUT"
            color = "#22c55e" if o["dir"] == "CALL" else "#ef4444"
            clase = ("r-call" if o["dir"] == "CALL" else "r-put") + ("" if o["vale"] and not o["noticia"] else " r-gris")
            if o["noticia"]:
                nota = "📰 noticia fuerte cerca: NO operar"
            elif o["vale"]:
                nota = f"✅ supera tu {equilibrio:.0f}% aun en el peor caso probable ({o['peor']:.0f}%)"
            else:
                nota = f"❌ no alcanza con seguridad tu {equilibrio:.0f}% (peor caso probable {o['peor']:.0f}%)"
            c1, c2 = st.columns([5, 1])
            fuego = " 🔥" if o["pct"] >= 60 else ""
            c1.markdown(f"<div class='radar {clase}'><div class='r-top'>{i + 1}. {o['mercado']} · {flecha} {o['min']} min · "
                        f"<span style='color:{color}'>{o['pct']:.0f}%{fuego}</span></div>"
                        f"<div style='font-size:.88rem'>{nota} · {o['n']} casos parecidos en 20 días</div></div>",
                        unsafe_allow_html=True)
            if c2.button("Ver ▶", key=f"rank_{i}_{o['mercado']}", width='stretch'):
                st.session_state["ir_a"] = o["mercado"]
                st.rerun()
        if len(filas) > len(muestra):
            with st.expander(f"Ver las otras {len(filas) - len(muestra)} opciones por encima de 50%"):
                st.dataframe(pd.DataFrame([{"Mercado": o["mercado"], "Opción": f"{o['dir']} {o['min']} min",
                                            "%": round(o["pct"]), "Peor caso probable": round(o["peor"]),
                                            "Casos": o["n"], "Vale": "✅" if o["vale"] else "❌"} for o in filas[len(muestra):]]),
                             hide_index=True, width='stretch')
        st.caption("🔥 = 60% o más en casos parecidos. ✅ solo si aun el peor caso probable supera tu equilibrio. "
                   "Todas las opciones (CALL o PUT, 5 a 60 min) por encima de 50% en momentos parecidos "
                   "de los últimos 20 días. Arriba van las que superan tu equilibrio. Cerca de 50% = lanzar una moneda. "
                   "Se actualiza cada minuto. Pulsa 'Ver' para abrir el gráfico de ese mercado.")


def grafico_senal(r, df_):
    if df_ is None:
        return
    v = df_[(df_.index >= r.vela - pd.Timedelta(minutes=90)) & (df_.index <= r.vence + pd.Timedelta(minutes=30))]
    X = v.index.tz_convert(BOG)
    fig = go.Figure(go.Candlestick(x=X, open=v.open, high=v.high, low=v.low, close=v.close,
                                   increasing_line_color="#22c55e", decreasing_line_color="#ef4444", name=r.mercado))
    gano = r.gano
    col = "34,197,94" if gano else ("239,68,68" if gano is not None and not (isinstance(gano, float) and np.isnan(gano)) else "250,204,21")
    fig.add_vrect(x0=r.entrada.tz_convert(BOG), x1=r.vence.tz_convert(BOG), fillcolor=f"rgba({col},.15)", line_width=0)
    fig.add_hline(y=r.precio_entrada, line=dict(color="#facc15", width=1, dash="dot"),
                  annotation_text=f"entrada {fmt(r.precio_entrada, r.mercado)}", annotation_position="left")
    texto = f"<b>{'⬆️' if r.dir == 'CALL' else '⬇️'} {r.dir} {r['min']} min · " + \
            ("✅ GANÓ" if gano is True else "❌ PERDIÓ" if gano is False else "⏳ en curso") + "</b>"
    fig.add_annotation(x=r.entrada.tz_convert(BOG), y=r.precio_entrada, text=texto, showarrow=True, arrowhead=2,
                       ax=0, ay=-50 if r.dir == "CALL" else 50, bgcolor=f"rgba({col},.9)", font=dict(color="#fff"))
    if pd.notna(r.precio_salida):
        fig.add_trace(go.Scatter(x=[r.vence.tz_convert(BOG)], y=[r.precio_salida], mode="markers+text",
                                 marker=dict(size=12, color=f"rgb({col})", symbol="diamond"),
                                 text=[f"cierre {fmt(r.precio_salida, r.mercado)}"], textposition="top center", name="vencimiento"))
    fig.update_layout(height=430, margin=dict(l=0, r=0, t=30, b=0), xaxis_rangeslider_visible=False, showlegend=False,
                      title=f"{r.mercado} · {r.patron} · {r.entrada.tz_convert(BOG):%a %d %I:%M %p}")
    fig.update_yaxes(side="right")
    st.plotly_chart(fig, width='stretch', config={"scrollZoom": True})
    st.caption("Franja = desde la entrada hasta el vencimiento. Línea punteada = precio de entrada. Rombo = precio al vencer.")


@st.cache_data(ttl=1800, show_spinner=False)
def historia_mes(inst):
    return velas_5m(inst, 32)


@st.cache_data(ttl=300, show_spinner=False)
def senales_cache(nombre, inst, marca):
    df = pd.concat([historia_mes(inst), reciente(inst)])
    df = df[~df.index.duplicated(keep="last")].sort_index()
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    df = df[df.index + pd.Timedelta(minutes=5) <= ahora]
    return senales_hist(df, nombre), df


@st.fragment
def historial_panel():
    st.subheader("📒 Historial de señales: ¿acertaron?")
    st.caption("Cada señal se recalcula con las velas reales: ✅ ganó, ❌ perdió (empate = pérdida), ⏳ aún no vence. "
               "Las reglas son fijas; no se cambian para que salgan bien. Lo de antes del 12 dic es 'histórico'; desde el 12 dic es 'en vivo'.")
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    marca = ahora.floor("5min").isoformat()
    todas, velas_m = [], {}
    with st.spinner("Revisando señales de los últimos 30 días..."):
        for nombre, inst in MERCADOS.items():
            try:
                s_, df_ = senales_cache(nombre, inst, marca)
                velas_m[nombre] = df_
                if len(s_):
                    todas.append(s_)
            except Exception:
                continue
    if not todas:
        st.info("Sin datos para revisar ahora.")
        return
    todo = pd.concat(todas, ignore_index=True)
    c1, c2 = st.columns([2, 3])
    por = c1.radio("Ver", ["Cada señal", "Por tipo"], horizontal=True, key="hist_por")
    incluye = c2.multiselect("Tipos de señal", ["⏰ Horarios", "⚡ Vela gigante", "🔄 Rebote 15m", "🎯 Piso/techo"],
                             default=["⏰ Horarios", "⚡ Vela gigante", "🔄 Rebote 15m"], key="hist_tipos")
    todo = todo[todo.grupo.isin(incluye)]
    if todo.empty:
        st.caption("Elige al menos un tipo de señal.")
        return
    m = marcador(todo, ahora, "patron" if por == "Cada señal" else "grupo")

    def color_pct(v):
        try:
            x = float(str(v).split("%")[0])
        except ValueError:
            return ""
        return "color:#22c55e;font-weight:600" if x >= 58 else ("color:#ef4444" if x < 50 else "")
    vis = m[["Patrón", "24 h", "7 días", "30 días"]]
    st.markdown("**¿Qué señales están funcionando?** (las de la app, ordenadas por los últimos 7 días; hora de entrada en Bogotá)")
    st.dataframe(vis.style.map(color_pct, subset=["24 h", "7 días", "30 días"]), hide_index=True, width='stretch')
    st.caption(f"Verde = 58% o más · rojo = menos de 50%. Tu equilibrio es {equilibrio:.1f}%. Con pocos casos (menos de 20) el % todavía salta mucho.")

    horas = st.select_slider("Últimas", options=[24, 48, 72, 168], value=48, format_func=lambda h: f"{h} h", key="hist_horas")
    lista = todo[(todo.vela >= ahora - pd.Timedelta(hours=horas))].sort_values("vela", ascending=False)
    if lista.empty:
        st.caption("No hubo señales de esos tipos en ese periodo.")
        return
    tabla = pd.DataFrame({
        "Hora": lista.entrada.dt.tz_convert(BOG).dt.strftime("%a %d %I:%M %p"),
        "Mercado": lista.mercado,
        "Señal": lista.patron,
        "Opción": lista.dir + " " + lista["min"].astype(str) + " min",
        "Entrada": [fmt(v, m_) for v, m_ in zip(lista.precio_entrada, lista.mercado)],
        "Salida": [fmt(v, m_) if pd.notna(v) else "—" for v, m_ in zip(lista.precio_salida, lista.mercado)],
        "Resultado": ["⏳" if g is None or (isinstance(g, float) and np.isnan(g)) else ("✅" if g else "❌") for g in lista.gano],
    })
    hechas = lista[lista.gano.notna()]
    if len(hechas):
        st.markdown(f"**En estas {horas} h:** {int(hechas.gano.sum())} de {len(hechas)} acertaron "
                    f"(**{100 * hechas.gano.mean():.0f}%**). Toca una fila para ver su gráfico.")
    sel = st.dataframe(tabla, hide_index=True, width='stretch', on_select="rerun", selection_mode="single-row", key="hist_tabla")
    filas_sel = sel.selection.rows if sel and hasattr(sel, "selection") else []
    if not filas_sel:
        return
    r = lista.iloc[filas_sel[0]]
    grafico_senal(r, velas_m.get(r.mercado))



def _resultados_hoy(fecha):
    """Resultados reales (del historial) de los horarios de esa fecha: {(mercado, slot): fila}."""
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    marca = ahora.floor("5min").isoformat()
    res, velas_m = {}, {}
    for nombre, inst in MERCADOS.items():
        if not any(h[0] == nombre for h in HORARIOS):
            continue
        try:
            s_, df_ = senales_cache(nombre, inst, marca)
        except Exception:
            continue
        velas_m[nombre] = df_
        if len(s_) == 0:
            continue
        s_ = s_[s_.grupo == "⏰ Horarios"]
        for _, r in s_.iterrows():
            if r.vela.tz_convert(LONDRES).date() == fecha:
                res[(nombre, r.vela.tz_convert(LONDRES).strftime("%H:%M"))] = r
    return res, velas_m


def pagina_horarios():
    st.header("⏰ Horarios con ventaja")
    st.caption("Horas del día en que ese mercado fue casi siempre hacia el mismo lado durante 10 meses "
               "(feb–dic 2026). La hora es la de ENTRADA en Bogotá: entras al cierre de la vela de 5 minutos anterior.")
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    hoy = dia_habil(ahora)
    sig = dia_habil(ahora, siguiente=True) if hoy == ahora.tz_convert(LONDRES).date() else hoy
    opciones = {f"Hoy ({pd.Timestamp(hoy):%a %d %b})": hoy} if hoy == ahora.tz_convert(LONDRES).date() else {}
    opciones[f"Próximo día ({pd.Timestamp(sig):%a %d %b})"] = sig
    eleg = st.radio("Día", list(opciones), horizontal=True, key="hor_dia")
    fecha = opciones[eleg]
    lista = del_dia(fecha)
    res, _ = _resultados_hoy(fecha) if fecha <= ahora.tz_convert(LONDRES).date() else ({}, {})
    hechas = [r for r in res.values() if r.gano is not None and not (isinstance(r.gano, float) and np.isnan(r.gano))]
    if hechas:
        g = sum(bool(r.gano) for r in hechas)
        st.markdown(f"**Hoy van {g} de {len(hechas)} acertadas ({100 * g / len(hechas):.0f}%).**")
    proxima = next((h for h in lista if (h["entrada"] - ahora).total_seconds() > -60), None)
    for i, h in enumerate(lista):
        merc = h["mercado"]
        flecha = "⬆️ CALL" if h["dir"] == "CALL" else "⬇️ PUT"
        f = int((h["entrada"] - ahora).total_seconds())
        r = res.get((merc, h["slot"]))
        if r is not None and r.gano is not None and not (isinstance(r.gano, float) and np.isnan(r.gano)):
            estado = "✅ <b>GANÓ</b>" if r.gano else "❌ <b>PERDIÓ</b>"
            clase = "r-call" if r.gano else "r-put"
        elif -60 < f <= 60:
            estado, clase = "🟢 <b>ENTRA AHORA</b>", ("r-call" if h["dir"] == "CALL" else "r-put")
        elif f <= 0:
            estado, clase = "⏳ en curso", "r-gris"
        else:
            estado = f"⏳ entra en <b>{f // 3600} h {f % 3600 // 60:02d} min</b>" if f >= 3600 else f"⏳ entra en <b>{f // 60}:{f % 60:02d}</b>"
            clase = ("r-call" if h["dir"] == "CALL" else "r-put") + ("" if h is proxima else " r-gris")
        if not puedo(merc, h["min"]):
            estado += " · 🚫 no disponible en tu Exnova (Ajustes)"
            clase += " r-gris"
        borde = " style='outline:2px solid #facc15'" if h is proxima else ""
        c1, c2, c3 = st.columns([5, 1, 1])
        c1.markdown(f"<div class='radar {clase}'{borde}><div class='r-top'>{h['entrada'].tz_convert(BOG):%I:%M %p} · {merc} · "
                    f"{flecha} {h['min']} min</div><div>{estado} · vence {h['vence'].tz_convert(BOG):%I:%M %p}</div>"
                    f"<div style='font-size:.88rem;margin-top:3px'>ganó <b>{h['win']:.0f}%</b> de {h['n']} días en 10 meses · "
                    f"{h['meses']} meses buenos</div></div>", unsafe_allow_html=True)
        if c2.button("📺 Gráfico", key=f"hg_{i}", width='stretch'):
            st.session_state["ir_a"] = merc
            st.switch_page(PAG_VIVO)
        if c3.button("🔎 Detalles", key=f"hd_{i}", width='stretch'):
            st.session_state["detalle"] = (merc, h["slot"])
            st.switch_page(PAG_DET)
    st.caption("Si un horario baja de 54% en vivo después de 20 casos, se quita. Ojo con noticias fuertes a esa hora. "
               "Mira cómo le fue a cada uno en la pestaña 📒 Historial.")


def pagina_detalle():
    claves = [(m, s_) for m, s_, *_ in HORARIOS]
    nombres = {k: f"{m} · {d} {mi} min · vela de las {s_} (Londres)" for (m, s_, mi, d, *_), k in zip(HORARIOS, claves)}
    actual = st.session_state.get("detalle", claves[0])
    if actual not in claves:
        actual = claves[0]
    k = st.selectbox("Señal", claves, index=claves.index(actual), format_func=lambda x: nombres[x], key="det_sel")
    st.session_state["detalle"] = k
    m, slot, mins, dirc, n, win, meses = next(h for h in HORARIOS if (h[0], h[1]) == k)
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    h = next(x for x in del_dia(dia_habil(ahora)) if (x["mercado"], x["slot"]) == k)
    flecha = "⬆️ CALL" if dirc == "CALL" else "⬇️ PUT"
    st.header(f"🔎 {m} · {flecha} {mins} min")
    # la próxima vez que toca (hoy o el próximo día hábil)
    sig_h = next((x for x in proximos(ahora, horas=96) if (x["mercado"], x["slot"]) == k), None)
    if sig_h is not None:
        e_ = sig_h["entrada"].tz_convert(BOG)
        dia_ = "hoy" if e_.date() == ahora.tz_convert(BOG).date() else DIAS[e_.dayofweek]
        st.markdown(f"<div class='op-estado urge-box'>Próxima entrada: <b>{dia_} {e_:%I:%M %p}</b> (Bogotá)"
                    f"<div class='big'>{cuenta(sig_h['entrada'])}</div>al cierre de la vela de 5 min de las "
                    f"{sig_h['vela'].tz_convert(BOG):%I:%M %p} · vence {sig_h['vence'].tz_convert(BOG):%I:%M %p}</div>",
                    unsafe_allow_html=True)
        if st.button("🎯 Abrir en Operar: gráfico, punto de entrada y cuenta regresiva", type="primary", width="stretch"):
            abrir_oportunidad(op_horario(sig_h))
    else:
        st.markdown(f"**Entrada:** {h['entrada'].tz_convert(BOG):%I:%M %p} hora de Bogotá (al cierre de la vela de 5 min de las "
                    f"{h['vela'].tz_convert(BOG):%I:%M %p}) · **vence** {h['vence'].tz_convert(BOG):%I:%M %p}.")
    st.markdown("### 💡 Por qué esta señal")
    t1, t2, t3 = por_que_horario(m, slot, mins, dirc, n, win, meses)
    st.markdown(t1)
    st.markdown("**¿Por qué a esta hora?** " + t2)
    st.markdown(f"**Cómo se opera:** en Exnova elige {m}, vencimiento {mins} min, y toca "
                f"{'⬆️ CALL (sube)' if dirc == 'CALL' else '⬇️ PUT (baja)'} justo cuando cierre la vela de 5 min "
                f"(el reloj de Exnova marca :{(int(slot[3:]) + 5) % 60:02d}). Si llegas más de 1 minuto tarde, sáltala.")
    st.caption(t3)
    c1, c2, c3 = st.columns(3)
    c1.metric("Ganó en 10 meses", f"{win:.0f}%", f"{n} días")
    c2.metric("Meses por encima de 54%", meses)
    c3.metric("Tu equilibrio", f"{equilibrio:.1f}%")
    mens = MENSUAL.get(k, {})
    if mens:
        dfm = pd.DataFrame([{"Mes": mm, "Acierto": 100 * g / c, "Casos": c} for mm, (g, c) in mens.items()])
        fig = go.Figure(go.Bar(x=dfm.Mes, y=dfm.Acierto, text=[f"{a:.0f}%<br>({c})" for a, c in zip(dfm.Acierto, dfm.Casos)],
                               textposition="outside",
                               marker_color=["#22c55e" if a > equilibrio else "#ef4444" for a in dfm.Acierto]))
        fig.add_hline(y=equilibrio, line=dict(color="#facc15", dash="dot"), annotation_text=f"equilibrio {equilibrio:.0f}%")
        fig.update_layout(height=320, margin=dict(l=0, r=0, t=30, b=0), title="Acierto por mes (estudio de 10 meses)",
                          yaxis=dict(range=[0, 105]))
        st.plotly_chart(fig, width='stretch')
    # últimos 30 días reales
    marca = ahora.floor("5min").isoformat()
    try:
        s_, df_ = senales_cache(m, MERCADOS[m], marca)
    except Exception:
        s_, df_ = pd.DataFrame(), None
    if len(s_):
        s_ = s_[(s_.grupo == "⏰ Horarios") & (s_.vela.dt.tz_convert(LONDRES).dt.strftime("%H:%M") == slot)].sort_values("vela", ascending=False)
    if len(s_):
        hechas = s_[s_.gano.notna()]
        if len(hechas):
            vivo_ = hechas[hechas.en_vivo]
            txt = f"**Últimos 30 días:** {int(hechas.gano.sum())} de {len(hechas)} ({100 * hechas.gano.mean():.0f}%)."
            txt += (f" **En vivo (desde 12 dic):** {int(vivo_.gano.sum())} de {len(vivo_)}." if len(vivo_)
                    else " En vivo (desde 12 dic): aún sin casos.")
            st.markdown(txt)
        tabla = pd.DataFrame({
            "Día": s_.entrada.dt.tz_convert(BOG).dt.strftime("%a %d %b %I:%M %p"),
            "Entrada": [fmt(v, m) for v in s_.precio_entrada],
            "Salida": [fmt(v, m) if pd.notna(v) else "—" for v in s_.precio_salida],
            "Resultado": ["⏳" if g is None or (isinstance(g, float) and np.isnan(g)) else ("✅" if g else "❌") for g in s_.gano],
        })
        st.caption("Toca un día para ver su gráfico.")
        sel = st.dataframe(tabla, hide_index=True, width='stretch', on_select="rerun", selection_mode="single-row", key="det_tabla")
        filas = sel.selection.rows if sel and hasattr(sel, "selection") else []
        r = s_.iloc[filas[0]] if filas else s_.iloc[0]
        grafico_senal(r, df_)
    if st.button(f"📺 Ver {m} en vivo", type="primary", width='stretch'):
        st.session_state["ir_a"] = m
        st.switch_page(PAG_VIVO)


def _flecha(d):
    return "⬆️ CALL" if d == "CALL" else "⬇️ PUT"


def _ms(t):
    """Hora en milisegundos para las cuentas regresivas que corren en el navegador."""
    return int(pd.Timestamp(t).timestamp() * 1000)


def _mmss(seg):
    seg = max(0, int(seg))
    return f"{seg // 3600} h {seg % 3600 // 60:02d} min" if seg >= 3600 else f"{seg // 60}:{seg % 60:02d}"


def cuenta(t, nourge=False):
    """Cuenta regresiva que corre sola en el navegador (y parpadea en amarillo a 2 min o menos)."""
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    return f"<b class='cuenta cu-{_ms(t)}{' nourge' if nourge else ''}'>{_mmss((t - ahora).total_seconds())}</b>"


def por_que_horario(m, slot, mins, dirc, n, win, meses):
    """Por qué esta señal y por qué a esta hora, en palabras sencillas."""
    hh, mm = map(int, slot.split(":"))
    t = hh * 60 + mm
    va = "subió" if dirc == "CALL" else "bajó"
    txt = (f"Revisé {m} todos los días hábiles durante 10 meses (feb–dic 2026), siempre a esta misma hora. "
           f"En **{win:.0f}% de {n} días** el precio {va} en los {mins} minutos siguientes, y eso se mantuvo en {meses} meses. "
           "Con el pago normal de Exnova necesitas ~54%: por eso se marca como señal.")
    if t < 9 * 60:
        ctx = ("Es la primera hora de Londres: entra el volumen europeo y se reacomodan las posiciones que quedaron de la noche "
               "asiática. Los bancos hacen sus operaciones de rutina a horas fijas, y eso deja huella.")
    elif t < 12 * 60:
        ctx = "Es la mañana de Londres, la sesión con más volumen del día; muchos fondos ejecutan órdenes grandes a estas horas."
    elif t < 14 * 60:
        ctx = "Es la previa de Nueva York: abren los bancos americanos y se acercan los datos de EE. UU. (8:30 a.m. de Nueva York)."
    elif t < 17 * 60:
        ctx = ("Es el cruce Londres–Nueva York. A las 4 p.m. de Londres se fija el precio de referencia de las divisas "
               "(WM/Reuters) y del oro de la tarde, y muchos fondos ajustan posiciones justo antes o después.")
    else:
        ctx = "Es la tarde de Nueva York, ya cerró Londres: el mercado se calma y a veces corrige parte del movimiento del día."
    nota = NOTAS.get(m, "")
    honesto = ("Ojo: esto viene de los datos, no de una regla segura. Nadie sabe con certeza por qué se repite; por eso se "
               "vigila en vivo y se quita si baja de 54% después de 20 casos. Evítala si hay noticia fuerte a esa hora.")
    return txt, ctx + (" " + nota if nota else ""), honesto


def op_horario(h_):
    """Oportunidad (para el aviso y la pantalla Operar) a partir de un horario."""
    f = int((h_["entrada"] - pd.Timestamp(datetime.now(timezone.utc))).total_seconds())
    cuando = "AHORA" if f <= 60 else f"a las {h(h_['entrada'].tz_convert(BOG))}"
    return {"prio": 0 if f <= 60 else 3, "tipo": "hor", "mercado": h_["mercado"], "dir": h_["dir"], "min": h_["min"],
            "entrada": h_["entrada"], "vence": h_["vence"], "slot": h_["slot"],
            "corto": f"⏰ {h_['mercado']} {_flecha(h_['dir'])} {h_['min']} min · {h_['win']:.0f}%",
            "largo": f"⏰ **Señal por horario: {h_['mercado']} {_flecha(h_['dir'])} {h_['min']} min.** Entrada {cuando} "
                     f"(al cierre de la vela de 5 min de las {h(h_['vela'].tz_convert(BOG))}), vence {h(h_['vence'].tz_convert(BOG))}. "
                     f"Ganó {h_['win']:.0f}% de {h_['n']} días en 10 meses.",
            "id": ("hor", h_["mercado"], h_["slot"], str(h_["entrada"].date())),
            "detalle": (h_["mercado"], h_["slot"])}


def oportunidades():
    """Todas las oportunidades del momento, la más fuerte primero (para el aviso de arriba)."""
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    prox5 = ahora.ceil("5min") if ahora != ahora.floor("5min") else ahora + pd.Timedelta(minutes=5)
    ops = []
    # ⏰ horarios: desde 15 min antes hasta 1 min después de la entrada
    for h_ in proximos(ahora, horas=1):
        if not puedo(h_["mercado"], h_["min"]):
            continue
        if int(h_["falta"]) > 15 * 60:
            continue
        ops.append(op_horario(h_))
    if mercado_abierto():
        try:
            for m, cuerpo, veces, t_ult in calc_gigantes():
                d = "PUT" if cuerpo > 0 else "CALL"
                ops.append({"prio": 1, "tipo": "gig", "mercado": m, "dir": d, "min": 30, "hasta": t_ult + pd.Timedelta(minutes=10),
                            "corto": f"⚡ {m} {_flecha(d)} 30 min · 57%",
                            "largo": f"⚡ **Vela gigante en {m}:** la vela de 5 min de las {h(t_ult.tz_convert(BOG))} "
                                     f"{'subió' if cuerpo > 0 else 'bajó'} {veces:.1f} veces lo normal. Posible rebote "
                                     f"**{_flecha(d)} 30 min**: después de velas así (sin noticia) el precio devolvió parte del "
                                     "salto en el 57% de 1.263 casos (10 meses, 7 mercados). Ventaja pequeña. "
                                     "Vale hasta que cierre la próxima vela de 5 min.",
                            "id": ("gig", m, str(t_ult))})
        except Exception:
            pass
        try:
            for a in calc_radar():
                mj = a["mejor"]
                if mj is None or not mj["ventaja"]:
                    continue
                if a["tipo"] == "senal":
                    ops.append({"prio": 2, "tipo": "rad", "mercado": a["mercado"], "dir": a["dir"], "min": mj["min"],
                                "hasta": a["vela"] + pd.Timedelta(minutes=10), "clave": a["clave"],
                                "corto": f"🔔 {a['mercado']} {_flecha(a['dir'])} {mj['min']} min · {mj['acierto']:.0f}%",
                                "largo": f"🔔 **{a['mercado']}: {a['titulo']}** en la vela de 5 min que acaba de cerrar "
                                         f"({a['regla']}). Mejor vencimiento {mj['min']} min: acertó {mj['acierto']:.0f}% en "
                                         f"{mj['n']} casos (últimos 20 días). Vale hasta que cierre la próxima vela de 5 min.",
                                "id": ("rad", a["mercado"], a["clave"], str(a["vela"]))})
                else:   # ⏳ se está acercando al piso o techo
                    ops.append({"prio": 5, "tipo": "cerca", "mercado": a["mercado"], "dir": a["dir"], "min": mj["min"],
                                "hasta": prox5, "nivel": a["nivel"], "cond": a["regla"], "clave": a["clave"],
                                "corto": f"⏳ {a['mercado']} cerca · posible {_flecha(a['dir'])} {mj['min']} min · {mj['acierto']:.0f}%",
                                "largo": f"⏳ **{a['mercado']} se acerca a {fmt(a['nivel'], a['mercado'])}** ({a['titulo']}). "
                                         f"Todavía NO es entrada: solo cuando {a['regla']}. Si pasa, {_flecha(a['dir'])} "
                                         f"{mj['min']} min acertó {mj['acierto']:.0f}% en {mj['n']} casos (últimos 20 días).",
                                "id": ("radc", a["mercado"], a["clave"], str(a["vela"]))})
        except Exception:
            pass
        try:
            for e in calc_rebote():
                cab, cuerpo, est = texto_rebote(e)
                ya = e["tipo"] == "senal"
                if not ya and abs(e["mov"]) < 1.7:
                    continue
                o = {"prio": 2 if ya else 5, "tipo": "reb" if ya else "cerca", "mercado": e["mercado"], "dir": e["dir"], "min": 15,
                     "hasta": prox5 if not ya else e["vela"] + pd.Timedelta(minutes=10),
                     "corto": (f"🔄 {e['mercado']} {_flecha(e['dir'])} 15 min · {PRUEBA_REB['prueba']:.0f}% 🧪" if ya else
                               f"⏳ {e['mercado']} se estira · posible {_flecha(e['dir'])} 15 min 🧪"),
                     "largo": f"🔄 **{cab.split(' ', 1)[1]}.** " + cuerpo.replace("<b>", "**").replace("</b>", "**") + " " + est + ".",
                     "id": ("reb", e["mercado"], e["tipo"], str(e["vela"]))}
                if not ya:
                    o["nivel"] = e["disparo"]
                    o["cond"] = f"la vela de 5 min cierre {'por encima' if e['mov'] > 0 else 'por debajo'} de {fmt(e['disparo'], e['mercado'])}"
                ops.append(o)
        except Exception:
            pass
        try:
            filas = sorted(calc_ranking(), key=lambda o: (o["vale"], o["pct"]), reverse=True)
        except Exception:
            filas = []
        usados = set()
        for o in filas:
            if o["pct"] < 60 or o["noticia"] or o["mercado"] in usados:
                continue
            usados.add(o["mercado"])
            nota = (f"✅ Aun el peor caso probable ({o['peor']:.0f}%) supera tu equilibrio de {equilibrio:.0f}%." if o["vale"] else
                    f"⚠️ Sin confirmar: el peor caso probable ({o['peor']:.0f}%) no alcanza tu {equilibrio:.0f}%. Solo para demo.")
            ops.append({"prio": 2 if o["vale"] else 4, "tipo": "rank", "mercado": o["mercado"], "dir": o["dir"], "min": o["min"],
                        "hasta": prox5,
                        "corto": f"🔥 {o['mercado']} {_flecha(o['dir'])} {o['min']} min · {o['pct']:.0f}%" + (" ✅" if o["vale"] else ""),
                        "largo": f"🔥 **{o['mercado']} {_flecha(o['dir'])} {o['min']} min:** en {o['n']} momentos parecidos de los "
                                 f"últimos 20 días acertó {o['pct']:.0f}%. {nota}",
                        "id": ("rank", o["mercado"], o["dir"], o["min"], str(ahora.floor("5min")))})
            if len(usados) >= 3:
                break
    ops.sort(key=lambda o: o["prio"])
    return ops


def abrir_oportunidad(o):
    st.session_state["operar"] = o
    st.switch_page(PAG_OP)


def _linea_cuenta(o):
    """'entra en 3:12' o 'válida por 2:40', según la oportunidad."""
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    if o.get("entrada") is not None and o["entrada"] > ahora:
        return "entra en " + cuenta(o["entrada"]), True
    if o.get("entrada") is not None and o.get("vence") is not None and o["vence"] > ahora:
        return "vence en " + cuenta(o["vence"], nourge=True), False
    if o.get("tipo") == "cerca" and o.get("hasta") is not None:
        return "vela de 5 min cierra en " + cuenta(o["hasta"]), True
    if o.get("hasta") is not None and o["hasta"] > ahora:
        return "válida por " + cuenta(o["hasta"], nourge=True), False
    return "", False


@st.fragment(run_every="20s")
def barra_avisos():
    """Un aviso a la vez arriba: tocar = abrir el gráfico; deslizar (o ✕) = quitarlo y ver el siguiente."""
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    try:
        ops = oportunidades()
    except Exception:
        ops = []
    quitadas = st.session_state.setdefault("descartadas", set())
    vistos = st.session_state.setdefault("avisos_vistos", set())
    vis = [o for o in ops if o["id"] not in quitadas]
    if not vis:
        prox = next((x for x in proximos(ahora, horas=96) if x["falta"] > 0 and puedo(x["mercado"], x["min"])), None)
        sig = ""
        if prox:
            e = prox["entrada"].tz_convert(BOG)
            dia = "" if e.date() == ahora.tz_convert(BOG).date() else DIAS[e.dayofweek] + " "
            sig = f" · próxima ⏰ {dia}{h(e)}: {prox['mercado']} {_flecha(prox['dir'])} {prox['min']} min"
        ocultas = len(ops)
        c1, c2 = st.columns([6, 1], vertical_alignment="center")
        c1.markdown(f"<div class='aviso-vacio'>🔔 {'Nada nuevo' if ocultas else 'Sin oportunidades ahora'}{sig} · "
                    f"<span>revisado {h(ahora.tz_convert(BOG))}</span></div>", unsafe_allow_html=True)
        if ocultas and c2.button("↺", key="av_volver", help=f"Volver a mostrar las {ocultas} que quitaste"):
            quitadas.difference_update(o["id"] for o in ops)
            st.rerun(scope="fragment")
        return
    o = vis[0]
    nuevo = o["id"] not in vistos
    vistos.add(o["id"])
    txt_cuenta, urge = _linea_cuenta(o)
    clase = ("av-c" if o["dir"] == "CALL" else "av-p") + (" urge-box" if urge else "") + (" av-nuevo" if nuevo else "")
    st.markdown(f"<div class='av-card {clase}'><span class='av-cerrar' title='Quitar'>✕</span>"
                f"<div class='av-top'><span>🔔 {1} de {len(vis)}{' · 🆕' if nuevo else ''}</span><span>{txt_cuenta}</span></div>"
                f"<div class='av-main'>{o['corto']}</div>"
                f"<div class='av-sub'>Toca para ver el gráfico y dónde entrar · desliza ↔ para ver la siguiente</div></div>",
                unsafe_allow_html=True)
    with st.container(key="av_btns"):
        c1, c2 = st.columns([4, 1])
        if c1.button("🎯 Ver gráfico y entrada", key="av_abrir", width="stretch"):
            abrir_oportunidad(o)
        if c2.button("✕ Siguiente", key="av_x", width="stretch"):
            quitadas.add(o["id"])
            st.rerun(scope="fragment")


def _niveles_op(m1, m5, inst, mins):
    """Piso/techo de 5 h, soportes y resistencias para el gráfico de Operar."""
    try:
        zs = zonas_cache(inst, str(m5.index[-1]), round(equilibrio, 1))
        nv = zs["_niveles"]
    except Exception:
        nv = None
    try:
        df5 = prob_cache(inst, str(m1.index[-1]), mins if mins in (5, 10, 15, 30, 60) else 15).get("df5")
        debajo, encima = niveles_5m(df5) if df5 is not None else ([], [])
    except Exception:
        debajo, encima = [], []
    return nv, debajo, encima


@st.fragment(run_every="15s")
def operar_vivo(o):
    m = o["mercado"]
    inst = MERCADOS[m]
    call = o["dir"] == "CALL"
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    p = lambda v: fmt(v, m)
    # ---------- estado y cuenta regresiva ----------
    if o.get("entrada") is not None:
        f = (o["entrada"] - ahora).total_seconds()
        hora_e = h(o["entrada"].tz_convert(BOG))
        if f > 60:
            estado = (f"⏳ ENTRA EN<div class='big'>{cuenta(o['entrada'])}</div>a las <b>{hora_e}</b> (hora de Bogotá), justo al cierre "
                      f"de la vela de 5 min · vence {h(o['vence'].tz_convert(BOG))}")
        elif f > -60:
            estado = f"🟢 <b>ENTRA AHORA</b><div class='big'>{_flecha(o['dir'])} {o['min']} min</div>vence {h(o['vence'].tz_convert(BOG))}"
        elif o["vence"] > ahora:
            estado = f"⏱ En curso: entró a las {hora_e}<div class='big'>{cuenta(o['vence'], True)}</div>para que venza"
        else:
            estado = "⌛ Esta señal ya terminó. Mira el aviso de arriba para la siguiente, o el resultado en 📒 Historial."
    elif o.get("tipo") == "cerca":
        estado = (f"⏳ TODAVÍA NO: espera a que {o.get('cond', 'se confirme')}.<div class='big'>{cuenta(o['hasta'])}</div>"
                  "para que cierre la vela de 5 min")
    elif o.get("hasta") is not None and o["hasta"] > ahora:
        estado = (f"🟢 <b>SE PUEDE ENTRAR AHORA</b> · {_flecha(o['dir'])} {o['min']} min<div class='big'>{cuenta(o['hasta'], True)}</div>"
                  "válida hasta que cierre la próxima vela de 5 min")
    else:
        estado = "⌛ Esta oportunidad ya pasó. Mira el aviso de arriba para la siguiente."
    urge = o.get("entrada") is not None or o.get("tipo") == "cerca"
    st.markdown(f"<div class='op-estado{' urge-box' if urge else ''}'>{estado}</div>", unsafe_allow_html=True)
    if not mercado_abierto():
        st.warning("Mercado real cerrado: no hay velas en vivo (Exnova solo ofrece OTC ahora).")
        return
    try:
        m1 = velas1(inst)
        m5 = velas(inst)
    except Exception as ex:
        st.warning(f"No llegaron precios en vivo: {ex}")
        return
    if m1.empty or len(m5) < 300:
        st.warning("Sin velas recientes.")
        return
    nv, debajo, encima = _niveles_op(m1, m5, inst, o["min"])
    p0 = float(m1.close.iloc[-1])
    atr = float(nv["atr"]) if nv else float((m5.high - m5.low).iloc[-14:].mean())
    nivel = o.get("nivel")
    # ---------- qué tan cerca está ----------
    if nivel is not None:
        dist = nivel - p0
        veces = abs(dist) / atr if atr else 0
        cerca = max(0.0, min(1.0, 1 - veces / 2))
        st.progress(cerca, text=f"🎯 Punto de entrada {p(nivel)} · precio ahora {p(p0)} · faltan {p(abs(dist))} "
                                f"({'arriba' if dist > 0 else 'abajo'}), ≈ {veces:.1f} velas de 5 min normales")
    elif nv:
        dp, dt = (p0 - nv["piso"]) / atr, (nv["techo"] - p0) / atr
        st.caption(f"Precio ahora **{p(p0)}** · piso {p(nv['piso'])} ({dp:.1f} velas normales abajo) · "
                   f"techo {p(nv['techo'])} ({dt:.1f} arriba).")
    # ---------- gráfico ----------
    d = m1.iloc[-90:]
    X = lambda idx: [t.tz_convert(BOG) for t in idx]
    fig = go.Figure(go.Candlestick(x=X(d.index), open=d.open, high=d.high, low=d.low, close=d.close, name="Precio",
                                   increasing_line_color="#16a34a", decreasing_line_color="#dc2626"))
    fin = max(d.index[-1] + pd.Timedelta(minutes=o["min"] + 5),
              (o.get("vence") or ahora) + pd.Timedelta(minutes=3))
    fin = min(fin, d.index[-1] + pd.Timedelta(minutes=75))
    x0, x1 = X([d.index[0]])[0], fin.tz_convert(BOG)
    y_lo, y_hi = float(d.low.min()), float(d.high.max())
    alcance = 4 * atr
    def dentro(y):
        return abs(y - p0) <= alcance
    if nv:
        for y, nombre_, col, pos in ((nv["piso"], "PISO", "#16a34a", "bottom left"), (nv["techo"], "TECHO", "#dc2626", "top left")):
            if dentro(y):
                fig.add_hline(y=y, line=dict(color=col, dash="dash", width=3),
                              annotation_text=f"<b>{nombre_} {p(y)}</b>", annotation_position=pos,
                              annotation_font=dict(color=col, size=13))
                y_lo, y_hi = min(y_lo, y), max(y_hi, y)
    for nivel_s, toques in debajo:
        if dentro(nivel_s):
            fig.add_hline(y=nivel_s, line=dict(color="rgba(34,197,94,.6)", width=1),
                          annotation_text=f"soporte ({toques} toques)", annotation_position="bottom right",
                          annotation_font=dict(size=10, color="#22c55e"))
    for nivel_s, toques in encima:
        if dentro(nivel_s):
            fig.add_hline(y=nivel_s, line=dict(color="rgba(239,68,68,.6)", width=1),
                          annotation_text=f"resistencia ({toques} toques)", annotation_position="top right",
                          annotation_font=dict(size=10, color="#ef4444"))
    if nivel is not None:
        fig.add_hline(y=nivel, line=dict(color="#facc15", width=4, dash="dot"),
                      annotation_text=f"<b>🎯 ENTRADA si cierra {'arriba' if nivel > p0 else 'abajo'} de {p(nivel)}</b>",
                      annotation_position="top left" if nivel > p0 else "bottom left",
                      annotation_font=dict(color="#111", size=13), annotation_bgcolor="#facc15")
        y_lo, y_hi = min(y_lo, nivel), max(y_hi, nivel)
    colr = "22,163,74" if call else "220,38,38"
    if o.get("entrada") is not None:
        fig.add_vrect(x0=o["entrada"].tz_convert(BOG), x1=o["vence"].tz_convert(BOG), fillcolor=f"rgba({colr},.16)", line_width=0)
        fig.add_vline(x=o["entrada"].tz_convert(BOG), line=dict(color="#facc15", width=3))
        fig.add_annotation(x=o["entrada"].tz_convert(BOG), y=y_hi, yanchor="bottom", xanchor="left", showarrow=False,
                           text=f"<b>🎯 ENTRA {h(o['entrada'].tz_convert(BOG))}</b>", font=dict(color="#111", size=13),
                           bgcolor="#facc15", borderpad=3)
        x_flecha = o["entrada"].tz_convert(BOG)
    else:
        x_flecha = X([d.index[-1]])[0]
    fig.add_annotation(x=x_flecha, y=p0, ax=50, ay=-60 if call else 60, showarrow=True, arrowhead=3, arrowsize=1.6, arrowwidth=5,
                       arrowcolor=f"rgb({colr})", text=f"<b>{'⬆ CALL' if call else '⬇ PUT'} {o['min']} min</b>",
                       font=dict(color="#fff", size=15), bgcolor=f"rgb({colr})", borderpad=5)
    fig.add_hline(y=p0, line=dict(color="#facc15", width=1), annotation_text=f"<b>ahora {p(p0)}</b>",
                  annotation_position="right", annotation_font=dict(color="#facc15"))
    pad = (y_hi - y_lo) * 0.15 or atr
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=10, b=0), xaxis_rangeslider_visible=False, showlegend=False,
                      hovermode="x unified", dragmode="pan", uirevision=f"op-{m}-{o.get('id')}")
    fig.update_xaxes(range=[x0, x1], hoverformat="%I:%M %p", tickformat="%I:%M %p")
    fig.update_yaxes(range=[y_lo - pad, y_hi + pad], side="right", fixedrange=False)
    st.plotly_chart(fig, width="stretch", key="grafico_operar",
                    config={"scrollZoom": True, "displaylogo": False, "doubleClick": "reset",
                            "modeBarButtonsToRemove": ["lasso2d", "select2d"]})
    st.caption(f"Velas de 1 minuto · última {m1.index[-1].tz_convert(BOG):%I:%M %p} · precio {p(p0)}. "
               "Compáralo con Exnova: los precios gratis pueden ir 1–2 min atrasados. Si en Exnova ya pasó el punto, no persigas.")


def pagina_operar():
    o = st.session_state.get("operar")
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    if not o:
        st.header("🎯 Operar")
        st.info("Aquí se abre la oportunidad que toques en el aviso de arriba: el gráfico de ese mercado, dónde entrar, "
                "cuánto falta y por qué.")
        try:
            ops = oportunidades()
        except Exception:
            ops = []
        lista = ops[:5] + [op_horario(x) for x in proximos(ahora, horas=24)[:3] if puedo(x["mercado"], x["min"])]
        for i, x in enumerate(lista):
            if st.button(x["corto"] + ("" if x.get("tipo") != "hor" else f" · {h(x['entrada'].tz_convert(BOG))}"),
                         key=f"opsel_{i}", width="stretch"):
                st.session_state["operar"] = x
                st.rerun()
        return
    m = o["mercado"]
    call = o["dir"] == "CALL"
    st.markdown(f"<div class='op-head {'op-c' if call else 'op-p'}'><div class='op-dir'>{'⬆️ CALL' if call else '⬇️ PUT'}</div>"
                f"<div><b style='font-size:1.25rem'>{m}</b><br>vencimiento <b>{o['min']} min</b> · {o['corto'].split(' · ')[-1]}</div></div>",
                unsafe_allow_html=True)
    operar_vivo(o)
    with st.expander("💡 Por qué esta señal y por qué ahora", expanded=True):
        st.markdown(o["largo"])
        if o.get("tipo") == "hor":
            hx = next((x for x in HORARIOS if (x[0], x[1]) == o["detalle"]), None)
            if hx:
                a_, b_, c_ = por_que_horario(*hx)
                st.markdown("**¿Por qué a esta hora?** " + b_)
                st.caption(c_)
        st.caption(f"Necesitas acertar más de {equilibrio:.1f}% (pago {pago}%) · monto sugerido {monto:.2f} USD (1% del saldo). "
                   "Es análisis, no consejo financiero.")
    c1, c2, c3 = st.columns(3)
    if c1.button("📺 Análisis completo", width="stretch"):
        st.session_state["ir_a"] = m
        st.switch_page(PAG_VIVO)
    if o.get("detalle") and c2.button("🔎 Historial de la señal", width="stretch"):
        st.session_state["detalle"] = o["detalle"]
        st.switch_page(PAG_DET)
    if c3.button("✕ Cerrar", width="stretch"):
        st.session_state.pop("operar", None)
        st.rerun()


with ZONA_AVISOS:
    barra_avisos()


if PAGINA == "Horarios de hoy":
    pagina_horarios()
    st.stop()
if PAGINA == "Historial":
    historial_panel()
    st.stop()
if PAGINA == "Detalle de señal":
    pagina_detalle()
    st.stop()
if PAGINA == "Operar":
    pagina_operar()
    st.stop()
if PAGINA == "Calculadora":
    pagina_calculadora()
    st.stop()


foco = False
if "ir_a" in st.session_state:
    destino = st.session_state.pop("ir_a")
    if destino not in activos and destino in MERCADOS:
        activos.append(destino)
    if destino in activos:
        st.session_state["vivo"] = destino
        foco = True
        st.success(f"📺 Mostrando **{destino}** en vivo." + ("" if destino not in inactivos else
                   " Ojo: está fuera de su sesión, se mueve poco."))
        op = st.session_state.pop("op_foco", None)
        if op and op.get("mercado") == destino:
            st.container(key="op_foco").info(op["largo"] + " Abajo: el gráfico en vivo y el **Si entro AHORA** de este mercado. "
                                             "Compara siempre con el precio de Exnova. Es análisis, no consejo financiero.")
            if op.get("detalle"):
                st.session_state["detalle"] = op["detalle"]
                st.page_link(PAG_DET, label="Ver detalles y resultados de este horario", icon="🔎")
if not foco:
    horarios_panel()
    ranking()
    rebote_panel()
    radar()

st.subheader("📺 En vivo (velas de 1 minuto)")
c4, c5 = st.columns([2, 1])
vivo = c4.selectbox("Mercado (solo los de las sesiones abiertas)", activos, key="vivo")
mins_proy = c5.selectbox("Mirar hacia adelante", [5, 10, 15, 30, 60], index=3, format_func=lambda m: f"próximos {m} min")
TF = {"1 min": 1, "5 min": 5, "10 min": 10, "15 min": 15, "30 min": 30, "1 hora": 60}
tf_txt = st.radio("Velas de", list(TF), index=0, horizontal=True, key="tf")
grande = False   # pantalla completa: botón ⛶ arriba a la derecha del gráfico
reloj()

VEREDICTO = {"alcista": ("v-alc", "🟢⬆️", "INCLINACIÓN AL ALZA"), "bajista": ("v-baj", "🔴⬇️", "INCLINACIÓN A LA BAJA"),
             "neutral": ("v-neu", "⚖️", "SIN INCLINACIÓN CONFIABLE")}


def caja_veredicto(pr, mins, eq):
    if pr["n"] == 0:
        return "<div class='veredicto v-neu'>Sin casos parecidos suficientes para medir.</div>"
    clase, icono, titulo = VEREDICTO[pr["veredicto"]]
    lo, hi = pr["ic"]
    sube, baja = pr["sube"], pr["baja"]
    if pr["veredicto"] == "alcista":
        detalle = f"En casos parecidos, el precio terminó <b>más arriba {sube:.0f}%</b> de las veces (margen {lo:.0f}–{hi:.0f}%)."
        pago = lo > eq
    elif pr["veredicto"] == "bajista":
        detalle = f"En casos parecidos, el precio terminó <b>más abajo {baja:.0f}%</b> de las veces (margen {100 - hi:.0f}–{100 - lo:.0f}%)."
        pago = (100 - hi) > eq
    else:
        detalle = (f"Subió {sube:.0f}% y bajó {baja:.0f}% de las veces: el margen de error ({lo:.0f}–{hi:.0f}%) incluye el 50%, "
                   "así que <b>es casi una moneda al aire</b>. Lo más sensato: esperar a que el precio llegue a un piso o techo.")
        pago = False
    nota_pago = ("<br>✅ Incluso en el peor caso del margen supera el <b>%.1f%%</b> que necesitas con el pago de Exnova." % eq if pago else
                 ("<br>⚠️ Pero no alcanza con seguridad el <b>%.1f%%</b> que necesitas para ganar con el pago de Exnova." % eq
                  if pr["veredicto"] != "neutral" else ""))
    return (f"<div class='veredicto {clase}'><div style='font-size:1.25rem;font-weight:800'>{icono} {titulo} · próximos {mins} min</div>"
            f"<div style='margin-top:4px'>{detalle}{nota_pago}</div>"
            f"<div class='barra'><div style='width:{sube:.0f}%;background:#16a34a'>⬆ {sube:.0f}%</div>"
            f"<div style='width:{max(0, 100 - sube - baja):.0f}%;background:#6b7280'></div>"
            f"<div style='width:{baja:.0f}%;background:#dc2626'>⬇ {baja:.0f}%</div></div>"
            f"<div style='font-size:.85rem;opacity:.8;margin-top:6px'>{pr['n']} casos de los últimos 20 días con: {pr['descripcion']}. "
            f"Para comparar: en cualquier momento de esos 20 días subió {pr['base_sube']:.0f}% de las veces.</div></div>")


def mejor_ex(z):
    """El mejor vencimiento de una entrada de piso/techo entre los que Exnova ofrece (o None)."""
    if not z:
        return None
    val = [f for f in z.get("filas", []) if f["n"] >= 25 and f["min"] in EX_MIN and f["acierto"] is not None]
    return max(val, key=lambda f: f["lim"]) if val else None


def proxima_entrada(inst, nombre, m1, eq, zs):
    """Temporizador: qué hacer cuando cierre la próxima vela de 5 min, y cuenta atrás de la señal ya dada hasta su vencimiento."""
    if zs is None:
        return
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    cierre = ahora.ceil("5min")
    if cierre == ahora:
        cierre += pd.Timedelta(minutes=5)
    f_ = lambda v: fmt(v, nombre)
    nv = zs["_niveles"]
    piso, techo, mg = nv["piso"], nv["techo"], nv["margen"]
    precio = float(m1.close.iloc[-1])
    ms = lambda t: int(t.timestamp() * 1000)
    hb = lambda t: t.tz_convert(BOG).strftime("%I:%M:%S %p").lstrip("0").lower()
    filas_html = []
    # 1) señal que ya se dio al cierre de la última vela de 5 min: cuenta atrás hasta el vencimiento
    try:
        m5 = velas(inst)
        for a in radar_mercado(m5, zs, precio):
            mj = mejor_ex(zs.get(a.get("clave")))
            if a["tipo"] != "senal" or mj is None:
                continue
            entrada = a["vela"] + pd.Timedelta(minutes=5)
            vence = entrada + pd.Timedelta(minutes=mj["min"])
            if vence <= ahora:
                continue
            vale = "✅ con ventaja" if mj["ventaja"] else "❌ sin ventaja comprobada: solo demo"
            tarde = (ahora - entrada).total_seconds() > 60
            filas_html.append(
                f"<div class='pe {'pe-c' if a['dir'] == 'CALL' else 'pe-p'}'><b>{'🟢 ENTRÓ' if not tarde else '⏳ En curso'}: "
                f"{'⬆️' if a['dir'] == 'CALL' else '⬇️'} {a['dir']} {mj['min']} min</b> · {a['titulo']} al cierre de las {hb(entrada)}"
                f"<br>Vence a las <b>{hb(vence)}</b> · faltan <b class='cd' data-t='{ms(vence)}'>--:--</b> · acertó {mj['acierto']:.0f}% "
                f"en {mj['n']} casos · {vale}"
                + ("<br><small>Si no entraste en el primer minuto, ya no es la misma señal: no la persigas.</small>" if tarde else "")
                + "</div>")
    except Exception:
        pass
    # 2) qué esperar en el próximo cierre: las 4 condiciones, la más cercana al precio primero
    cond = [
        ("toque_techo", "PUT", f"sube a {f_(techo - mg)} o más y la vela <b>cierra debajo de {f_(techo)}</b> (rechazo en el techo)", abs(techo - precio)),
        ("rompe_techo", "CALL", f"la vela <b>cierra encima de {f_(techo + mg)}</b> (rompe el techo)", abs(techo - precio)),
        ("toque_piso", "CALL", f"baja a {f_(piso + mg)} o menos y la vela <b>cierra encima de {f_(piso)}</b> (rebote en el piso)", abs(precio - piso)),
        ("rompe_piso", "PUT", f"la vela <b>cierra debajo de {f_(piso - mg)}</b> (rompe el piso)", abs(precio - piso)),
    ]
    cond.sort(key=lambda c: c[3])
    lineas = []
    for clave_z, d, texto, _ in cond:
        mj = mejor_ex(zs.get(clave_z))
        if mj is None:
            continue
        vence = cierre + pd.Timedelta(minutes=mj["min"])
        marca = ("✅" if mj["ventaja"] else "⚠️ sin confirmar" if mj["acierto"] > eq else "❌ no alcanza tu " + format(eq, ".0f") + "%")
        lineas.append(f"<div class='pe-l'>{'⬆️' if d == 'CALL' else '⬇️'} Si {texto} → <b>{d} {mj['min']} min</b> "
                      f"(vence {hb(vence)}) · acertó <b>{mj['acierto']:.0f}%</b> de {mj['n']} · {marca}</div>")
    if lineas:
        filas_html.append(f"<div class='pe pe-n'><b>⏱ Próxima vela de 5 min cierra a las {hb(cierre)}</b> · faltan "
                          f"<b class='cd' data-t='{ms(cierre)}'>--:--</b> · precio ahora {f_(precio)}"
                          + "".join(lineas) + "</div>")
    if not filas_html:
        return
    alto = 70 + 95 * (len(filas_html) - 1) + 30 * len(lineas)
    components.html("""<style>body{margin:0;font-family:'Source Sans Pro',sans-serif;color:#e5e7eb;font-size:14px}
.pe{border-radius:12px;padding:9px 12px;margin:0 0 8px;line-height:1.45}.pe-c{background:rgba(22,163,74,.22);border-left:7px solid #16a34a}
.pe-p{background:rgba(220,38,38,.22);border-left:7px solid #dc2626}.pe-n{background:rgba(96,165,250,.12);border-left:7px solid #60a5fa}
.pe-l{margin-top:4px;font-size:13px}.cd{font-size:16px;color:#facc15}</style>""" + "".join(filas_html) + """
<script>function t(){document.querySelectorAll('.cd').forEach(e=>{let s=Math.round((+e.dataset.t-Date.now())/1000);
if(s<=0){e.textContent='¡ya!';return}e.textContent=Math.floor(s/60)+':'+String(s%60).padStart(2,'0')})}t();setInterval(t,250);</script>""",
                    height=alto)
    st.caption("El momento exacto del techo o del piso no se puede saber antes: por eso la app espera a que la vela cierre y "
               "te dice qué hacer en cada caso. Los precios gratis llegan 1–2 min tarde: confirma el cierre en Exnova.")


def panel_ya(inst, nombre, probs, m1, eq, zs=None):
    """¿Si entro AHORA, qué ha funcionado mejor: CALL o PUT, a 5 o 10 minutos?"""
    # noticias fuertes cerca: manda sobre todo lo demás
    cal = calendario()
    ahora = pd.Timestamp(datetime.now(timezone.utc))
    if cal is not None and len(cal):
        cerca = cal[cal.country.isin(MONEDAS[nombre]) & (cal.hora >= ahora - pd.Timedelta(minutes=15)) &
                    (cal.hora <= ahora + pd.Timedelta(minutes=30))]
        if len(cerca):
            n0 = cerca.iloc[0]
            st.error(f"📰 **NO OPERAR {nombre} ahora:** noticia fuerte {n0.country} «{n0.title}» a las "
                     f"{n0.hora.tz_convert(BOG):%I:%M %p}. Alrededor de las noticias el precio salta sin aviso.")
    opciones = []
    for mm in (5, 10):
        q = probs.get(mm)
        if not q or q["n"] == 0:
            continue
        lo, hi = q["ic"]
        opciones.append({"dir": "CALL", "min": mm, "pct": q["sube"], "peor": lo, "n": q["n"]})
        opciones.append({"dir": "PUT", "min": mm, "pct": q["baja"], "peor": 100 - hi, "n": q["n"]})
    st.markdown("### ⚡ Si entro AHORA")
    ult = m1.index[-1] + pd.Timedelta(minutes=1)
    atraso = int((ahora - ult).total_seconds() // 60)
    cA, cB = st.columns([3, 1])
    cA.caption(f"Revisado {ahora.tz_convert(BOG):%I:%M:%S %p} · último precio: vela de las {m1.index[-1].tz_convert(BOG):%I:%M %p}"
               + (f" (**{atraso} min de retraso** del precio gratis)" if atraso >= 3 else "")
               + ". Los % cambian despacio: salen de cientos de casos parecidos. Destellan cuando llega precio nuevo.")
    cB.button("🔄 Actualizar", key="ya_refrescar", on_click=_refrescar, width='stretch')
    if not opciones:
        st.caption("Sin casos parecidos suficientes para medir ahora.")
        return
    mejor = max(opciones, key=lambda o: o["peor"])
    cols = st.columns(len(opciones))
    for col, o in zip(cols, opciones):
        vale = o["peor"] > eq
        clase = ("ya-c" if o["dir"] == "CALL" else "ya-p") + (" ya-best" if o is mejor else "")
        flecha = "⬆️" if o["dir"] == "CALL" else "⬇️"
        col.markdown(f"<div class='ya {clase}' data-v='{st.session_state.get('ya_nonce', '')}'><div><b>{flecha} {o['dir']} {o['min']} min</b></div>"
                     f"<div class='ya-num' style='color:{'#22c55e' if o['dir'] == 'CALL' else '#ef4444'}'>{o['pct']:.0f}%</div>"
                     f"<div style='font-size:.8rem'>{'✅ supera tu ' + format(eq, '.0f') + '%' if vale else '❌ no alcanza tu ' + format(eq, '.0f') + '%'}"
                     f"</div><div style='font-size:.75rem;opacity:.75'>{o['n']} casos parecidos</div></div>",
                     unsafe_allow_html=True)
    if mejor["peor"] > eq:
        st.success(f"Lo que mejor funcionó en momentos como este: **{mejor['dir']} {mejor['min']} min** "
                   f"({mejor['pct']:.0f}%, y aun en el peor caso probable {mejor['peor']:.0f}%).")
    else:
        st.info(f"El más alto es **{mejor['dir']} {mejor['min']} min con {mejor['pct']:.0f}%**, pero ninguno supera con "
                f"seguridad el {eq:.1f}% que necesitas: entrar ahora es casi lanzar una moneda. Mejor esperar una zona del radar.")
    proxima_entrada(inst, nombre, m1, eq, zs)
    # precios gatillo: dónde esperar para entrar
    with st.expander("📍 Precios para esperar en Exnova (si llega a X → CALL/PUT)"):
        if zs is not None:
            nv = zs["_niveles"]
            f_ = lambda v: fmt(v, nombre)
            piso, techo, mg = nv["piso"], nv["techo"], nv["margen"]
            gat = [
                ("toque_piso", "⬆️ CALL", f"si el precio baja a **{f_(piso + mg)} o menos** y la vela de 5 min **cierra encima de {f_(piso)}**"),
                ("rompe_piso", "⬇️ PUT", f"si una vela de 5 min **cierra debajo de {f_(piso - mg)}**"),
                ("toque_techo", "⬇️ PUT", f"si el precio sube a **{f_(techo - mg)} o más** y la vela de 5 min **cierra debajo de {f_(techo)}**"),
                ("rompe_techo", "⬆️ CALL", f"si una vela de 5 min **cierra encima de {f_(techo + mg)}**"),
            ]
            lineas = []
            for clave_z, flecha, cuando in gat:
                mz = zs.get(clave_z, {}).get("mejor")
                if mz:
                    marca = ("✅ **vale la pena**" if mz["ventaja"] else
                             "⚠️ prometedor, pero aún pocos casos para estar seguros" if mz["acierto"] > eq else
                             "❌ no alcanza tu equilibrio")
                    lineas.append((mz["acierto"], f"- {flecha} {cuando} → mejor a **{mz['min']} min**: acertó "
                                                  f"**{mz['acierto']:.0f}%** en {mz['n']} casos · {marca}"))
                else:
                    lineas.append((0, f"- {flecha} {cuando} → pocos casos para medir"))
            lineas.sort(key=lambda x: -x[0])
            st.markdown(f"Precio ahora {f_(float(m1.close.iloc[-1]))} · "
                        f"piso {f_(piso)} · techo {f_(techo)})\n\n" + "\n".join(t for _, t in lineas))
            st.caption("Así lo mides en Exnova: espera a que el precio llegue a ese número y a que la vela de 5 min cierre "
                       "como dice. El % es lo que pasó en los últimos 20 días en ese mismo caso; no es una garantía.")
    # patrones en las últimas velas de 1 min
    pat = marcar_patrones(m1).iloc[-3:]
    vistos = [(t, k) for t, k in pat.items() if k]
    if vistos:
        t, k = vistos[-1]
        nom, direc, que = NOMBRES[k]
        est5 = patrones_cache(inst, 5).get(k, {"n": 0})
        hace = int((ahora - (t + pd.Timedelta(minutes=1))).total_seconds() // 60)
        if est5.get("n", 0) >= 8:
            dato = f"En los últimos días, a 5 min fue {'hacia arriba' if direc > 0 else 'hacia abajo'} el **{est5['acierto']:.0f}%** de {est5['n']} veces."
            if est5["acierto"] < 45:
                dato += " ⚠️ **Funcionó al revés**: no le creas mucho."
            elif est5["ic"][0] > 50:
                dato += " 💪 Es un patrón **fuerte** en este par."
        else:
            dato = "Pocos casos recientes para saber si funciona en este par."
        texto = (f"{'🟢' if direc > 0 else '🔴'} **Patrón: {nom}** hace {max(hace, 0)} min ({que}). "
                 f"Normalmente sugiere que el precio **{'SUBA' if direc > 0 else 'BAJE'}**. {dato}")
        (st.success if direc > 0 else st.error)(texto)


@st.fragment(run_every="20s")
def panel_vivo():
    if not mercado_abierto():
        st.warning("Mercado real cerrado: no hay velas en vivo (Exnova solo ofrece OTC ahora).")
        return
    inst = MERCADOS[vivo]
    try:
        m1 = velas1(inst)
        m5 = velas(inst)
    except Exception as ex:
        st.warning(f"No llegaron precios en vivo: {ex}")
        return
    if m1.empty or len(m5) < 300:
        st.warning("Sin velas recientes.")
        return
    ultima5 = str(m5.index[-1])
    ultima1 = str(m1.index[-1])   # se recalcula con cada vela de 1 min nueva (no solo cada 5 min)
    st.session_state["ya_nonce"] = f"{ultima1}-{st.session_state.get('refrescos', 0)}"
    probs = {mm: prob_cache(inst, ultima1, mm) for mm in (5, 10, 15, 30, 60)}
    pr = probs[mins_proy]
    est_pat = patrones_cache(inst, mins_proy)
    a_favor, en_contra, dibujos, rsi1 = razones(m1, pr, est_pat, mins_proy)
    p = lambda v: fmt(v, vivo)

    zs = zonas_cache(inst, ultima5, round(equilibrio, 1))
    nv = zs["_niveles"]
    p0 = float(m1.close.iloc[-1])
    panel_ya(inst, vivo, probs, m1, equilibrio, zs)
    # ---------- plan de entrada ----------
    zona_grafico = st.container()
    with st.expander("🎯 Dónde entrar en piso y techo (tabla) y la inclinación de los próximos minutos"):
        st.markdown("**🎯 Dónde entrar** (medido en los últimos 20 días)")
        dist_p = (p0 - nv["piso"]) / nv["atr"]
        dist_t = (nv["techo"] - p0) / nv["atr"]
        donde = ("**debajo del piso**" if dist_p < 0 else "**encima del techo**" if dist_t < 0 else
                 f"a {dist_p:.1f} ATR del piso y {dist_t:.1f} ATR del techo")
        st.markdown(f"Precio ahora **{p(p0)}** ({donde}) · piso **{p(nv['piso'])}** · techo **{p(nv['techo'])}**. "
                    "(1 ATR = lo que se mueve normalmente una vela de 5 min.) Las franjas del gráfico marcan la zona; **brillante = funcionó**, gris = no funcionó.")
        filas_z = []
        for clave in ("toque_piso", "confirma_piso", "rompe_piso", "toque_techo", "confirma_techo", "rompe_techo"):
            z = zs[clave]
            m = z["mejor"]
            filas_z.append({"Entrada": f"{'⬆️' if z['dir'] == 'CALL' else '⬇️'} {z['dir']} · {z['titulo']}",
                            "Solo cuando": z["regla"],
                            "Mejor vencimiento": f"{m['min']} min" if m else "—",
                            "Acierto": f"{m['acierto']:.0f}% ({m['n']} casos)" if m else "pocos casos",
                            "Peor caso probable": f"{m['lim']:.0f}%" if m else "—",
                            "¿Vale la pena?": "✅ sí" if (m and m["ventaja"]) else "❌ no"})
        tz = pd.DataFrame(filas_z)

        def color_fila(fila):
            call = "CALL" in fila["Entrada"]
            fondo = "rgba(22,163,74,.28)" if call else "rgba(220,38,38,.28)"
            texto = "#4ade80" if call else "#f87171"
            return [f"background-color:{fondo};color:{texto};font-weight:700" if col == "Entrada" else
                    f"background-color:{fondo}" for col in fila.index]

        st.dataframe(tz.style.apply(color_fila, axis=1), hide_index=True, width='stretch')
        buenas = [zs[c] for c in ZONAS if zs[c]["mejor"] and zs[c]["mejor"]["ventaja"]]
        if buenas:
            st.success("Lo que mejor funcionó: " + " · ".join(f"**{z['dir']} {z['mejor']['min']} min** cuando {z['regla']}" for z in buenas) +
                       ". Espera a que pase exactamente eso; si no pasa, no entres.")
        else:
            st.info("**Ninguna entrada en piso o techo superó tu equilibrio en los últimos 20 días en este par.** "
                    "Lo más sensato hoy: practicar en demo o esperar. Tocar un piso no basta por sí solo.")
        with st.expander("Ver todos los vencimientos de cada entrada"):
            todo = []
            for clave in ZONAS:
                z = zs[clave]
                fila = {"Entrada": f"{z['dir']} · {z['titulo']}"}
                for f in z["filas"]:
                    fila[f"{f['min']} min"] = (f"{f['acierto']:.0f}% ({f['n']})" + (" ✅" if f["ventaja"] else "")) if f["n"] else "—"
                todo.append(fila)
            st.dataframe(pd.DataFrame(todo), hide_index=True, width='stretch')
            st.caption("Entrada al cierre de la vela de 5 min que da la señal; empate = pérdida; casos sin solaparse. "
                       "'Peor caso probable' exige mucho porque se comparan 30 combinaciones: así un % alto por suerte no se marca como bueno.")

        st.markdown(caja_veredicto(pr, mins_proy, equilibrio), unsafe_allow_html=True)

    # ---------- gráfico ----------
    tf = TF[tf_txt]
    if tf == 1:
        base = m1
    elif tf <= 15:
        base = m1.resample(f"{tf}min", label="left", closed="left").agg(
            {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    else:
        base = m5.resample(f"{tf}min", label="left", closed="left").agg(
            {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    d = base.iloc[-120:]
    X = lambda idx: [t.tz_convert(BOG) for t in idx]
    fig = go.Figure(go.Candlestick(x=X(d.index), open=d.open, high=d.high, low=d.low, close=d.close, name="Precio",
                                   increasing_line_color="#16a34a", decreasing_line_color="#dc2626"))
    p0, t0 = float(m1.close.iloc[-1]), m1.index[-1] + pd.Timedelta(minutes=1)
    if pr["n"] >= 20:
        nb = nube(p0, t0, mins_proy, pr)
    else:
        nb = proyeccion(m1, mins_proy)
    color = {"alcista": "34,197,94", "bajista": "239,68,68"}.get(pr.get("veredicto"), "59,130,246")
    xs = X(nb["tiempos"])
    fig.add_scatter(x=xs + xs[::-1], y=list(nb["b80"][1]) + list(nb["b80"][0])[::-1], fill="toself",
                    fillcolor=f"rgba({color},.13)", line=dict(width=0), name="8 de cada 10 casos", hoverinfo="skip")
    fig.add_scatter(x=xs + xs[::-1], y=list(nb["b50"][1]) + list(nb["b50"][0])[::-1], fill="toself",
                    fillcolor=f"rgba({color},.28)", line=dict(width=0), name="5 de cada 10 casos", hoverinfo="skip")
    fig.add_scatter(x=xs, y=list(nb["centro"]), line=dict(color=f"rgb({color})", width=3, dash="dot"), name="camino típico")
    fig.add_annotation(x=xs[-1], y=float(list(nb["centro"])[-1]), text=f"<b>{p(float(list(nb['centro'])[-1]))}</b>",
                       showarrow=False, xanchor="left", font=dict(color=f"rgb({color})"))
    # piso / techo de 5 h y soportes / resistencias
    df5 = pr.get("df5")
    if df5 is not None:
        f5 = df5.iloc[-1]
        fig.add_hline(y=float(f5.piso), line=dict(color="#16a34a", dash="dash", width=2),
                      annotation_text=f"<b>PISO 5h {p(float(f5.piso))}</b>", annotation_position="bottom left")
        fig.add_hline(y=float(f5.techo), line=dict(color="#dc2626", dash="dash", width=2),
                      annotation_text=f"<b>TECHO 5h {p(float(f5.techo))}</b>", annotation_position="top left")
        debajo, encima = niveles_5m(df5)
        for nivel, toques in debajo:
            fig.add_hline(y=nivel, line=dict(color="rgba(34,197,94,.55)", width=1),
                          annotation_text=f"soporte ({toques} toques)", annotation_position="bottom right",
                          annotation_font=dict(size=10, color="#22c55e"))
        for nivel, toques in encima:
            fig.add_hline(y=nivel, line=dict(color="rgba(239,68,68,.55)", width=1),
                          annotation_text=f"resistencia ({toques} toques)", annotation_position="top right",
                          annotation_font=dict(size=10, color="#ef4444"))
    # patrones y estructura
    inicio = d.index[0]
    patrones = []
    if tf == 1:
        for x in dibujos:
            if x["tipo"] != "patron" or x["x"] < inicio:
                continue
            # mismo patrón seguido (p. ej. 3 cuervos en velas 1, 2 y 3): una sola etiqueta
            if patrones and patrones[-1]["texto"] == x["texto"] and (x["x"] - patrones[-1]["x"]) <= pd.Timedelta(minutes=5):
                patrones[-1] = x
                continue
            patrones.append(x)
        patrones = patrones[-6:]
    for x in patrones:
        verde = x["dir"] > 0
        fig.add_annotation(x=x["x"].tz_convert(BOG), y=x["y"], text=f"<b>{'▲' if verde else '▼'} {x['texto']}</b>",
                           showarrow=True, arrowhead=2, arrowwidth=2, ax=0, ay=38 if verde else -38,
                           arrowcolor="#16a34a" if verde else "#dc2626", font=dict(color="#fff", size=11),
                           bgcolor="#16a34a" if verde else "#dc2626", borderpad=3)
    for x in dibujos:
        if tf == 1 and x["tipo"] in ("linea", "marca") and min(x["x"]) >= inicio:
            fig.add_scatter(x=X(x["x"]), y=x["y"], mode="lines+markers" if x["tipo"] == "linea" else "markers+text",
                            line=dict(color=x["color"], width=3), marker=dict(size=11, color=x["color"], symbol="circle-open", line=dict(width=3)),
                            text=["", f"<b>{x['texto']}</b>"] if x["tipo"] == "marca" else None, textposition="top center",
                            name=x["texto"])
    # zonas de entrada (medidas en 20 días)
    x0, x1 = X([d.index[0]])[0], xs[-1]

    def banda(y0, y1, clave, rgb):
        z = zs[clave]
        bueno = z["mejor"] is not None and z["mejor"]["ventaja"]
        fig.add_shape(type="rect", x0=x0, x1=x1, y0=y0, y1=y1, line=dict(width=0),
                      fillcolor=f"rgba({rgb},{.30 if bueno else .10})", layer="below")
        return bueno

    def etiqueta(y, clave, color, pos):
        z = zs[clave]
        bueno = z["mejor"] is not None and z["mejor"]["ventaja"]
        fig.add_annotation(x=x0, y=y, xanchor="left", yanchor=pos, showarrow=False, align="left",
                           text=f"<b>{z['titulo']}</b> → {texto_zona(z, equilibrio)}",
                           font=dict(size=11, color="#fff" if bueno else "#cbd5e1"),
                           bgcolor=color if bueno else "rgba(71,85,105,.85)", borderpad=3)

    banda(nv["piso"], nv["piso"] + nv["margen"], "toque_piso", "34,197,94")
    banda(nv["techo"] - nv["margen"], nv["techo"], "toque_techo", "239,68,68")
    fig.add_hline(y=nv["piso"] - nv["margen"], line=dict(color="#f97316", width=1.5, dash="dot"))
    fig.add_hline(y=nv["techo"] + nv["margen"], line=dict(color="#22d3ee", width=1.5, dash="dot"))
    etiqueta(nv["piso"] + nv["margen"], "toque_piso", "#15803d", "bottom")
    etiqueta(nv["techo"] - nv["margen"], "toque_techo", "#b91c1c", "top")
    etiqueta(nv["piso"] - nv["margen"], "rompe_piso", "#c2410c", "top")
    etiqueta(nv["techo"] + nv["margen"], "rompe_techo", "#0e7490", "bottom")
    # próximo techo / piso con % de tocarlo
    if df5 is not None:
        prox = proximos_niveles(df5, p0, mins_proy)
        y_lo = min(float(d.low.min()), float(min(nb["b80"][0])))
        y_hi = max(float(d.high.max()), float(max(nb["b80"][1])))
        pad = (y_hi - y_lo) * 0.12
        y_lo, y_hi = y_lo - pad, y_hi + pad
        for lado, col, pos in (("arriba", "#f43f5e", "top"), ("abajo", "#22c55e", "bottom")):
            for j, (nivel, nombre_n, pc) in enumerate(prox[lado]):
                txt = f"{'⬆' if lado == 'arriba' else '⬇'} {nombre_n} {p(nivel)} · " + (
                    f"<b>{pc:.0f}%</b> de tocarlo en {mins_proy} min" if pc is not None else "sin datos")
                if not (y_lo <= nivel <= y_hi):
                    if j == 0:   # el más cercano siempre se avisa, aunque esté fuera de la vista
                        fig.add_annotation(x=x1, y=y_hi if lado == "arriba" else y_lo, xanchor="right",
                                           yanchor="top" if lado == "arriba" else "bottom", showarrow=False,
                                           text=txt + " (fuera de vista: aleja el zoom)", font=dict(size=11, color="#fff"),
                                           bgcolor=col, borderpad=3)
                    continue
                fig.add_shape(type="line", x0=x0, x1=x1, y0=nivel, y1=nivel,
                              line=dict(color=col, width=4 if j == 0 else 2, dash="solid" if j == 0 else "dash"))
                fig.add_annotation(x=x1, y=nivel, xanchor="right", yanchor=pos, showarrow=False,
                                   text=txt, font=dict(size=12 if j == 0 else 10, color="#fff"),
                                   bgcolor=col if j == 0 else "rgba(71,85,105,.85)", borderpad=3)
    q10 = probs.get(10)
    if q10 and q10["n"]:
        sube10 = q10["sube"] >= q10["baja"]
        pct10 = q10["sube"] if sube10 else q10["baja"]
        firme = q10["veredicto"] != "neutral"
        colr = ("22,163,74" if sube10 else "220,38,38")
        fig.add_annotation(x=X([d.index[-1]])[0], y=p0, ax=60, ay=-55 if sube10 else 55, showarrow=True, arrowhead=3,
                           arrowsize=1.6, arrowwidth=4, arrowcolor=f"rgba({colr},{1 if firme else .55})",
                           text=f"<b>10 min: {'⬆ SUBE' if sube10 else '⬇ BAJA'} {pct10:.0f}%</b>" + ("" if firme else "<br>(casi 50/50)"),
                           font=dict(color="#fff", size=13), bgcolor=f"rgba({colr},{.95 if firme else .6})", borderpad=4)
    fig.add_hline(y=p0, line=dict(color="#facc15", width=1), annotation_text=f"<b>ahora {p(p0)}</b>",
                  annotation_position="right", annotation_font=dict(color="#facc15"))
    fig.add_vline(x=t0.tz_convert(BOG), line=dict(color="rgba(250,204,21,.6)", width=1, dash="dot"))
    for h in proximos(horas=1.5):
        if h["mercado"] != vivo:
            continue
        colh = "22,163,74" if h["dir"] == "CALL" else "220,38,38"
        fig.add_vrect(x0=h["entrada"].tz_convert(BOG), x1=h["vence"].tz_convert(BOG), fillcolor=f"rgba({colh},.13)",
                      line_width=0, annotation_text=f"<b>⏰ {h['dir']} {h['min']} min · {h['win']:.0f}%</b>",
                      annotation_position="top left", annotation_font=dict(color=f"rgb({colh})", size=12))
    fig.update_layout(height=600, margin=dict(l=0, r=0, t=10, b=0), xaxis_rangeslider_visible=False,
                      legend=dict(orientation="h", y=1.08, font=dict(size=11)), hovermode="x unified",
                      dragmode="pan", uirevision=f"{vivo}-{tf}")
    fig.update_xaxes(hoverformat="%d/%m %I:%M %p" if tf >= 30 else "%I:%M:%S %p",
                     tickformat="%d/%m %I %p" if tf >= 30 else "%I:%M %p")
    fig.update_yaxes(fixedrange=False, side="right")
    if df5 is not None:
        fig.update_yaxes(range=[y_lo, y_hi])
    zona_grafico.plotly_chart(fig, width='stretch', key="grafico_vivo",
                    config={"scrollZoom": True, "displaylogo": False, "doubleClick": "reset",
                            "modeBarButtonsToRemove": ["lasso2d", "select2d"]})
    zona_grafico.caption("🖱️ Rueda del mouse o dos dedos = zoom · arrastrar = moverte · doble clic = volver · "
               "⛶ arriba a la derecha del gráfico = pantalla completa. El zoom se mantiene aunque se actualice.")
    zona_grafico.caption(f"Última vela cerrada: {m1.index[-1].tz_convert(BOG):%I:%M:%S %p} · precio {p(p0)}. "
               "La nube es lo que pasó en casos parecidos, escalado a la volatilidad de hoy; no es una predicción exacta.")

    with st.expander("📊 Más detalles: razones y estadística de las próximas velas"):
        # ---------- razones ----------
        cA, cB = st.columns(2)
        with cA:
            st.markdown("### 🟢 Razones para SUBIR")
            for t in a_favor or ["_Nada claro a favor de subir ahora._"]:
                st.markdown("- " + t)
        with cB:
            st.markdown("### 🔴 Razones para BAJAR")
            for t in en_contra or ["_Nada claro a favor de bajar ahora._"]:
                st.markdown("- " + t)

        # ---------- tabla de probabilidades ----------
        filas = []
        for mm, q in probs.items():
            if q["n"] == 0:
                continue
            filas.append({"Próximas velas": f"{mm} velas ({mm} min)", "⬆ Sube": f"{q['sube']:.0f}%", "⬇ Baja": f"{q['baja']:.0f}%",
                          "Casos": q["n"], "Margen sube (90%)": f"{q['ic'][0]:.0f}–{q['ic'][1]:.0f}%",
                          "Toca el techo": f"{q['toca_techo']:.0f}%", "Toca el piso": f"{q['toca_piso']:.0f}%",
                          "Lectura": VEREDICTO[q["veredicto"]][1] + " " + q["veredicto"]})
        if filas:
            st.markdown("**📊 Estadística de las próximas velas (casos parecidos de los últimos 20 días)**")
            st.dataframe(pd.DataFrame(filas), hide_index=True, width='stretch')
        st.caption(f"Movimiento típico: 8 de cada 10 veces, en {mins_proy} min el precio terminó entre "
                   f"**{p(float(nb['b80'][0][-1]))}** y **{p(float(nb['b80'][1][-1]))}**. RSI 1 min: {rsi1:.0f}. "
                   f"{texto_sesiones(vivo)}. Se actualiza solo cada 20 segundos; los precios gratuitos pueden llegar con "
                   "1–2 minutos de retraso. Compara con el precio de Exnova. Es mi análisis, no un consejo financiero.")


panel_vivo()
if foco:
    horarios_panel()
    ranking()
    rebote_panel()
    radar()



def registro_ops():
    st.divider()
    st.subheader("📒 Mi registro de operaciones")
    st.caption("Anota cada operación real o de demo. Con ~30 sabremos si tu acierto supera el equilibrio. "
               "Esta página no guarda nada al cerrarla: descarga el archivo al terminar y súbelo la próxima vez.")
    ops = st.session_state.setdefault("ops", [])
    subido = st.file_uploader("Cargar mi registro anterior (CSV)", type="csv", key="subir_ops")
    if subido is not None and not st.session_state.get("ops_cargado") == subido.name:
        try:
            ops[:] = pd.read_csv(subido).to_dict("records")
            st.session_state["ops_cargado"] = subido.name
        except Exception as ex:
            st.warning(f"No pude leer el archivo: {ex}")
    with st.form("nueva_op", clear_on_submit=True):
        a1, a2, a3, a4, a5 = st.columns(5)
        o_mer = a1.selectbox("Mercado", list(MERCADOS))
        o_dir = a2.selectbox("Dirección", ["CALL ⬆", "PUT ⬇"])
        o_ven = a3.selectbox("Vencimiento", [1, 5, 10, 15, 30, 60], index=1, format_func=lambda m: f"{m} min")
        o_mon = a4.number_input("Monto (USD)", min_value=1.0, value=1.0, step=1.0)
        o_res = a5.selectbox("Resultado", ["Ganó", "Perdió", "Empate"])
        o_mot = st.text_input("¿Por qué entraste? (ej.: rebote confirmado en piso)")
        o_tipo = st.radio("Cuenta", ["Demo", "Real"], horizontal=True)
        if st.form_submit_button("Guardar operación"):
            ops.append({"fecha_bogota": f"{pd.Timestamp.now(tz=BOG):%Y-%m-%d %H:%M}", "mercado": o_mer, "direccion": o_dir.split()[0],
                        "vencimiento_min": o_ven, "monto_usd": o_mon, "resultado": o_res, "motivo": o_mot, "cuenta": o_tipo,
                        "pago_pct": pago})
    if ops:
        t = pd.DataFrame(ops)
        st.dataframe(t, hide_index=True, width='stretch')
        n = len(t)
        g = int((t.resultado == "Ganó").sum())
        ganancia = float((t.monto_usd * t.pago_pct / 100).where(t.resultado == "Ganó", 0).sum() -
                         t.monto_usd.where(t.resultado == "Perdió", 0).sum())
        lb = limite_bajo(100 * g / n, n)
        msg = (f"**{g} de {n} ganadas ({100 * g / n:.0f}%)** · resultado {ganancia:+.2f} USD · necesitas {equilibrio:.1f}%. ")
        if n < 30:
            msg += f"Aún son pocas: faltan {30 - n} para que el % signifique algo."
        elif lb > equilibrio:
            msg += f"Incluso en el peor caso probable ({lb:.0f}%) superas el equilibrio. ¡Buen método! Sigue anotando."
        else:
            msg += f"El peor caso probable ({lb:.0f}%) no supera el equilibrio todavía: no subas montos."
        st.markdown(msg)
        st.download_button("Descargar mi registro (CSV)", t.to_csv(index=False).encode("utf-8"), "mis_operaciones.csv", "text/csv")


registro_ops()
panel_sesiones()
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
for k, nombre in enumerate(activos):
    inst = MERCADOS[nombre]
    barra.progress((k + 1) / len(activos), text=f"Analizando {nombre}...")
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
if inactivos:
    st.markdown("<span style='opacity:.7'>No analizados (fuera de su sesión):</span> " +
                "".join(f"<span class='chip off'>{m}</span>" for m in inactivos), unsafe_allow_html=True)

resumen = []
def tabla_vencimientos(r):
    """¿Con qué vencimiento funcionó mejor cada señal en los últimos 20 días?"""
    eq = r["equilibrio"]
    for c, titulo in (("rebote", "Rebote en piso/techo"), ("continuacion", "Continuación de tendencia")):
        v = r["vencimientos"][c]
        filas = [{"Vencimiento": f"{f['min']} min", "Acierto": f"{f['acierto']}%" if f["n"] else "—", "Casos": f["n"],
                  "Peor caso probable": f"{f['lim']:.0f}%" if f["n"] else "—",
                  "¿Supera tu {:.1f}%?".format(eq): ("✅ sí" if f["ventaja"] else ("pocos casos" if f["n"] < MIN_CASOS else "❌ no"))}
                 for f in v["filas"]]
        m = v["mejor"]
        if m is None:
            resumen = "todavía no hay casos suficientes para comparar vencimientos."
        elif m["ventaja"]:
            resumen = (f"el que mejor funcionó fue **{m['min']} min** ({m['acierto']}% en {m['n']} casos) y "
                       f"**supera** el {eq:.1f}% que necesitas incluso en el peor caso probable.")
        else:
            resumen = (f"el que mejor funcionó fue **{m['min']} min** ({m['acierto']}% en {m['n']} casos), pero "
                       f"**ninguno supera con seguridad** el {eq:.1f}% que necesitas. Si operas, que sea en demo o con el mínimo.")
        st.markdown(f"**⏱️ {titulo}: ¿qué vencimiento funcionó mejor?** En los últimos 20 días, {resumen}")
        st.dataframe(pd.DataFrame(filas), hide_index=True, width='stretch')
    st.caption("Medido con las mismas señales en datos reales de 20 días (empate = pérdida). 'Peor caso probable' ya "
               "descuenta la suerte de haber probado 5 vencimientos. Lo que funcionó estos días puede cambiar: es "
               "estadística, no una promesa.")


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
        tabla_vencimientos(r)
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

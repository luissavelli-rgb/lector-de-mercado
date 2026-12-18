"use strict";
// Lector · app de miembros. Lee estado.json (lo escribe el bot cada 5 min) y lo muestra en un menú sencillo.
// Solo análisis educativo: no opera en ningún broker.
(() => {
const URL_ESTADO = "https://raw.githubusercontent.com/luissavelli-rgb/lector-de-mercado/estado/estado.json";
const URL_DESC = "https://raw.githubusercontent.com/luissavelli-rgb/lector-de-mercado/estado/descubrimientos.json";
const URL_IMP = "https://raw.githubusercontent.com/luissavelli-rgb/lector-de-mercado/estado/impulso.json";
const ONESIGNAL_APP_ID = "6ce3c065-308f-441a-93df-3530433f5234";   // OneSignal (Web, integración "Custom code")
const GRUPO = {hor: "⏰ Horarios", gig: "⚡ Vela gigante", reb: "🔄 Rebote 15m", r30: "🧲 Rebote 30m"};
const q = id => document.getElementById(id);
let E = null;                  // último estado
let desc = null;
let I = null;                  // 🎲 lecturas a 15 min (impulso.json)
const vistas = new Set(JSON.parse(localStorage.getItem("alertasVistas") || "[]"));

// ---------- utilidades ----------
const T = s => s ? new Date(s).getTime() : null;
const hora = ms => new Date(ms).toLocaleTimeString("es-CO", {hour: "numeric", minute: "2-digit"}).replace(/\s/g, " ").toLowerCase();
const dia = ms => {
  const d = new Date(ms), hoy = new Date();
  if (d.toDateString() === hoy.toDateString()) return "hoy";
  const man = new Date(hoy); man.setDate(hoy.getDate() + 1);
  if (d.toDateString() === man.toDateString()) return "mañana";
  return d.toLocaleDateString("es-CO", {weekday: "short"});
};
const f2 = x => String(x).padStart(2, "0");
function cuentaTxt(seg) {
  seg = Math.max(0, Math.ceil(seg));
  const h = Math.floor(seg / 3600), m = Math.floor(seg % 3600 / 60), s = seg % 60;
  return h ? `${h} h ${f2(m)} min` : `${m}:${f2(s)}`;
}
const flecha = d => d === "CALL" ? "⬆️ CALL" : "⬇️ PUT";
const claseDir = d => d === "CALL" ? "i-call" : "i-put";
const merc = n => E && E.mercados.find(m => m.nombre === n);
const fmtP = (v, m) => v == null ? "—" : Number(v).toFixed((merc(m) || {}).dec || 5);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const md = s => esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");
const IMP = {id: "imp", icono: "🎲", nombre: "Tengo ganas (sin ventaja probada)"};
const estrategia = id => id === "imp" ? IMP : (E && E.estrategias.find(e => e.id === id)) || {icono: "•", nombre: id};

// ---------- sonido (WebAudio, sin archivos) ----------
let audio = null, sonido = localStorage.getItem("sonido") !== "0";
function pintarSonido() { q("btnSonido").textContent = sonido ? "🔔" : "🔕"; }
function sonar(tipo = "aviso") {
  if (!sonido) return;
  try {
    audio = audio || new (window.AudioContext || window.webkitAudioContext)();
    if (audio.state === "suspended") audio.resume();
    const notas = tipo === "ya" ? [880, 1175, 1568] : tipo === "cerca" ? [660, 880] : [784, 1047];
    notas.forEach((f, i) => {
      const o = audio.createOscillator(), g = audio.createGain(), t0 = audio.currentTime + i * 0.13;
      o.type = "sine"; o.frequency.value = f;
      g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.25, t0 + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.32);
      o.connect(g).connect(audio.destination); o.start(t0); o.stop(t0 + 0.35);
    });
  } catch (x) {}
}
q("btnSonido").onclick = () => { sonido = !sonido; localStorage.setItem("sonido", sonido ? "1" : "0"); pintarSonido(); if (sonido) sonar(); };
document.addEventListener("pointerdown", () => { if (sonido && !audio) { try { audio = new (window.AudioContext || window.webkitAudioContext)(); } catch (x) {} } }, {once: true});
pintarSonido();

// ---------- aviso flotante + notificación del sistema ----------
let toastTimer = null;
function toast(texto, ruta) {
  const t = q("toast");
  t.innerHTML = texto; t.classList.add("on");
  t.onclick = () => { t.classList.remove("on"); if (ruta) ir(ruta); };
  clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("on"), 7000);
}
async function notificar(titulo, cuerpo, ruta, etiqueta) {
  if (!("Notification" in window) || Notification.permission !== "granted") return;
  if (window.OneSignal) return;   // con OneSignal las notificaciones llegan del servidor (no repetir)
  try {
    const reg = await navigator.serviceWorker.ready;
    reg.showNotification(titulo, {body: cuerpo, icon: "icono-192.png", badge: "icono-192.png", tag: etiqueta,
      data: {url: location.pathname + "#" + (ruta || "inicio")}, vibrate: [120, 60, 120]});
  } catch (x) {}
}

// ---------- datos ----------
async function cargar() {
  try {
    const r = await fetch(URL_ESTADO + "?t=" + Math.floor(Date.now() / 60000), {cache: "no-store"});
    if (!r.ok) throw new Error(r.status);
    E = await r.json();
    localStorage.setItem("estado", JSON.stringify(E));
  } catch (x) {
    if (!E) { try { E = JSON.parse(localStorage.getItem("estado") || "null"); } catch (y) {} }
  }
  if (E) { avisarNuevas(); pintar(); }
  else q("estadoTop").innerHTML = '<span class="punto"></span>el bot está preparando los datos…';
}
async function cargarDesc() {
  try { const r = await fetch(URL_DESC + "?t=" + Math.floor(Date.now() / 600000), {cache: "no-store"}); if (r.ok) desc = await r.json(); } catch (x) {}
}

// alertas nuevas (señal o "se acerca") → sonido + aviso
function avisarNuevas() {
  for (const a of E.alertas) {
    if (vistas.has(a.id) || oculto(a.mercado)) continue;
    vistas.add(a.id);
    const txt = `${a.tipo === "cerca" ? "⏳ Atenta" : "🔔 Ahora"}: ${a.mercado} ${flecha(a.dir)} ${a.min} min · ${Math.round(a.pct)}%`;
    sonar(a.tipo === "cerca" ? "cerca" : "aviso");
    toast(txt + " · toca para ver", "senal/" + encodeURIComponent(a.id));
    notificar(txt, a.tipo === "cerca" ? `Se acerca: espera a que ${a.regla || "se confirme"}.` : a.texto, "senal/" + encodeURIComponent(a.id), a.id);
  }
  localStorage.setItem("alertasVistas", JSON.stringify([...vistas].slice(-300)));
}

// ---------- 🚫 mercados que no están en Exnova (se ocultan 3 h en este teléfono) ----------
const OCULTA_MS = 3 * 3600 * 1000;
let ocultos = JSON.parse(localStorage.getItem("ocultos") || "{}");
let reportes = JSON.parse(localStorage.getItem("reportesExnova") || "[]");
const oculto = m => (ocultos[m] || 0) > Date.now();
function noEsta(m) {
  ocultos[m] = Date.now() + OCULTA_MS;
  reportes.push({m, t: new Date().toISOString()});
  reportes = reportes.slice(-200);
  localStorage.setItem("ocultos", JSON.stringify(ocultos));
  localStorage.setItem("reportesExnova", JSON.stringify(reportes));
  toast(`🚫 ${m} oculto 3 h. Gracias: queda anotado para armar el horario de Exnova.`);
  if (E) pintar(); pintarImpulso();
}
function mostrarDeNuevo(m) {
  delete ocultos[m]; localStorage.setItem("ocultos", JSON.stringify(ocultos));
  toast(`✅ ${m} visible otra vez.`); if (E) pintar(); pintarImpulso();
}
function textoReportes() {
  const f = x => new Date(x).toLocaleString("es-CO", {weekday: "short", day: "numeric", month: "short", hour: "numeric", minute: "2-digit"});
  return "Mercados que NO estaban en Exnova (sin OTC):\n" + reportes.map(r => `• ${r.m} · ${f(r.t)} (${r.t.slice(11, 16)} UTC)`).join("\n");
}
document.addEventListener("click", ev => {
  if (ev.target.closest("#sonImp")) {
    ev.preventDefault(); sonidoImp = !sonidoImp; localStorage.setItem("sonidoImp", sonidoImp ? "1" : "0");
    if (sonidoImp) { sonar("aviso"); toast("🔔 Te aviso con sonido cuando salga un gatillo (con la app abierta)."); cargarImp(); }
    pintarImpulso(); return;
  }
  const b = ev.target.closest("[data-noesta],[data-mostrar],#copiarRep");
  if (!b) return;
  ev.preventDefault(); ev.stopPropagation();
  if (b.dataset.noesta) {
    const r = ruta(), eraImp = r[0] === "impulso" || (r[0] === "senal" && (r[1] || "").startsWith("imp"));
    noEsta(b.dataset.noesta);
    if (r[0] === "senal") {   // saltar a la siguiente oportunidad de OTRO mercado
      const sig = eraImp ? impLecturas()[0] : (() => { const {al, hor} = todas(); return al.find(x => x.tipo === "senal") || hor[0] || al[0]; })();
      if (sig) { toast(`➡️ Siguiente: ${sig.mercado} ${flecha(sig.dir)}`); location.replace("#senal/" + encodeURIComponent(sig.id)); }
      else location.replace("#" + (eraImp ? "impulso" : "proximas"));
    }
  }
  else if (b.dataset.mostrar) mostrarDeNuevo(b.dataset.mostrar);
  else {
    const t = textoReportes();
    (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(
      () => toast("📋 Copiado. Pégalo en el chat con Claude."),
      () => { if (navigator.share) navigator.share({text: t}).catch(() => {}); else prompt("Copia este texto:", t); });
  }
}, true);

// ---------- oportunidades ordenadas ----------
function todas() {
  if (!E) return [];
  const ahora = Date.now();
  const al = E.alertas.filter(a => (!a.hasta || T(a.hasta) > ahora - 60000) && !oculto(a.mercado));
  const hor = E.proximas.filter(p => T(p.entrada) > ahora - 60000 && !oculto(p.mercado) && !p.exnova_cerrado);
  hor.cerradas = E.proximas.filter(p => T(p.entrada) > ahora - 60000 && p.exnova_cerrado);
  return {al, hor};
}
function buscar(id) {
  if (id.startsWith("imp|")) return impLecturas().find(o => o.id === id) || null;
  if (!E) return null;
  return E.alertas.find(a => a.id === id) || E.proximas.find(p => p.id === id) || null;
}

// ---------- 🎲 tengo ganas de operar ----------
async function cargarImp() {
  try {
    const r = await fetch(URL_IMP + "?t=" + Math.floor(Date.now() / 60000), {cache: "no-store"});
    if (r.ok) I = await r.json();
  } catch (x) {}
  avisarImp();
  pintarImpulso();
  const rr = ruta();
  if (rr[0] === "senal" && (rr[1] || "").startsWith("imp")) pintarSenal(decodeURIComponent(rr[1]));
}
function impLecturas() {
  if (!I) return [];
  const ahora = Date.now();
  return I.ahora.filter(x => T(x.vence) > ahora && !oculto(x.mercado)).map(x => ({...x, id: "imp|" + x.id, estrategia: "imp", min: I.vencimiento || 15,
    por_que: [`**${esc(x.titulo || "Gatillo")}**: ${x.por_que}.`,
      `En los últimos 20 días, en ${x.mercado}, este gatillo acertó **${Math.round(x.pct)}%** a 15 min (${x.n} casos). Es un recuento con mucho ruido, no una ventaja probada.`,
      "Tienes hasta el cierre de la siguiente vela de 5 min para entrar, y solo si el precio sigue dentro del rango. Si se salió, ya no la recomiendo."]}));
}
const fmtR = o => o.rango ? `${fmtP(o.rango[0], o.mercado)} y ${fmtP(o.rango[1], o.mercado)}` : "";
const avisoRango = o => !o.rango ? "" : `Entra solo si en Exnova el precio está entre <b>${fmtR(o)}</b>. Si ya ${o.dir === "CALL" ? "subió por encima" : "bajó por debajo"}, déjala pasar.`;
let sonidoImp = localStorage.getItem("sonidoImp") === "1";
const vistosImp = new Set(JSON.parse(localStorage.getItem("vistosImp") || "[]"));
function avisarImp() {
  for (const o of impLecturas()) {
    if (vistosImp.has(o.id) || T(o.entrada) <= Date.now()) continue;
    vistosImp.add(o.id);
    if (sonidoImp) { sonar("aviso"); toast(`🎲 ${o.mercado} ${flecha(o.dir)} 15 min · ${o.titulo} · tienes hasta ${hora(T(o.entrada))}`, "senal/" + encodeURIComponent(o.id)); }
  }
  localStorage.setItem("vistosImp", JSON.stringify([...vistosImp].slice(-300)));
}
function textoAviso() {
  const eq = (I && I.equilibrio) || 54.1, R = I.real || {}, S = I.estudio || {};
  const usarReal = R.casos >= 30;
  const pct = usarReal ? R.acierto : S.acierto;
  const col = pct == null ? "a" : pct < eq ? "r" : (usarReal && R.casos >= 100 ? "v" : "a");
  let cab;
  if (usarReal) {
    const desde = new Date(R.desde).toLocaleDateString("es-CO", {day: "numeric", month: "short"});
    cab = `<div class="grande ${col}">${pct.toFixed(1)}%</div><b>Acierto real de este modo</b>: ${R.ganadas} de ${R.casos} lecturas desde el ${desde}.
      Con 1 USD en cada una habrías ${R.usd_por_1 >= 0 ? "ganado" : "perdido"} <b>${Math.abs(R.usd_por_1).toFixed(2)} USD</b>.`;
  } else {
    cab = `<div class="grande ${col}">${pct == null ? "≈50%" : pct.toFixed(1) + "%"}</div><b>Acierto estimado</b>${S.casos ? ` en el estudio de los últimos 7 días (${S.casos} casos)` : ""}.
      El acierto real se está midiendo: van <b>${R.casos || 0}</b> lecturas cerradas; se muestra desde las 30.`;
  }
  return {col, html: `⚠️ <b>NO son señales probadas.</b> Son gatillos de práctica y no confirmo más de lo que dice este número:${cab}
    <div style="margin-top:8px">Para no perder necesitas <b>${eq}%</b> (pago 85%). Con 50% pierdes unos <b>8 USD de cada 100</b> apostados.
    Mejor en <b>cuenta demo</b>, y nunca más del 1% de tu saldo. No es consejo financiero.</div>`};
}
function pintarImpulso() {
  if (!q("avisoImp")) return;
  if (!I) { q("avisoImp").textContent = "Cargando el % real…"; q("listaImp").innerHTML = ""; return; }
  const R = I.real || {};
  q("nImp").textContent = R.casos >= 30 ? `real ${Math.round(R.acierto)}%` : "sin ventaja";
  const a = textoAviso();
  q("avisoImp").className = "aviso-imp" + (a.col === "r" ? " malo" : "");
  q("avisoImp").innerHTML = a.html;
  const ahora = Date.now(), L = impLecturas();
  const prox = L.filter(o => T(o.entrada) > ahora).sort((x, y) => T(x.entrada) - T(y.entrada))[0];
  const cer = (I.cerca || []).filter(c => !oculto(c.mercado));
  if (prox) q("relojImp").innerHTML = `🔔 ${esc(prox.mercado)} <span class="dir-${prox.dir === "CALL" ? "call" : "put"}">${flecha(prox.dir)}</span> 15 min · TIENES PARA ENTRAR
      <div class="grande" data-t="${T(prox.entrada)}" data-ya="ventana cerrada: ya no">—</div>hasta las <b>${hora(T(prox.entrada))}</b> · vence <b>${hora(T(prox.vence))}</b><br>
      <span style="font-size:.88rem">${avisoRango(prox)}</span>`;
  else if (cer.length) {
    const c = cer[0];
    q("relojImp").innerHTML = `⏳ SE ACERCA · ${esc(c.mercado)}<div class="grande">~${c.eta_min} min</div>${esc(c.texto)} (estimado: puede llegar antes, después o nunca)`;
  } else {
    const sig = Math.ceil((ahora + 1000) / 300000) * 300000 + 120000;   // el bot revisa ~1-2 min después del cierre de vela
    q("relojImp").innerHTML = `👀 ESPERANDO UN GATILLO · próxima revisión en<div class="grande" data-t="${sig}" data-ya="en cualquier momento">—</div>
      ${E && !E.mercado_abierto ? "El mercado real está cerrado." : "Solo aviso cuando el precio toca o rompe un piso/techo, o tras un salto fuerte."}`;
  }
  q("relojImp").dataset.urge = prox ? T(prox.entrada) : "";
  q("sonImp").textContent = sonidoImp ? "🔔 Sonido de avisos: activado" : "🔕 Avisarme con sonido (con la app abierta)";
  q("listaImp").innerHTML = (L.length ? L.map(o => {
    const ya = T(o.entrada) <= ahora;
    return `<button class="item ${claseDir(o.dir)}${ya ? " gris" : ""}" data-ir="senal/${encodeURIComponent(o.id)}"${ya ? "" : ` data-urge="${T(o.entrada)}"`}>
      <div class="izq"><div class="t1">${esc(o.mercado)} · <span class="dir-${o.dir === "CALL" ? "call" : "put"}">${flecha(o.dir)}</span> 15 min</div>
      <div class="t2">${esc(o.titulo || "")} · ${Math.round(o.pct)}% en ${o.n} casos</div>
      <div class="t2">${ya ? "ventana cerrada: ya no la recomiendo · vence " + hora(T(o.vence)) : "entra solo entre " + fmtR(o)}</div></div>
      <div class="der"><b data-t="${ya ? T(o.vence) : T(o.entrada)}">—</b><small>${ya ? "para vencer" : "para entrar"}</small></div></button>
      <button class="mini derecha" data-noesta="${esc(o.mercado)}">🚫 ${esc(o.mercado)} no está en Exnova</button>`;
  }).join("") : `<div class="vacio">${E && !E.mercado_abierto ? "Fin de semana: el mercado real está cerrado." :
    "Ningún gatillo ahora. Es normal: el bot espera a que pase algo en lugar de inventar entradas."}</div>`) +
    (cer.length ? `<div class="seccion">⏳ Se acercan</div>` + cer.map(c => `<div class="item cerca"><div class="izq"><div class="t1">${esc(c.mercado)} · ${c.lado === "salto" ? "salto de 15 min" : c.lado + " " + fmtP(c.nivel, c.mercado)}</div>
      <div class="t2">${esc(c.texto)}</div><div class="t2">${c.si_rompe ? `Si toca y se sostiene: ${flecha(c.si_sostiene)} · si lo rompe: ${flecha(c.si_rompe)}` : `Si llega: ${flecha(c.si_sostiene)}`}</div></div>
      <div class="der"><b>~${c.eta_min}</b><small>min (estimado)</small></div></div>`).join("") : "");
  const rec = I.recientes || [];
  q("recImp").innerHTML = rec.length ? rec.map(x => `<div class="item ${claseDir(x.dir)}"><div class="izq"><div class="t1">${esc(x.mercado)} · ${flecha(x.dir)}</div>
      <div class="t2">${dia(T(x.entrada))} ${hora(T(x.entrada))} · ${x.titulo ? esc(x.titulo) + " · " : ""}decía ${Math.round(x.pct)}%</div></div>
      <div class="der res">${x.resultado === "gano" ? "✅" : "❌"}</div></div>`).join("")
    : `<div class="vacio">Todavía no ha vencido ninguna.</div>`;
  tic();
}

// ---------- pintar ----------
function pintar() {
  const gen = T(E.generado), min = Math.round((Date.now() - gen) / 60000);
  const vivo = E.mercado_abierto && min < 20;
  q("estadoTop").innerHTML = `<span class="punto ${vivo ? "vivo" : ""}"></span>` +
    (E.mercado_abierto ? `mercado abierto · revisado ${min <= 0 ? "ahora" : "hace " + min + " min"}` : "mercado real cerrado (fin de semana)");
  const abiertos = E.mercados.filter(m => (m.operable ?? m.se_mueve) && !oculto(m.nombre));
  q("nMerc").textContent = E.mercado_abierto ? abiertos.length : "0";
  const {al, hor} = todas();
  q("nProx").textContent = al.length ? al.length + " ya" : hor.length;
  pintarHero(); pintarMercados(); pintarProximas(); pintarEstrategias(); pintarDesc();
  const r = ruta();
  if (r[0] === "senal") pintarSenal(decodeURIComponent(r[1] || ""));
  if (r[0] === "estrategia") pintarEstrategia(r[1]);
}

function lineaItem(o, esAlerta) {
  const ahora = Date.now();
  let der, t2, cls = claseDir(o.dir), urge = "";
  if (esAlerta) {
    const e = estrategia(o.estrategia);
    if (o.tipo === "cerca") {
      cls = "cerca";
      t2 = `${e.icono} Se acerca · espera a que ${esc(o.regla || "se confirme")}`;
      der = `<b data-t="${T(o.hasta)}">—</b><small>vela 5 min</small>`;
    } else {
      t2 = `${e.icono} ${esc(e.nombre)} · ${esc(o.texto || "")}`;
      der = `<b class="${o.dir === "CALL" ? "sube" : "baja"}">AHORA</b><small>válida <span data-t="${T(o.hasta)}">—</span></small>`;
    }
  } else {
    const s = (T(o.entrada) - ahora) / 1000;
    t2 = `⏰ ${dia(T(o.entrada))} a las ${hora(T(o.entrada))} · vence ${hora(T(o.vence))}`;
    der = s > 6 * 3600 ? `<b style="font-size:1rem">${hora(T(o.entrada))}</b><small>${dia(T(o.entrada))}</small>`
                       : `<b data-t="${T(o.entrada)}">—</b><small>para entrar</small>`;
    urge = ` data-urge="${T(o.entrada)}"`;
    if (s > 6 * 3600) cls += " gris";
    if (o.exnova_cerrado) { cls += " gris"; t2 = "🔒 A esa hora en Exnova solo hay OTC: no se avisa · " + t2; urge = ""; }
  }
  return `<button class="item ${cls}"${urge} data-ir="senal/${encodeURIComponent(o.id)}">
    <div class="izq"><div class="t1">${esc(o.mercado)} <span class="dir-${o.dir === "CALL" ? "call" : "put"}">${flecha(o.dir)}</span> ${o.min} min
      <span class="pill ${o.pct >= 60 ? "verde" : o.pct >= 54.1 ? "amarillo" : "gris"}">${Math.round(o.pct)}%</span></div>
      <div class="t2">${t2}</div></div><div class="der">${der}</div></button>`;
}

function pintarHero() {
  const h = q("hero"), {al, hor} = todas();
  const ya = al.find(a => a.tipo === "senal");
  const o = ya || hor[0] || al[0];
  if (!o) {
    h.className = "hero";
    h.innerHTML = `<div class="etq">Próxima oportunidad</div><div class="que">Nada por ahora</div>
      <div class="pie">${E.mercado_abierto ? "El bot revisa cada 5 minutos." : "El mercado real abre el domingo 5 p.m. (hora de Nueva York)."}</div>`;
    h.onclick = null; return;
  }
  const e = estrategia(o.estrategia);
  let reloj, pie;
  if (ya) { reloj = `<span class="${ya.dir === "CALL" ? "sube" : "baja"}">AHORA</span>`; pie = `${e.icono} ${esc(e.nombre)} · válida por <b data-t="${T(ya.hasta)}">—</b>`; }
  else if (o.entrada) { reloj = `<span data-t="${T(o.entrada)}" data-ya="¡ENTRA!">—</span>`; pie = `entra ${dia(T(o.entrada))} a las <b>${hora(T(o.entrada))}</b> · vence ${hora(T(o.vence))} · toca para ver por qué`; }
  else { reloj = `<span data-t="${T(o.hasta)}">—</span>`; pie = `⏳ se acerca: espera a que ${esc(o.regla || "se confirme")}`; }
  h.className = "hero" + (ya ? " ahora" : "");
  if (o.entrada) h.dataset.urge = T(o.entrada); else delete h.dataset.urge;
  h.innerHTML = `<div class="etq">${ya ? "🔔 Oportunidad ahora" : "Próxima oportunidad"}</div>
    <div class="que">${e.icono} ${esc(o.mercado)} <span class="dir-${o.dir === "CALL" ? "call" : "put"}">${flecha(o.dir)}</span> ${o.min} min · ${Math.round(o.pct)}%</div>
    <div class="reloj">${reloj}</div><div class="pie">${pie}</div>`;
  h.onclick = () => ir("senal/" + encodeURIComponent(o.id));
}

function pintarMercados() {
  const exAb = m => !m.exnova || m.exnova.abierto;
  const html = E.mercados.slice().sort((a, b) => (exAb(b) - exAb(a)) || (b.se_mueve - a.se_mueve)).map(m => {
    const c = m.cambio_hoy;
    const oc = oculto(m.nombre), cer = !exAb(m);
    return `<div class="merc ${m.se_mueve && !oc && !cer ? "" : "dormido"}"><div class="n">${oc ? "🚫" : cer ? "🔒" : m.se_mueve ? "🟢" : "⚪"} ${esc(m.nombre)}</div>
      <div class="p">${fmtP(m.precio, m.nombre)}</div>
      <div class="s">${cer ? `En Exnova solo OTC ahora · el real abre ${dia(T(m.exnova.abre))} a las ${hora(T(m.exnova.abre))}${m.exnova.confirmado ? "" : " (sin confirmar)"}` : oc ? `No está en Exnova: oculto hasta las ${hora(ocultos[m.nombre])}` : (m.se_mueve ? "Se mueve ahora" : "Fuera de su sesión: poco movimiento") + " · " + m.sesiones.join(", ")}</div>
      <div class="c ${c > 0 ? "sube" : c < 0 ? "baja" : ""}">${c == null ? "" : (c > 0 ? "▲ " : c < 0 ? "▼ " : "") + Math.abs(c).toFixed(2) + "% hoy"}</div>
      ${oc ? `<button class="mini" data-mostrar="${esc(m.nombre)}">🔁 Ya está, mostrar</button>` : !cer && (m.operable ?? m.se_mueve) ? `<button class="mini" data-noesta="${esc(m.nombre)}">🚫 No está en Exnova</button>` : ""}</div>`;
  }).join("");
  q("listaMerc").innerHTML = E.mercado_abierto ? html :
    `<div class="vacio">El mercado real está cerrado. En Exnova solo verás OTC: no operar.</div>` + html;
  q("listaRep").innerHTML = reportes.length ? `<div class="caja" style="margin:0"><b>🚫 Has marcado ${reportes.length} vez${reportes.length === 1 ? "" : "es"} que un mercado no estaba en Exnova.</b>
      <div class="sub" style="margin:4px 0 10px">Mándame la lista y con ella armo el horario de Exnova para todos.</div>
      <button class="btn-oro" id="copiarRep" type="button">📋 Copiar mis reportes</button></div>` : "";
  q("listaSes").innerHTML = E.sesiones.map(s => `<div class="merc ${s.abierta ? "" : "dormido"}"><div class="n">${s.abierta ? "🟢" : "⚪"} ${esc(s.nombre)}</div>
    <div class="p">${s.abierta ? '<span class="pill verde">abierta</span>' : '<span class="pill gris">cerrada</span>'}</div>
    <div class="s">${dia(T(s.abre))} ${hora(T(s.abre))} – ${hora(T(s.cierra))}</div><div></div></div>`).join("");
}

function pintarProximas() {
  const {al, hor} = todas();
  q("listaAhora").innerHTML = al.length ? al.map(a => lineaItem(a, true)).join("") :
    `<div class="vacio">Nada ahora mismo. Te aviso con sonido${window.Notification?.permission === "granted" ? " y notificación" : ""} cuando aparezca algo.</div>`;
  q("listaHor").innerHTML = hor.length ? hor.slice(0, 12).map(p => lineaItem(p, false)).join("") :
    `<div class="vacio">No hay horarios en las próximas horas.</div>`;
}

function statsVivo(id) {   // % en vivo desde el registro de miembros (solo si ya entraron con su código)
  try {
    if (!GRUPO[id] || typeof ops === "undefined" || !ops.length) return null;
    const h = ops.filter(o => o.grupo === GRUPO[id] && (o.resultado === "gano" || o.resultado === "perdio"));
    if (!h.length) return {n: 0};
    const g = h.filter(o => o.resultado === "gano").length;
    return {n: h.length, pct: 100 * g / h.length, g};
  } catch (x) { return null; }
}
function medidor(pct) {
  if (pct == null) return "";
  const col = pct >= 60 ? "var(--verde)" : pct >= 54.1 ? "var(--amarillo)" : "var(--rojo)";
  const w = Math.max(0, Math.min(100, (pct - 40) / 40 * 100)), eq = (54.1 - 40) / 40 * 100;
  return `<div class="medidor"><div style="width:${w}%;background:${col}"></div><i style="left:${eq}%"></i></div>`;
}
function pintarEstrategias() {
  q("listaEst").innerHTML = E.estrategias.map(e => {
    const p = e.estudio.acierto, v = statsVivo(e.id);
    const vivoTxt = v == null ? "" : v.n ? ` · en vivo: <b>${v.pct.toFixed(0)}%</b> de ${v.n}` : " · en vivo: aún sin casos";
    return `<button class="est" data-ir="estrategia/${e.id}"><div class="cab"><span class="ico">${e.icono}</span><b>${esc(e.nombre)}
      <span class="pill ${e.estado === "activa" ? "verde" : "amarillo"}">${e.estado}</span></b>
      <span class="pct" style="color:${p == null ? "var(--blanco)" : p >= 60 ? "var(--verde)" : p >= 54.1 ? "var(--amarillo)" : "var(--rojo)"}">${p == null ? "20 d" : p.toFixed(0) + "%"}</span></div>
      ${medidor(p)}<div class="sub" style="margin:4px 0 0">${esc(e.que_es)}<br>Estudio: ${p == null ? "" : e.estudio.casos.toLocaleString("es-CO") + " casos, "}${esc(e.estudio.periodo)}${vivoTxt}</div></button>`;
  }).join("");
}
function pintarEstrategia(id) {
  const e = estrategia(id), v = statsVivo(id), {al, hor} = todas();
  const mias = [...al.filter(a => a.estrategia === id).map(a => lineaItem(a, true)),
                ...hor.filter(p => p.estrategia === id).slice(0, 10).map(p => lineaItem(p, false))];
  q("p-estrategia").innerHTML = `<div class="tit">${e.icono} ${esc(e.nombre)} <span class="pill ${e.estado === "activa" ? "verde" : "amarillo"}">${e.estado}</span></div>
    <div class="caja"><h3>Qué es</h3>${esc(e.que_es)}<h3 style="margin-top:10px">Cómo se opera</h3>${esc(e.como)}
      ${medidor(e.estudio.acierto)}<div class="sub" style="margin:0">Estudio: ${e.estudio.acierto == null ? "se mide con los últimos 20 días de cada mercado" :
        `<b>${e.estudio.acierto.toFixed(1)}%</b> en ${e.estudio.casos.toLocaleString("es-CO")} casos (${esc(e.estudio.periodo)})`}.
        ${v == null ? (GRUPO[id] ? "Entra en 📊 Eficiencia con tu código para ver cómo va en vivo." : "") : v.n ? `En vivo: <b>${v.g} de ${v.n}</b> (${v.pct.toFixed(0)}%).` : "En vivo: aún sin casos."}</div></div>
    <div class="seccion">Próximas señales de esta estrategia</div>
    <div class="lista">${mias.join("") || `<div class="vacio">Ninguna por ahora. ${id === "hor" ? "" : "Esta aparece sola cuando el mercado la da; te aviso con sonido."}</div>`}</div>`;
}

function pintarDesc() {
  const L = q("listaDesc");
  if (!desc || !desc.patrones) {
    L.innerHTML = `<div class="vacio">El primer informe semanal sale el lunes. Aquí verás qué patrones nuevos aparecieron en los últimos 7 días,
      cuántas veces funcionaron y si vale la pena seguir probándolos.</div>`;
    return;
  }
  L.innerHTML = (desc.resumen ? `<div class="caja">${md(desc.resumen)}</div>` : "") + (desc.patrones.length ? desc.patrones.map(p => `
    <div class="caja"><h3>${esc(p.titulo)} <span class="pill amarillo">en prueba</span></h3>${md(p.texto)}
      ${medidor(p.acierto)}<div class="sub" style="margin:0">${p.acierto.toFixed(0)}% en ${p.n} casos · ${esc(p.periodo || "últimos 7 días")}</div></div>`).join("")
    : `<div class="vacio">Esta semana no apareció nada que se sostenga. Eso también es información: no hay que inventar señales.</div>`);
}

// ---------- pantalla de una señal ----------
function pintarSenal(id) {
  const o = buscar(id), P = q("p-senal");
  if (!o) { P.innerHTML = `<div class="vacio">Esta oportunidad ya pasó. Vuelve a ⏰ Próximas oportunidades.</div>`; return; }
  const e = estrategia(o.estrategia), m = merc(o.mercado) || {};
  let caja;
  if (o.estrategia === "imp") caja = `<div class="reloj-caja" data-urge="${T(o.entrada)}">⏳ TIENES PARA ENTRAR<div class="grande" data-t="${T(o.entrada)}" data-ya="VENTANA CERRADA: ya no">—</div>
      hasta las <b>${hora(T(o.entrada))}</b> · vence <b>${hora(T(o.vence))}</b><br>${avisoRango(o)}</div>`;
  else if (o.entrada) caja = `<div class="reloj-caja" data-urge="${T(o.entrada)}">⏳ ENTRA EN<div class="grande" data-t="${T(o.entrada)}" data-ya="¡ENTRA AHORA!">—</div>
      a las <b>${hora(T(o.entrada))}</b> (${dia(T(o.entrada))}), al cierre de la vela de 5 min · vence <b>${hora(T(o.vence))}</b></div>`;
  else if (o.tipo === "cerca") caja = `<div class="reloj-caja urge">⏳ TODAVÍA NO: espera a que ${esc(o.regla || "se confirme")}
      <div class="grande" data-t="${T(o.hasta)}">—</div>para que cierre la vela de 5 min</div>`;
  else caja = `<div class="reloj-caja" style="border-color:var(--verde)">🟢 <b>SE PUEDE ENTRAR AHORA</b>
      <div class="grande" data-t="${T(o.hasta)}">—</div>válida hasta que cierre la próxima vela de 5 min</div>`;
  let cerca = "";
  if (o.nivel != null && m.precio != null && m.atr) {
    const dist = Math.abs(o.nivel - m.precio), veces = dist / m.atr, pct = Math.max(0, Math.min(100, 100 - veces * 50));
    cerca = `<div class="caja" style="padding:10px 14px"><b>🎯 Punto de entrada ${fmtP(o.nivel, o.mercado)}</b> · precio ${fmtP(m.precio, o.mercado)}
      <div class="cerca-barra"><div style="width:${pct}%"></div></div>
      <div class="sub" style="margin:0">Faltan ${fmtP(dist, o.mercado)} (${o.nivel > m.precio ? "arriba" : "abajo"}), unas ${veces.toFixed(1)} velas normales de 5 min.</div></div>`;
  }
  const porQue = Array.isArray(o.por_que) ? o.por_que : [o.por_que];
  P.innerHTML = `<div class="cab-senal ${claseDir(o.dir)}"><div class="flecha">${o.dir === "CALL" ? "⬆" : "⬇"}</div>
      <div><b>${o.dir} · ${esc(o.mercado)}</b><br>vencimiento <b>${o.min} min</b> · ${e.icono} ${esc(e.nombre)} · ${Math.round(o.pct)}%</div></div>
    ${o.estrategia === "imp" && I ? `<div class="aviso-imp${textoAviso().col === "r" ? " malo" : ""}">${textoAviso().html}</div>` : ""}
    ${caja}${cerca}
    <button class="btn-linea noesta" data-noesta="${esc(o.mercado)}">🚫 ${esc(o.mercado)} no está en Exnova ahora</button>
    <div class="grafico"><canvas id="lienzo"></canvas></div>
    <div class="sub" style="margin:0 2px">Velas de 5 min · <span style="color:var(--verde)">— piso</span> · <span style="color:var(--rojo)">— techo</span> ·
      <span style="color:var(--oro2)">··· entrada</span> · <span style="color:var(--amarillo)">— precio ahora</span>. Compara con Exnova: puede ir 1–2 min atrás.</div>
    <div class="caja"><h3>💡 Por qué esta señal${o.entrada ? " y por qué a esta hora" : ""}</h3>
      ${porQue.filter(Boolean).map((t, i) => `<p style="margin:${i ? "8px" : "0"} 0 0;${i === 2 ? "color:var(--gris);font-size:.86rem" : ""}">${md(t)}</p>`).join("")}
      ${o.texto ? `<p style="margin:8px 0 0">${md(o.texto)}</p>` : ""}${o.nota ? `<p style="margin:8px 0 0">${md(o.nota)}</p>` : ""}</div>
    <div class="caja"><h3>📲 Cómo hacerla en Exnova</h3><ol>
      <li>Abre <b>${esc(o.mercado)}</b> (mercado real, no OTC).</li>
      <li>Elige vencimiento <b>${o.min} minutos</b>. Si Exnova no lo ofrece, sáltala: no cambies el vencimiento.</li>
      <li>Monto: 1% de tu saldo. Nada de doblar después de perder.</li>
      <li>${o.estrategia === "imp" ? `Si el precio sigue en el rango, toca ANTES de que el reloj llegue a 0 (${hora(T(o.entrada))}) ` : o.entrada ? `Cuando el reloj llegue a 0 (${hora(T(o.entrada))}), toca ` : o.tipo === "cerca" ? "Solo si se cumple la condición, toca " : "Toca "}
        <b class="dir-${o.dir === "CALL" ? "call" : "put"}">${o.dir === "CALL" ? "⬆️ CALL (sube)" : "⬇️ PUT (baja)"}</b>. ${o.estrategia === "imp" ? "Si el precio ya se salió del rango o el reloj llegó a 0, déjala pasar." : "Si llegas más de 1 minuto tarde, déjala pasar."}</li></ol></div>
    <div class="botones"><a class="btn-linea" href="https://lector-de-mercado.streamlit.app" target="_blank" rel="noopener">Análisis completo ↗</a>
      <button class="btn-linea" data-ir="${o.estrategia === "imp" ? "impulso" : "estrategia/" + o.estrategia}">${e.icono} ${o.estrategia === "imp" ? "Volver a las lecturas" : "Ver la estrategia"}</button></div>
    <p class="nota">Es análisis educativo, no una recomendación de inversión. Ninguna señal gana siempre.</p>`;
  requestAnimationFrame(() => dibujar(q("lienzo"), o, m));
}

// gráfico de velas en canvas (sin librerías)
function dibujar(cv, o, m) {
  if (!cv || !m.velas || !m.velas.length) { if (cv) cv.parentElement.innerHTML = '<div class="vacio">Sin velas recientes de este mercado.</div>'; return; }
  const dpr = window.devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight;
  cv.width = W * dpr; cv.height = H * dpr;
  const c = cv.getContext("2d"); c.scale(dpr, dpr);
  const v = m.velas.slice(-60).map(r => ({t: T(r[0]), o: r[1], h: r[2], l: r[3], c: r[4]}));
  const paso = 5 * 60000, t0 = v[0].t;
  let tFin = v[v.length - 1].t + paso * 6;
  if (o.vence) tFin = Math.max(tFin, Math.min(T(o.vence) + paso * 2, v[v.length - 1].t + paso * 30));
  const precio = m.precio;
  let lo = Math.min(...v.map(x => x.l)), hi = Math.max(...v.map(x => x.h));
  const cerca = y => y != null && Math.abs(y - precio) < 6 * (m.atr || (hi - lo));
  [m.piso, m.techo, o.nivel].forEach(y => { if (cerca(y)) { lo = Math.min(lo, y); hi = Math.max(hi, y); } });
  const pad = (hi - lo) * 0.12 || 1e-4; lo -= pad; hi += pad;
  const derecha = 62, X = t => 4 + (W - derecha - 8) * (t - t0) / (tFin - t0), Y = y => 10 + (H - 30) * (hi - y) / (hi - lo);
  // rejilla y precios
  c.font = "11px system-ui"; c.textAlign = "left";
  for (let i = 0; i <= 4; i++) {
    const y = lo + (hi - lo) * i / 4;
    c.strokeStyle = "rgba(159,176,207,.10)"; c.beginPath(); c.moveTo(0, Y(y)); c.lineTo(W - derecha, Y(y)); c.stroke();
    c.fillStyle = "#6b7fa6"; c.fillText(Number(y).toFixed(m.dec || 5), W - derecha + 4, Y(y) + 4);
  }
  const pasoX = [1800000, 3600000, 7200000].find(p => (X(t0 + p) - X(t0)) >= 64) || 7200000;
  for (let t = Math.ceil(t0 / pasoX) * pasoX; t < tFin; t += pasoX) {
    c.fillStyle = "#6b7fa6"; c.fillText(hora(t), X(t) - 18, H - 6);
  }
  // ventana de la operación
  const verde = "#16c784", rojo = "#ea3943", oro = "#f5d77a";
  if (o.entrada) {
    c.fillStyle = o.dir === "CALL" ? "rgba(22,199,132,.13)" : "rgba(234,57,67,.13)";
    c.fillRect(X(T(o.entrada)), 0, X(T(o.vence)) - X(T(o.entrada)), H - 20);
    c.strokeStyle = oro; c.lineWidth = 2; c.beginPath(); c.moveTo(X(T(o.entrada)), 0); c.lineTo(X(T(o.entrada)), H - 20); c.stroke();
    c.fillStyle = oro; c.font = "bold 12px system-ui"; c.fillText("ENTRA " + hora(T(o.entrada)), X(T(o.entrada)) + 4, 22);
  }
  const linea = (y, col, txt, guion) => {
    if (!cerca(y)) return;
    c.save(); c.strokeStyle = col; c.lineWidth = 2; c.setLineDash(guion || []);
    c.beginPath(); c.moveTo(0, Y(y)); c.lineTo(W - derecha, Y(y)); c.stroke(); c.restore();
    c.fillStyle = col; c.font = "bold 11px system-ui"; c.fillText(txt, 6, Y(y) - 4);
  };
  linea(m.piso, verde, "PISO " + Number(m.piso).toFixed(m.dec), [6, 5]);
  linea(m.techo, rojo, "TECHO " + Number(m.techo).toFixed(m.dec), [6, 5]);
  if (o.nivel != null) linea(o.nivel, oro, "🎯 ENTRADA " + Number(o.nivel).toFixed(m.dec), [2, 4]);
  // velas
  const ancho = Math.max(2, (X(t0 + paso) - X(t0)) * 0.65);
  v.forEach(x => {
    const col = x.c >= x.o ? verde : rojo, cx = X(x.t + paso / 2);
    c.strokeStyle = col; c.lineWidth = 1; c.beginPath(); c.moveTo(cx, Y(x.h)); c.lineTo(cx, Y(x.l)); c.stroke();
    c.fillStyle = col; c.fillRect(cx - ancho / 2, Y(Math.max(x.o, x.c)), ancho, Math.max(1, Math.abs(Y(x.o) - Y(x.c))));
  });
  // precio ahora + flecha de dirección
  c.save(); c.strokeStyle = "#f5c518"; c.lineWidth = 1; c.beginPath(); c.moveTo(0, Y(precio)); c.lineTo(W - derecha, Y(precio)); c.stroke(); c.restore();
  c.fillStyle = "#f5c518"; c.fillRect(W - derecha, Y(precio) - 9, derecha, 18);
  c.fillStyle = "#1a1300"; c.font = "bold 11px system-ui"; c.fillText(Number(precio).toFixed(m.dec), W - derecha + 4, Y(precio) + 4);
  const ax = o.entrada ? X(T(o.entrada)) + 18 : X(v[v.length - 1].t + paso) + 18, ay = Y(precio), sube = o.dir === "CALL";
  c.fillStyle = sube ? verde : rojo; c.beginPath();
  c.moveTo(ax, ay + (sube ? -46 : 46)); c.lineTo(ax - 11, ay + (sube ? -28 : 28)); c.lineTo(ax + 11, ay + (sube ? -28 : 28)); c.closePath(); c.fill();
  c.fillRect(ax - 4, ay + (sube ? -28 : 8), 8, 20);
}

// ---------- navegación (con el botón atrás del teléfono) ----------
const PANTALLAS = ["inicio", "mercados", "proximas", "estrategias", "estrategia", "senal", "eficiencia", "descubrimientos", "impulso"];
function ruta() { return (location.hash.replace(/^#\/?/, "") || "inicio").split("/"); }
function ir(r) { location.hash = "#" + r; }
function mostrar() {
  const r = ruta(), p = PANTALLAS.includes(r[0]) ? r[0] : "inicio";
  document.querySelectorAll(".pantalla").forEach(s => s.hidden = true);
  const el = p === "eficiencia" ? q("reg") : q("p-" + p);
  el.hidden = false;
  el.style.animation = "none"; void el.offsetWidth; el.style.animation = "";
  q("atras").hidden = p === "inicio";
  if (E && p === "senal") pintarSenal(decodeURIComponent(r[1] || ""));
  if (E && p === "estrategia") pintarEstrategia(r[1]);
  if (p === "descubrimientos" && !desc) cargarDesc().then(pintarDesc);
  if (p === "impulso" || (p === "senal" && (r[1] || "").startsWith("imp"))) cargarImp();
  window.scrollTo(0, 0);
  tic();
}
window.addEventListener("hashchange", mostrar);
q("atras").onclick = () => { if (history.length > 1) history.back(); else ir("inicio"); };
document.addEventListener("click", ev => {
  const b = ev.target.closest("[data-ir]");
  if (b) { ev.preventDefault(); ir(b.dataset.ir); }
});

// ---------- reloj: cuentas regresivas, parpadeo y recordatorios ----------
const avisados = new Set(JSON.parse(localStorage.getItem("recordados") || "[]"));
function recordar(clave, fn) { if (avisados.has(clave)) return; avisados.add(clave); localStorage.setItem("recordados", JSON.stringify([...avisados].slice(-200))); fn(); }
function tic() {
  const ahora = Date.now();
  document.querySelectorAll("[data-t]").forEach(el => {
    const s = (+el.dataset.t - ahora) / 1000;
    el.textContent = s > 0 ? cuentaTxt(s) : (el.dataset.ya || "¡ya!");
  });
  document.querySelectorAll("[data-urge]").forEach(el => {
    const s = (+el.dataset.urge - ahora) / 1000;
    el.classList.toggle("urge", s > 0 && s <= 120);
  });
  if (!E) return;
  for (const p of E.proximas.filter(p => !oculto(p.mercado) && !p.exnova_cerrado)) {   // recordatorios con la app abierta (las notificaciones del servidor llegan aunque esté cerrada)
    const s = (T(p.entrada) - ahora) / 1000, r = "senal/" + encodeURIComponent(p.id);
    const txt = `${p.mercado} ${flecha(p.dir)} ${p.min} min · ${Math.round(p.pct)}%`;
    for (const [lim, nombre] of [[900, "15 min"]]) {
      if (s <= lim && s > lim - 60) recordar(p.id + "|" + lim, () => { sonar("cerca"); toast(`⏰ En ${nombre}: ${txt}`, r); notificar(`⏰ En ${nombre}: ${p.mercado}`, txt, r, p.id + lim); });
    }
    if (s <= 60 && s > 0) recordar(p.id + "|60", () => { sonar("ya"); toast(`🟢 ¡Prepárate! ${txt} · entra en 1 min`, r); notificar(`🟢 Entra en 1 min: ${p.mercado}`, txt, r, p.id + "60"); });
  }
}
setInterval(tic, 500);

// ---------- notificaciones ----------
const enAppInstalada = matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
const esIOS = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
function pintarNoti() {
  const caja = q("notiCaja");
  if (!("Notification" in window)) {
    if (esIOS && !enAppInstalada) {
      caja.hidden = false;
      caja.querySelector(".t").innerHTML = "<b>Para recibir avisos en iPhone</b><br><span class='sub' style='margin:0'>Instala primero la app (Compartir ⬆️ → Agregar a inicio) y ábrela desde su ícono.</span>";
      q("btnNoti").hidden = true;
    } else caja.hidden = true;
    return;
  }
  caja.hidden = Notification.permission !== "default";
}
q("btnNoti").onclick = async () => {
  sonar();
  if (ONESIGNAL_APP_ID && window.OneSignal) { try { await OneSignal.Notifications.requestPermission(); } catch (x) {} }
  else { try { await Notification.requestPermission(); } catch (x) {} }
  pintarNoti();
  if (Notification.permission === "granted") { toast("✅ Listo: te aviso 15 min y 1 min antes, y cuando algo se acerque."); notificar("✅ Avisos activados", "Así se verán los avisos del Lector.", "inicio", "prueba"); }
};
if (ONESIGNAL_APP_ID) {
  window.OneSignalDeferred = window.OneSignalDeferred || [];
  const s = document.createElement("script"); s.src = "https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js"; s.defer = true; document.head.appendChild(s);
  // un solo service worker (sw.js) que también carga el de OneSignal, para no pelear por el mismo alcance
  OneSignalDeferred.push(async OS => {
    try {
      await OS.init({appId: ONESIGNAL_APP_ID, serviceWorkerPath: "lector-de-mercado/sw.js",
        serviceWorkerParam: {scope: "/lector-de-mercado/"}, notifyButton: {enable: false}, autoResubscribe: true,
        welcomeNotification: {title: "Lector de Mercado", message: "¡Listo! Te avisaremos antes de cada oportunidad."}});
      window.OneSignal = OS; pintarNoti();
    } catch (x) { console.warn("OneSignal", x); }
  });
}
pintarNoti();

// ---------- arranque ----------
mostrar();
cargar();
if (sonidoImp) cargarImp();
setInterval(() => { if (!document.hidden) cargar(); }, 60000);
setInterval(() => { const p = ruta(); if (!document.hidden && (sonidoImp || p[0] === "impulso" || (p[0] === "senal" && (p[1] || "").startsWith("imp")))) cargarImp(); }, 60000);
document.addEventListener("visibilitychange", () => { if (!document.hidden) cargar(); });
// el registro de miembros avisa cuando se abre, para mostrar el % en vivo en Estrategias
setInterval(() => { try { if (typeof ops !== "undefined" && ops.length && q("nEf").textContent === "🔒") { q("nEf").textContent = ops.length; if (E) pintarEstrategias(); } } catch (x) {} }, 2000);
})();

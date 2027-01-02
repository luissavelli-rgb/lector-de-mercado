"use strict";
// Lector · app de miembros. Lee estado.json (lo escribe el bot cada 5 min) y lo muestra en un menú sencillo.
// Solo análisis educativo: no opera en ningún broker.
(() => {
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
function pintarSonido() { q("icoSonido").textContent = sonido ? "🔔 encendido" : "🔕 apagado"; q("btnAjustes").textContent = sonido ? "🔔" : "🔕"; if (window.Toques) Toques.pintar(); }
const ctxAudio = () => { audio = audio || new (window.AudioContext || window.webkitAudioContext)(); if (audio.state !== "running") audio.resume(); return audio; };
window.sonidoApp = {ctx: ctxAudio, encendido: () => sonido};      // lo usa toques.js
// interruptores de avisos (se guardan en el teléfono y, para las notificaciones con la app cerrada, en OneSignal)
const TIPOS_AV = [
  ["senal", "🔔 Señales (entra ahora y en 1 min)"],
  ["prepara", "🚨 Prepárate: se acerca una señal (alarma)"],
  ["h15", "⏰ Horarios: aviso 15 min antes"],
  ["h5", "⏳ Horarios: aviso 5 min antes"],
  ["ganada", "🏆 Operaciones ganadas (miembros)"],
  ["perdida", "❌ Operaciones perdidas (miembros)"],
  ["cripto", "🌙 Cripto 24/7 (en prueba)"],
];
const quiere = t => localStorage.getItem("av_" + t) !== "0";
function sincronizarEtiquetas() {   // la app cerrada recibe solo los tipos encendidos
  if (!window.OneSignal) return;
  try {
    const poner = {}, quitar = [];
    for (const [t] of TIPOS_AV) quiere(t) ? quitar.push("no_" + t) : (poner["no_" + t] = "1");
    if (localStorage.getItem("miembro") === "1") poner.miembro = "1";
    if (window.Cuenta && window.Cuenta.yo) window.Cuenta.yo.es_admin ? (poner.admin = "1") : quitar.push("admin");   // avisos de "alguien pide entrar"
    if (window.Cuenta && window.Cuenta.yo) poner.acceso = String(Cuenta.yo.prueba_hasta ? Math.floor(Date.parse(Cuenta.yo.prueba_hasta) / 1000) : 4102444800);   // hasta cuándo recibe avisos
    if (Object.keys(poner).length) OneSignal.User.addTags(poner);
    if (quitar.length) OneSignal.User.removeTags(quitar);
  } catch (x) {}
}
if (window.Cuenta && window.Cuenta.lista) window.Cuenta.lista.then(sincronizarEtiquetas);
window.marcarMiembro = () => { localStorage.setItem("miembro", "1"); sincronizarEtiquetas(); };

// ---------- sonidos (WebAudio, sin archivos): marimba para señales, campanitas agudas para ganadas ----------
function voz(f, t0, dur, vol, tipo = "metal", dest) {
  // "metal" = trompeta (sierra + cuadrada con filtro que se abre); "campana" = seno brillante
  const g = audio.createGain(); g.connect(dest);
  g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(vol, t0 + 0.03);
  g.gain.setValueAtTime(vol, t0 + Math.max(0.04, dur - 0.08)); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur + 0.25);
  const ondas = tipo === "metal" ? [["sawtooth", 0], ["square", 4], ["sawtooth", -5]] : [["sine", 0], ["triangle", 1200]];
  let salida = g;
  if (tipo === "metal") {
    const fil = audio.createBiquadFilter(); fil.type = "lowpass"; fil.Q.value = 2;
    fil.frequency.setValueAtTime(600, t0); fil.frequency.exponentialRampToValueAtTime(4200, t0 + 0.08); fil.frequency.exponentialRampToValueAtTime(1800, t0 + dur);
    fil.connect(g); salida = fil;
  }
  for (const [onda, det] of ondas) {
    const o = audio.createOscillator(); o.type = onda;
    if (tipo === "metal") { o.frequency.value = f; o.detune.value = det; }
    else o.frequency.value = det ? f * 2 : f;
    o.connect(salida); o.start(t0); o.stop(t0 + dur + 0.3);
  }
}
function marimba(f, t0, vol, dest) {   // golpe de madera: seno + armónico 4x que se apaga rápido
  for (const [mult, v, dur] of [[1, vol, 0.55], [4, vol * 0.18, 0.08], [2.01, vol * 0.12, 0.2]]) {
    const o = audio.createOscillator(), g = audio.createGain(); o.type = "sine"; o.frequency.value = f * mult;
    g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(v, t0 + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g).connect(dest); o.start(t0); o.stop(t0 + dur + 0.05);
  }
}
function campanita(f, t0, vol, dest, largo = 1) {   // campana aguda: parciales inarmónicos con cola larga
  for (const [mult, v] of [[1, 1], [2.76, 0.35], [5.4, 0.15]]) {
    const o = audio.createOscillator(), g = audio.createGain(); o.type = "sine"; o.frequency.value = f * mult;
    const dur = (0.9 / mult + 0.25) * largo;
    g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(vol * v, t0 + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g).connect(dest); o.start(t0); o.stop(t0 + dur + 0.05);
  }
}
function timbal(t0, dest) {
  const o = audio.createOscillator(), g = audio.createGain(); o.type = "sine";
  o.frequency.setValueAtTime(140, t0); o.frequency.exponentialRampToValueAtTime(55, t0 + 0.4);
  g.gain.setValueAtTime(0.9, t0); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.6);
  o.connect(g).connect(dest); o.start(t0); o.stop(t0 + 0.65);
}
const N = {G3: 196, C4: 262, E4: 330, G4: 392, A4: 440, C5: 523, D5: 587, E5: 659, G5: 784, C6: 1047, E6: 1319, G6: 1568};
function sonar(tipo = "senal") {
  if (!sonido) return;
  if (window.Toques) Toques.callar();
  try {
    ctxAudio();
    const comp = audio.createDynamicsCompressor(); comp.connect(audio.destination);
    const t = audio.currentTime + 0.03;
    if (tipo === "ganada") {          // ganada: campanitas agudas y brillantes que suben, con brillo final
      [N.C6, N.E6, N.G6, N.C6 * 2, N.E6 * 2].forEach((f, i) => campanita(f, t + i * 0.085, 0.22, comp));
      [N.G6, N.C6 * 2, N.E6 * 2].forEach((f, i) => campanita(f, t + 0.5 + i * 0.02, 0.16, comp, 1.6));
      for (let i = 0; i < 6; i++) campanita(2600 + Math.random() * 1600, t + 0.55 + i * 0.07, 0.05, comp, 0.4);
    } else if (tipo === "perdida") {  // suave, sin drama
      marimba(N.A4, t, 0.3, comp); marimba(N.E4, t + 0.3, 0.3, comp);
    } else if (tipo === "cerca") {    // 🚨 prepárate: tres notas que suben, dos veces (urgente pero distinto de la señal)
      for (let v = 0; v < 2; v++) [N.E5, N.A4 * 2, N.E6].forEach((f, i) => marimba(f, t + v * 0.7 + i * 0.13, 0.5, comp));
    } else if (tipo === "previo") {   // aviso previo: dos notas de marimba
      marimba(N.G5, t, 0.35, comp); marimba(N.C6, t + 0.2, 0.35, comp);
    } else {                          // señal: melodía cálida de marimba (do-mi-sol-la-sol), se repite
      const veces = tipo === "prueba" ? 1 : 2;
      for (let v = 0; v < veces; v++) {
        const t0 = t + v * 1.4;
        [[N.C5, 0], [N.E5, 0.14], [N.G5, 0.28], [N.A4 * 2, 0.42], [N.G5, 0.62]].forEach(([f, d]) => marimba(f, t0 + d, 0.5, comp));
        marimba(N.C4, t0, 0.35, comp); marimba(N.G3 * 2, t0 + 0.62, 0.3, comp);
      }
    }
  } catch (x) {}
  try {
    if (navigator.vibrate) navigator.vibrate(tipo === "perdida" ? [200] : tipo === "cerca" || tipo === "previo" ? [300, 120, 300]
      : tipo === "ganada" ? [100, 60, 100, 60, 400] : [500, 150, 500, 150, 500]);
  } catch (x) {}
}
q("btnSonido").onclick = () => { sonido = !sonido; localStorage.setItem("sonido", sonido ? "1" : "0"); pintarSonido(); pintarEstadoAvisos(); if (sonido) sonar("prueba"); };
document.addEventListener("pointerdown", () => { if (sonido && !audio) { try { audio = new (window.AudioContext || window.webkitAudioContext)(); } catch (x) {} } }, {once: true});
pintarSonido();

// ---------- alarma a pantalla completa + número en el ícono + título que parpadea ----------
function alarma(titulo, texto, ruta, tipo = "aviso") {
  if (window.Guia && window.Guia.activa()) return;      // no interrumpir el recorrido de bienvenida
  sonar(tipo);
  const a = q("alarma");
  a.className = "alarma on " + ({cerca: "amarilla", previo: "amarilla", ganada: "oro", perdida: "roja"}[tipo] || "verde");
  a.querySelector(".al-ico").textContent = {ganada: "🏆", perdida: "📉", cerca: "🚨", previo: "⏰"}[tipo] || "🔔";
  a.querySelector(".al-t").textContent = titulo;
  a.querySelector(".al-x").textContent = texto || "";
  q("alVer").textContent = ruta === "eficiencia" ? "Ver registro" : "Ver señal"; q("alVer").hidden = !ruta;
  q("alVer").onclick = () => { a.className = "alarma"; if (ruta) ir(ruta); };
  q("alCerrar").onclick = () => { a.className = "alarma"; };
  if (document.hidden) parpadearTitulo(titulo);
}
let tituloBase = document.title, tituloTimer = null;
function parpadearTitulo(t) {
  clearInterval(tituloTimer); let on = false;
  tituloTimer = setInterval(() => { on = !on; document.title = on ? "🔔 " + t : tituloBase; }, 900);
}
document.addEventListener("visibilitychange", () => { if (!document.hidden) { clearInterval(tituloTimer); document.title = tituloBase; } });
function ponerInsignia(n) {
  try {
    if (n > 0 && navigator.setAppBadge) navigator.setAppBadge(n);
    else if (navigator.clearAppBadge) navigator.clearAppBadge();
  } catch (x) {}
}

// ---------- aviso flotante + notificación del sistema ----------
let toastTimer = null;
function toast(texto, ruta, ms = 7000) {
  const t = q("toast");
  t.innerHTML = texto; t.classList.add("on");
  t.onclick = () => { t.classList.remove("on"); if (ruta) ir(ruta); };
  clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("on"), ms);
}
window.toast = t => toast(t, null, 3500);              // lo usan cuenta.js, perfil.js y muro.js (solo con textos fijos)
async function notificar(titulo, cuerpo, ruta, etiqueta) {
  if (!("Notification" in window) || Notification.permission !== "granted") return;
  if (window.OneSignal) return;   // con OneSignal las notificaciones llegan del servidor (no repetir)
  try {
    const reg = await navigator.serviceWorker.ready;
    reg.showNotification(titulo, {body: cuerpo, icon: "ninja-192.png", badge: "ninja-insignia-96.png", tag: etiqueta,
      renotify: true, requireInteraction: true, data: {url: location.pathname + "#" + (ruta || "inicio")}, vibrate: [500, 150, 500, 150, 500]});
  } catch (x) {}
}

// ---------- datos ----------
// Con cuentas encendidas los datos salen de la copia privada, después de entrar. No hay copia pública.
async function bajar(archivo) {           // solo con cuenta: ya no hay copia pública
  if (!window.Cuenta) throw new Error("sin_cuenta");
  await window.Cuenta.lista;
  return structuredClone(await window.Cuenta.leer(archivo));
}
async function cargar() {
  try {
    E = await bajar("estado.json");
    localStorage.setItem("estado", JSON.stringify(E));
  } catch (x) {
    if (!E) { try { E = JSON.parse(localStorage.getItem("estado") || "null"); } catch (y) {} }
  }
  if (E) { avisarNuevas(); pintar(); anMercados(); }
  else q("estadoTop").innerHTML = '<span class="punto"></span>el bot está preparando los datos…';
}
async function cargarDesc() {
  try { desc = await bajar("descubrimientos.json"); } catch (x) {}
}

// alertas nuevas (señal o "se acerca") → sonido + aviso
function avisarNuevas() {
  for (const a of E.alertas) {
    if (vistas.has(a.id) || oculto(a.mercado)) continue;
    vistas.add(a.id);
    if (a.hasta && T(a.hasta) < Date.now()) continue;   // ya venció: no despertar a nadie
    if (a.bloqueo || !PROBADAS.includes(a.estrategia) || !quiere(a.tipo === "cerca" ? "prepara" : "senal")) continue;
    const e = estrategia(a.estrategia), r = "senal/" + encodeURIComponent(a.id);
    if (a.tipo === "cerca") {
      const tit = `🚨 Prepárate: ${a.mercado} · ${e.icono} ${e.nombre}`;
      const cuerpo = `Por qué: ${a.texto || ""} Gatillo: ${flecha(a.dir)} ${a.min} min SOLO si ${a.regla || "se confirma"}. Si no pasa, no entres: se cancela. ${Math.round(a.pct)}% en casos parecidos. Abre Exnova ya.`;
      alarma(tit, cuerpo, r, "cerca"); notificar(tit, cuerpo, r, a.id);
    } else {
      const txt = `🔔 Ahora: ${a.mercado} ${flecha(a.dir)} ${a.min} min · ${Math.round(a.pct)}%`;
      if (sigo() === a.estrategia + "|" + a.mercado) alarmaFuerte(`${a.mercado} ${flecha(a.dir)} ${a.min} min`, a.texto || "Entra ya.", r);
      else alarma(txt, a.texto || "Vale solo unos minutos.", r, "senal");
      notificar(txt, a.texto, r, a.id);
    }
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
    if (sonidoImp) { sonar("aviso"); toast("🔔 Te aviso con sonido cuando salga una señal probada (con la app abierta)."); cargarImp(); }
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
  const al = E.alertas.filter(a => (!a.hasta || T(a.hasta) > ahora - 60000) && !oculto(a.mercado) && !a.bloqueo);
  const hor = E.proximas.filter(p => T(p.entrada) > ahora - 60000 && !oculto(p.mercado) && !p.exnova_cerrado && !p.bloqueo);
  al.bloqueadas = E.alertas.filter(a => a.bloqueo && (!a.hasta || T(a.hasta) > ahora - 60000) && !oculto(a.mercado));
  hor.bloqueadas = E.proximas.filter(p => p.bloqueo && T(p.entrada) > ahora - 60000 && !oculto(p.mercado) && !p.exnova_cerrado);
  hor.cerradas = E.proximas.filter(p => T(p.entrada) > ahora - 60000 && p.exnova_cerrado);
  return {al, hor};
}
function buscar(id) {
  if (!E) return null;
  return E.alertas.find(a => a.id === id) || E.proximas.find(p => p.id === id) || (E.recientes || []).find(p => p.id === id) || null;
}

// ---------- 🎲 tengo ganas de operar: SOLO estrategias que superaron 54% en meses nuevos ----------
// (los gatillos de piso/techo y saltos a 15 min se quitaron el 18 dic: ganaron 43% en vivo, 178 casos)
const PROBADAS = ["gig", "r30", "reb", "hor"];     // orden de prioridad
async function cargarImp() { pintarImpulso(); }
function impLecturas() {
  if (!E) return [];
  const ahora = Date.now();
  const al = E.alertas.filter(a => PROBADAS.includes(a.estrategia) && !a.bloqueo && (!a.hasta || T(a.hasta) > ahora) && !oculto(a.mercado))
    .sort((x, y) => (x.tipo === "senal" ? 0 : 1) - (y.tipo === "senal" ? 0 : 1) || PROBADAS.indexOf(x.estrategia) - PROBADAS.indexOf(y.estrategia));
  const hor = E.proximas.filter(p => T(p.entrada) > ahora - 30000 && T(p.entrada) < ahora + 3 * 3600000 && !p.exnova_cerrado && !p.bloqueo && !oculto(p.mercado));
  const vistos = new Set(), out = [];
  for (const o of [...al, ...hor]) {          // un solo aviso por mercado
    if (vistos.has(o.mercado)) continue;
    vistos.add(o.mercado); out.push(o);
  }
  return out;
}
let sonidoImp = localStorage.getItem("sonidoImp") === "1";
const vistosImp = new Set(JSON.parse(localStorage.getItem("vistosImp") || "[]"));
function avisarImp() {
  for (const o of impLecturas()) {
    if (vistosImp.has(o.id) || o.tipo === "cerca" || o.entrada) continue;   // los horarios ya tienen sus recordatorios
    vistosImp.add(o.id);
    if (sonidoImp) { sonar("aviso"); toast(`🎲 ${estrategia(o.estrategia).icono} ${o.mercado} ${flecha(o.dir)} ${o.min} min · ${Math.round(o.pct)}%`, "senal/" + encodeURIComponent(o.id)); }
  }
  localStorage.setItem("vistosImp", JSON.stringify([...vistosImp].slice(-300)));
}
function textoAviso() {
  const filas = PROBADAS.map(id => {
    const e = estrategia(id), v = statsVivo(id), est = e.estudio || {};
    const vivo = v && v.n ? ` · en vivo <b class="${v.pct >= 54.1 ? "sube" : "baja"}">${v.pct.toFixed(0)}%</b> (${v.g}/${v.n})` : "";
    return `<div>${e.icono} ${esc(e.nombre || id)}: estudio <b>${est.acierto != null ? Math.round(est.acierto) + "%" : "—"}</b>${est.casos ? ` en ${est.casos} casos` : ""}${vivo}</div>`;
  }).join("");
  return {col: "a", html: `⚠️ <b>Solo muestro estrategias que superaron 54% en meses que no se usaron para elegirlas.</b>
    Aun así pueden perder varias seguidas: ninguna gana siempre.<div style="margin:8px 0">${filas}</div>
    ${typeof ops !== "undefined" && ops.length ? "" : "<div class='sub' style='margin:0 0 6px'>Para ver el % en vivo, entra a 📊 Eficiencia con el código de miembros.</div>"}
    Para no perder necesitas <b>54,1%</b> (pago 85%). Mejor en <b>cuenta demo</b> y nunca más del 1% de tu saldo. No es consejo financiero.`};
}
function pintarImpulso() {
  if (!q("avisoImp")) return;
  if (!E) { q("avisoImp").textContent = "Cargando…"; q("listaImp").innerHTML = ""; return; }
  const a = textoAviso();
  q("avisoImp").className = "aviso-imp";
  q("avisoImp").innerHTML = a.html;
  q("nImp").textContent = "probadas";
  const ahora = Date.now(), L = impLecturas();
  const ya = L.find(o => o.tipo === "senal"), cer = L.find(o => o.tipo === "cerca"), hor = L.find(o => o.entrada);
  let caja;
  if (ya) caja = `🔔 ${estrategia(ya.estrategia).icono} ${esc(ya.mercado)} <span class="dir-${ya.dir === "CALL" ? "call" : "put"}">${flecha(ya.dir)}</span> ${ya.min} min · TIENES PARA ENTRAR
      <div class="grande" data-t="${T(ya.hasta)}" data-ya="ventana cerrada: ya no">—</div>hasta que cierre la próxima vela de 5 min`;
  else if (hor && T(hor.entrada) - ahora < 3600000) caja = `⏰ ${esc(hor.mercado)} <span class="dir-${hor.dir === "CALL" ? "call" : "put"}">${flecha(hor.dir)}</span> ${hor.min} min · ENTRA EN
      <div class="grande" data-t="${T(hor.entrada)}" data-ya="¡ENTRA AHORA!">—</div>a las <b>${hora(T(hor.entrada))}</b> · vence <b>${hora(T(hor.vence))}</b>`;
  else if (cer) caja = `⏳ SE ACERCA · ${estrategia(cer.estrategia).icono} ${esc(cer.mercado)}<div class="grande" data-t="${T(cer.hasta)}">—</div>Solo si ${esc(cer.regla || "se confirma")}`;
  else {
    const sig = hor ? T(hor.entrada) : Math.ceil((ahora + 1000) / 300000) * 300000 + 120000;
    caja = `👀 ESPERANDO UNA SEÑAL PROBADA · ${hor ? "próximo horario en" : "próxima revisión en"}<div class="grande" data-t="${sig}" data-ya="en cualquier momento">—</div>
      ${E && !E.mercado_abierto ? "El mercado real está cerrado." : "⚡ 🧲 🔄 salen sobre todo de 7 a 11 a. m. (Bogotá). Mejor esperar que inventar entradas."}`;
  }
  q("relojImp").innerHTML = caja;
  q("relojImp").dataset.urge = hor ? T(hor.entrada) : "";
  q("sonImp").textContent = sonidoImp ? "🔔 Sonido de avisos: activado" : "🔕 Avisarme con sonido (con la app abierta)";
  q("listaImp").innerHTML = L.length ? L.map(o => lineaItem(o, !o.entrada) +
      `<button class="mini derecha" data-noesta="${esc(o.mercado)}">🚫 ${esc(o.mercado)} no está en Exnova</button>`).join("")
    : `<div class="vacio">${E && !E.mercado_abierto ? "Fin de semana: el mercado real está cerrado." : "Ninguna señal probada ahora ni horarios en las próximas 3 horas."}</div>`;
  q("recImp").innerHTML = "";
  avisarImp();
  tic();
}


// ---------- 📈 prueba de una operación: el gráfico de lo que pasó (entrada, color y cierre) ----------
window.verOperacion = function (o) {
  const curso = o.resultado === "curso", ahoraT = Date.now();
  const gano = curso ? (o.dir === "CALL" ? o.ps > o.pe : o.ps < o.pe) : o.resultado === "gano";
  const col = gano ? "#16c784" : "#ea3943", fmt = o.fmt || (v => nf(v));
  const te = T(o.entrada), tv = T(o.vence), tf = curso ? Math.max(te, Math.min(ahoraT, tv)) : tv;
  const flechaTit = `${esc(o.mercado)} <span class="dir-${o.dir === "CALL" ? "call" : "put"}">${flecha(o.dir)}</span> ${o.min} min`;
  q("poTit").innerHTML = curso ? `⏳ En curso · <span style="color:${col}">${gano ? "va ganando" : "va perdiendo"}</span> · ${flechaTit}`
                               : `${gano ? "✅ Ganada" : "❌ Perdida"} · ${flechaTit}`;
  const porque = o.porque ? `<div class="po-porque">💡 <b>Por qué se dio:</b> ${md(o.porque)}</div>` : "";
  const boton = o.senal ? `<button class="btn-linea" style="margin-top:8px" data-po-senal="${esc(o.senal)}">💡 Ver la señal completa</button>` : "";
  q("poTxt").innerHTML = (curso
    ? `${o.grupo ? esc(o.grupo) + " · " : ""}Entró ${dia(te)} a las <b>${hora(te)}</b> en <b>${fmt(o.pe)}</b>. Ahora está en <b>${fmt(o.ps)}</b>
       (${o.dir === "CALL" ? "⬆️ CALL: necesita terminar arriba" : "⬇️ PUT: necesita terminar abajo"} de la línea dorada).
       Vence a las <b>${hora(tv)}</b> · faltan <b data-t="${tv}" data-ya="terminando…">—</b>. ${o.velasNota || "El gráfico se actualiza solo mientras está abierto."}`
    : `${o.grupo ? esc(o.grupo) + " · " : ""}Entró ${dia(te)} a las <b>${hora(te)}</b> en <b>${fmt(o.pe)}</b> y cerró a las <b>${hora(tv)}</b> en <b>${fmt(o.ps)}</b>:
    el precio ${o.ps > o.pe ? "subió" : o.ps < o.pe ? "bajó" : "quedó igual"}${o.ps === o.pe ? " (empate = pérdida)" : ""}, y la señal era ${o.dir === "CALL" ? "⬆️ CALL (que suba)" : "⬇️ PUT (que baje)"}.
    ${o.velas && o.velas.length ? "Velas de 5 min reales de ese momento." : "Las velas de esta operación todavía no están guardadas: se ven solo la entrada y el cierre."}`) + Mentor.tarjeta(curso ? "enCurso" : gano ? "gano" : "perdio") + porque + boton;
  const bs = q("poTxt").querySelector("[data-po-senal]");
  if (bs) bs.onclick = () => { cerrarOp(); ir("senal/" + encodeURIComponent(bs.dataset.poSenal)); };
  q("pruebaOp").classList.add("on");
  const cv = q("poLienzo"), dpr = window.devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight;
  cv.width = W * dpr; cv.height = H * dpr;
  const c = cv.getContext("2d"); c.scale(dpr, dpr); c.clearRect(0, 0, W, H);
  const v = (o.velas || []).map(x => ({t: x[0] * 60000, o: x[1], h: x[2], l: x[3], c: x[4]}));
  const t0 = v.length ? Math.min(v[0].t, te - 15 * 60000) : te - 15 * 60000;
  const t1 = Math.max(v.length ? v[v.length - 1].t + 300000 : 0, curso ? tv + 5 * 60000 : 0, v.length ? 0 : tv + 5 * 60000);
  let lo = Math.min(o.pe, o.ps, ...v.map(x => x.l)), hi = Math.max(o.pe, o.ps, ...v.map(x => x.h));
  const pad = (hi - lo) * 0.15 || Math.abs(o.pe) * 0.0005; lo -= pad; hi += pad;
  const L = 8, R = 66, A = 14, B = 34;
  const X = t => L + (t - t0) / (t1 - t0) * (W - L - R), Y = p => A + (hi - p) / (hi - lo) * (H - A - B);
  c.fillStyle = col + "26"; c.fillRect(X(te), A, X(tf) - X(te), H - A - B);   // la operación, del color del resultado (o de cómo va)
  if (curso) { c.setLineDash([3, 4]); c.strokeStyle = "#f5d77a88"; c.lineWidth = 1; c.strokeRect(X(te), A, X(tv) - X(te), H - A - B); c.setLineDash([]); }
  c.font = "11px system-ui"; c.fillStyle = "#9fb0cf";
  for (let k = 0; k <= 3; k++) { const p = lo + (hi - lo) * k / 3; c.fillText(fmt(p), W - R + 4, Y(p) + 4); }
  const ancho = Math.max(3, (X(t0 + 300000) - X(t0)) * 0.65);
  for (const x of v) {   // velas: verde si subió, roja si bajó
    const cx = X(x.t + 150000), s = x.c >= x.o;
    c.strokeStyle = c.fillStyle = s ? "#16c784" : "#ea3943"; c.lineWidth = 1;
    c.beginPath(); c.moveTo(cx, Y(x.h)); c.lineTo(cx, Y(x.l)); c.stroke();
    c.fillRect(cx - ancho / 2, Y(Math.max(x.o, x.c)), ancho, Math.max(1.5, Math.abs(Y(x.o) - Y(x.c))));
  }
  c.setLineDash([6, 4]); c.strokeStyle = "#f5d77a"; c.lineWidth = 1.5;   // precio de entrada
  c.beginPath(); c.moveTo(X(te), Y(o.pe)); c.lineTo(X(tv), Y(o.pe)); c.stroke(); c.setLineDash([]);
  if (curso) { c.fillStyle = "#f5d77a"; c.font = "bold 10px system-ui"; c.fillText("Vence", Math.min(X(tv) + 3, W - R - 30), A + 10); c.font = "11px system-ui"; }
  c.strokeStyle = "#f8fafc55"; c.lineWidth = 1;
  [te, tv].forEach(t => { c.beginPath(); c.moveTo(X(t), A); c.lineTo(X(t), H - B); c.stroke(); });
  c.strokeStyle = col; c.lineWidth = 3; c.beginPath(); c.moveTo(X(te), Y(o.pe)); c.lineTo(X(tf), Y(o.ps)); c.stroke();
  const punto = (t, p, f) => { c.fillStyle = f; c.beginPath(); c.arc(X(t), Y(p), 6, 0, 7); c.fill(); c.strokeStyle = "#0a1630"; c.lineWidth = 2; c.stroke(); };
  punto(te, o.pe, "#f5d77a"); punto(tf, o.ps, col);
  const sube = o.dir === "CALL", ax = X(te) - 14, ay = Y(o.pe);   // flecha de la dirección
  c.fillStyle = sube ? "#16c784" : "#ea3943"; c.beginPath();
  c.moveTo(ax, ay + (sube ? -22 : 22)); c.lineTo(ax - 7, ay + (sube ? -10 : 10)); c.lineTo(ax + 7, ay + (sube ? -10 : 10)); c.closePath(); c.fill();
  c.fillStyle = "#f8fafc"; c.font = "bold 11px system-ui";
  const te_ = "▲ Entrada " + hora(te), tc = curso ? `▲ Ahora · vence ${hora(tv)}` : "▲ Cierre " + hora(tv);   // en dos renglones: no se pisan
  c.fillStyle = "#f5d77a"; c.fillText(te_, Math.min(Math.max(2, X(te) - 6), W - c.measureText(te_).width - 2), H - 20);
  c.fillStyle = col; c.fillText(tc, Math.min(Math.max(2, X(tf) - 6), W - c.measureText(tc).width - 2), H - 5);
  tic();
};
function cerrarOp() { q("pruebaOp").classList.remove("on"); tradeAbierto = null; }
q("poCerrar").onclick = cerrarOp;
q("pruebaOp").onclick = ev => { if (ev.target === q("pruebaOp")) cerrarOp(); };

// ---------- 💹 Trades: lo que está corriendo ahora (forex, oro y cripto) y lo que terminó, con su gráfico ----------
let tradeAbierto = null;
const esMiembro = () => localStorage.getItem("miembro") === "1";
const aMin = vs => (vs || []).map(x => [typeof x[0] === "number" ? x[0] : Math.floor(T(x[0]) / 60000), x[1], x[2], x[3], x[4]]);
function listaTrades() {
  const out = [], ahora = Date.now();
  for (const t of (E && E.trades) || []) {
    const e = estrategia(t.estrategia), m = merc(t.mercado) || {};
    out.push({...t, modo: `${e.icono} ${e.nombre}`, ahora: m.precio, fmt: v => fmtP(v, t.mercado), velas: () => aMin(m.velas),
      nota: "Precio del bot (puede ir hasta 5 min atrás de Exnova)."});
  }
  if (C) {
    const vistos = new Set();
    for (const o of [...(C.activas || []), ...((C.registro || {}).ultimas || [])]) {
      if (vistos.has(o.id)) continue; vistos.add(o.id);
      const te = T(o.vela); if (te < ahora - 8 * 3600000 || te > ahora) continue;
      const mon = (C.monedas || []).find(x => x.nombre === o.moneda) || {};
      out.push({id: o.id, estrategia: "cri", grupo: "🌙 Rebote cripto", modo: "🌙 Rebote cripto", mercado: o.moneda, dir: o.dir, min: 10,
        entrada: o.vela, vence: o.vence || new Date(te + 600000).toISOString(), pe: o.entrada, ps: o.salida ?? null, resultado: o.resultado,
        publico: true, ahora: mon.precio, fmt: nf, guardadas: o.velas, velas: () => aMin(mon.velas), nota: "Precio en vivo de Binance, cada 20 s."});
    }
  }
  return out.sort((a, b) => T(b.entrada) - T(a.entrada));
}
const resTrade = t => t.resultado || (t.ps == null ? null : (t.dir === "CALL" ? t.ps > t.pe : t.ps < t.pe) ? "gano" : "perdio");
function porQueTrade(t) {
  if (t.estrategia === "cri") return `${t.mercado} cerró una vela de 5 min ${t.dir === "PUT" ? "por encima del techo" : "por debajo del piso"} de las últimas 5 horas. `
    + `Después de eso el precio suele regresar: ${C && C.estudio ? Math.round(C.estudio.prueba) + "% en datos que no se usaron para elegir la regla" : "en prueba"}. Vencimiento 10 min. 🧪 En prueba.`;
  const s = t.senal && buscar(t.senal);
  if (s) return [s.texto, ...(Array.isArray(s.por_que) ? s.por_que.slice(0, 2) : [s.por_que])].filter(Boolean).join(" ");
  const e = estrategia(t.estrategia);
  return [e.que_es, e.como].filter(Boolean).join(" ");
}
function verTrade(t) {
  if (!t) return;
  const ahora = Date.now(), curso = T(t.vence) > ahora, te = T(t.entrada), tv = T(t.vence);
  const res = curso ? "curso" : resTrade(t);
  if (!curso && !res) { toast("Todavía no llega la vela del cierre. Vuelve en unos minutos."); return; }
  if (!curso && !t.publico && !esMiembro()) { toast("🔒 El resultado es solo para miembros: entra a 📊 Eficiencia con tu código."); return; }
  const velas = (!curso && t.guardadas && t.guardadas.length ? t.guardadas : t.velas())
    .filter(x => x[0] * 60000 >= te - 35 * 60000 && x[0] * 60000 <= Math.max(tv, ahora) + 10 * 60000);
  tradeAbierto = t.id;
  window.verOperacion({mercado: t.mercado, dir: t.dir, min: t.min, grupo: t.modo, entrada: t.entrada, vence: t.vence, pe: t.pe,
    ps: curso ? (t.ahora ?? t.pe) : t.ps, resultado: res, velas, fmt: t.fmt, porque: porQueTrade(t),
    senal: t.senal && buscar(t.senal) ? t.senal : null, velasNota: t.nota});
}
window.verTrade = verTrade;
setInterval(() => {   // el gráfico abierto de un trade en curso se mueve solo
  if (!tradeAbierto || !q("pruebaOp").classList.contains("on")) return;
  const t = listaTrades().find(x => x.id === tradeAbierto);
  if (t && T(t.vence) > Date.now() - 15000) verTrade(t);
}, 5000);
function pintarTrades() {
  const L = listaTrades(), ahora = Date.now();
  const cur = L.filter(t => T(t.vence) > ahora), fin = L.filter(t => T(t.vence) <= ahora);
  const nT = q("nTrades"); if (nT) nT.textContent = cur.length ? cur.length + " en curso" : "0";
  const tT = q("tabTrades"); if (tT) { tT.textContent = cur.length; tT.hidden = !cur.length; }
  const el = q("tradesCuerpo"); if (!el || q("p-trades").hidden) return;
  window._trades = L;
  const fila = t => {
    const i = L.indexOf(t), curso = T(t.vence) > ahora, res = curso ? null : resTrade(t);
    const va = t.ahora == null || t.pe == null ? null : t.dir === "CALL" ? t.ahora > t.pe : t.ahora < t.pe;
    const estado = curso ? (va == null ? "⏳ en curso" : va ? "🟢 va ganando" : "🔴 va perdiendo") : res === "gano" ? "✅ ganada" : res ? "❌ perdida" : "⏳ esperando el cierre";
    const precios = curso ? `entrada ${t.fmt(t.pe)} · ahora ${t.fmt(t.ahora)}` : `entrada ${t.fmt(t.pe)}${t.ps != null ? " → cierre " + t.fmt(t.ps) : ""}`;
    return `<button class="item ${curso ? (va ? "i-call" : va === false ? "i-put" : "") : res === "gano" ? "i-call" : res ? "i-put" : "gris"}" data-trade="${i}">
      <div class="izq"><div class="t1"><span class="modo-tag">${esc(t.modo)}</span> ${esc(t.mercado)} <span class="dir-${t.dir === "CALL" ? "call" : "put"}">${flecha(t.dir)}</span> ${t.min} min</div>
      <div class="t2">${estado} · entró ${hora(T(t.entrada))} · ${precios}</div></div>
      <div class="der">${curso ? `<b data-t="${T(t.vence)}" data-ya="cerrando…">—</b><small>para vencer</small>` : `<b>${hora(T(t.vence))}</b><small>📈 ver</small>`}</div></button>`;
  };
  const finPub = fin.filter(t => t.publico || esMiembro()), ocultos = fin.length - finPub.length;
  el.innerHTML = `<div class="seccion">⏳ En curso ahora (${cur.length})</div>
    <div class="lista">${cur.map(fila).join("") || `<div class="vacio">Ninguna operación corriendo ahora. Cuando entre una señal aparece aquí con su gráfico en vivo.</div>`}</div>
    <div class="seccion">✔️ Terminadas · últimas 8 h</div>
    <div class="lista">${finPub.map(fila).join("") || (ocultos ? "" : `<div class="vacio">Ninguna en las últimas 8 horas.</div>`)}</div>
    ${ocultos ? `<div class="caja" style="text-align:center">🔒 <b>${ocultos} de forex y oro</b>: el resultado es solo para miembros.<br>
      <button class="btn-oro" style="margin-top:8px" data-ir="eficiencia">Entrar con el código</button></div>` : ""}
    <p class="nota">Toca una operación para ver el gráfico: dónde entró (punto dorado), hacia dónde debía ir, dónde vence y dónde terminó. Son las señales del bot en papel, no órdenes reales. Solo análisis educativo.</p>`;
  el.querySelectorAll("[data-trade]").forEach(b => b.onclick = () => verTrade(L[+b.dataset.trade]));
  tic();
}
let tradePendiente = null;
function abrirTradePendiente() {   // #trades/<id> (desde un aviso): abre el gráfico de ese trade cuando ya hay datos
  if (!tradePendiente) return;
  const t = listaTrades().find(x => x.id === tradePendiente);
  if (t) { tradePendiente = null; verTrade(t); }
  else if (E && C) { tradePendiente = null; toast("Ese trade ya no está en las últimas 8 h. Míralo en 📊 Eficiencia."); }
}

// ---------- 🔔 "Avísame con alarma fuerte": la persona sigue un "prepárate" concreto ----------
// Etiquetas en OneSignal: sigo = "estrategia|mercado", sigo_t = hora (s). El bot manda a quien la tenga un
// aviso aparte "¡SE ACTIVÓ!" cuando sale el gatillo (vale 1 h). Cuántos lo reciben = cuántos lo pidieron.
const SIGUE_MS = 3600 * 1000;
const sigo = () => { try { const s = JSON.parse(localStorage.getItem("sigo") || "null"); return s && Date.now() - s.t < SIGUE_MS ? s.k : null; } catch (x) { return null; } };
function botonSeguir(k) {
  const ya = sigo() === k;
  return `<button class="${ya ? "btn-linea" : "btn-oro"} seguir" data-seguir="${esc(k)}" style="width:100%;margin:8px 0">${ya
    ? "✅ Listo: te aviso con alarma fuerte cuando se active" : "🔔 ¿Te aviso con alarma fuerte cuando se active?"}</button>`;
}
document.addEventListener("click", ev => {
  const b = ev.target.closest("[data-seguir]"); if (!b) return;
  ev.preventDefault();
  const k = b.dataset.seguir;
  localStorage.setItem("sigo", JSON.stringify({k, t: Date.now()}));
  try { if (window.OneSignal) OneSignal.User.addTags({sigo: k, sigo_t: String(Math.floor(Date.now() / 1000))}); } catch (x) {}
  if (!sonido) { sonido = true; localStorage.setItem("sonido", "1"); pintarSonido(); }
  sonar("cerca");
  b.outerHTML = botonSeguir(k);
  toast("✅ Te aviso con alarma fuerte si se activa (por 1 hora). Deja el volumen arriba.", null);
});
function alarmaFuerte(tit, cuerpo, r) {   // la que pidió la persona: suena 3 veces
  alarma("🚨 ¡SE ACTIVÓ! " + tit, "Me pediste que te avisara. " + cuerpo, r, "senal");
  setTimeout(() => sonar("senal"), 3000); setTimeout(() => sonar("senal"), 6000);
}

// ---------- 🌙 Fuera de horario: cripto real 24/7 (en prueba) ----------
let C = null;
const nf = x => Number(x).toLocaleString("es-CO", {maximumFractionDigits: 2});
const vistasC = new Set(JSON.parse(localStorage.getItem("vistasCripto") || "[]"));
// El archivo del bot (registro, estudio) puede llegar hasta 5 min tarde por la caché de GitHub; por eso la app
// lee el precio en vivo directo de Binance cada 20 s y aplica la misma regla (techo/piso de 60 velas de 5 min cerradas).
let ultArchivo = 0;
const SIMB = {Bitcoin: ["BTCUSDT", "BTC-USD", 1], Ethereum: ["ETHUSDT", "ETH-USD", 2]};
async function velasVivo(nombre) {
  const [b, cb] = SIMB[nombre];
  try {
    const r = await fetch(`https://data-api.binance.vision/api/v3/klines?symbol=${b}&interval=5m&limit=80`, {cache: "no-store"});
    if (r.ok) return (await r.json()).map(x => [Math.floor(x[0] / 60000), +x[1], +x[2], +x[3], +x[4]]);
  } catch (x) {}
  try {   // respaldo: Coinbase ([t, low, high, open, close], del más nuevo al más viejo)
    const r = await fetch(`https://api.exchange.coinbase.com/products/${cb}/candles?granularity=300`, {cache: "no-store"});
    if (r.ok) return (await r.json()).slice(0, 80).reverse().map(x => [Math.floor(x[0] / 60), x[3], x[2], x[1], x[4]]);
  } catch (x) {}
  return null;
}
async function criptoVivo() {
  const ahora = Date.now();
  for (const m of C.monedas || []) {
    if (!SIMB[m.nombre]) continue;
    const v = await velasVivo(m.nombre);
    if (!v || v.length < 65) continue;
    const cerradas = v.filter(x => (x[0] + 5) * 60000 <= ahora), u = cerradas.slice(-60), ult = cerradas[cerradas.length - 1];
    const previas = cerradas.slice(-61, -1), d = SIMB[m.nombre][2];
    const techo = Math.max(...u.map(x => x[2])), piso = Math.min(...u.map(x => x[3]));
    const atr = cerradas.slice(-14).reduce((s, x, i, arr) => s + Math.max(x[2] - x[3], i ? Math.abs(x[2] - arr[i - 1][4]) : 0, i ? Math.abs(x[3] - arr[i - 1][4]) : 0), 0) / 14;
    const precio = v[v.length - 1][4];
    Object.assign(m, {precio: +precio.toFixed(d), techo: +techo.toFixed(d), piso: +piso.toFixed(d), vivo: true,
      cerca: techo - precio < 0.3 * atr ? "techo" : precio - piso < 0.3 * atr ? "piso" : null,
      velas: cerradas.slice(-72).map(x => [new Date(x[0] * 60000).toISOString(), x[1], x[2], x[3], x[4]])});
    // ¿la última vela cerrada rompió el techo/piso de las 60 anteriores? (misma regla del bot)
    const tc = Math.max(...previas.map(x => x[2])), pc = Math.min(...previas.map(x => x[3]));
    const dir = ult[4] > tc ? "PUT" : ult[4] < pc ? "CALL" : null, cierre = (ult[0] + 5) * 60000;
    const id = `cri|${m.nombre}|${new Date(cierre).toISOString().replace(".000", "")}`;
    if (dir && ahora - cierre <= 3 * 60000 && !(C.activas || []).some(a => a.id === id))
      (C.activas = C.activas || []).push({id, moneda: m.nombre, dir, vela: new Date(cierre).toISOString(), entrada: ult[4], hasta: new Date(cierre + 3 * 60000).toISOString(), vivo: true});
  }
  C.vivo = Date.now();
}
async function cargarCripto() {
  if (!C || Date.now() - ultArchivo > 55000) {
    try { C = await bajar("cripto.json"); ultArchivo = Date.now(); } catch (x) {}
  }
  if (!C) return;
  await criptoVivo();
  const ahora = Date.now();
  for (const a of C.activas || []) {
    if (vistasC.has(a.id)) continue;
    vistasC.add(a.id);
    if (T(a.hasta) < ahora || !quiere("cripto")) continue;
    const txt = `🌙 Ahora: ${a.moneda} ${flecha(a.dir)} 10 min`;
    const rt = "trades/" + encodeURIComponent(a.id);
    if (sigo() === "cri|" + a.moneda) alarmaFuerte(`${a.moneda} ${flecha(a.dir)} 10 min`, "Entra ya, al precio que haya.", rt);
    else alarma(txt, `Rompió el ${a.dir === "PUT" ? "techo" : "piso"} de 5 h. ${Math.round(C.estudio.prueba)}% en datos nuevos. 🧪 En prueba.`, rt, "senal");
    notificar(txt, "Vale ~2 min. 🧪 En prueba.", rt, a.id);
  }
  const media = Math.floor(ahora / 1800000);   // 🚨 prepárate: una vez por moneda y lado cada 30 min
  for (const m of C.monedas || []) {
    if (!m.cerca || !quiere("cripto") || !quiere("prepara")) continue;
    const k = `prep|${m.nombre}|${m.cerca}|${media}`;
    if (vistasC.has(k)) continue;
    vistasC.add(k);
    const techo = m.cerca === "techo", tit = `🚨 Prepárate: ${m.nombre} cerca del ${m.cerca} de 5 h`;
    const cuerpo = `Gatillo: si la vela de 5 min CIERRA ${techo ? "por encima de " + nf(m.techo) : "por debajo de " + nf(m.piso)} → ${techo ? "⬇️ PUT" : "⬆️ CALL"} 10 min. Si se aleja sin romperlo, no entres: se cancela. 🧪 En prueba.`;
    alarma(tit, cuerpo, "cripto", "cerca"); notificar(tit, cuerpo, "cripto", k);
  }
  localStorage.setItem("vistasCripto", JSON.stringify([...vistasC].slice(-200)));
  pintarCripto();
}
function chispa(m) {   // mini gráfico: cierres de 6 h + techo y piso de 5 h
  const v = m.velas || []; if (v.length < 2) return "";
  const W = 320, H = 90, xs = v.map(x => x[4]);
  const lo = Math.min(m.piso, ...xs), hi = Math.max(m.techo, ...xs), Y = y => H - 6 - (y - lo) / (hi - lo || 1) * (H - 12);
  const pts = xs.map((y, i) => `${(i / (xs.length - 1) * W).toFixed(1)},${Y(y).toFixed(1)}`).join(" ");
  return `<svg viewBox="0 0 ${W} ${H}" class="chispa" preserveAspectRatio="none">
    <line x1="0" x2="${W}" y1="${Y(m.techo)}" y2="${Y(m.techo)}" stroke="#ea3943" stroke-dasharray="5 4"/>
    <line x1="0" x2="${W}" y1="${Y(m.piso)}" y2="${Y(m.piso)}" stroke="#16c784" stroke-dasharray="5 4"/>
    <polyline points="${pts}" fill="none" stroke="#d4af37" stroke-width="2"/></svg>`;
}
function pintarCripto() {
  const el = q("criptoCuerpo"); if (!el) return;
  const nC = q("nCripto");
  document.querySelectorAll('[data-n="cripto"]').forEach(x => x.textContent = (C.activas || []).some(a => T(a.hasta) > Date.now()) ? "ya" : "");
  if (!C) { el.innerHTML = '<div class="vacio">Cargando…</div>'; return; }
  const ahora = Date.now(), R = C.registro || {}, e = C.estudio;
  const act = (C.activas || []).filter(a => T(a.hasta) > ahora);
  if (nC) nC.textContent = act.length ? act.length + " ya" : (R.n ? Math.round(R.pct) + "%" : "🧪");
  const min = C.vivo ? 0 : Math.round((ahora - T(C.generado)) / 60000);
  let caja;
  if (act.length) {
    const a = act[0];
    caja = `🌙 ${esc(a.moneda)} <span class="dir-${a.dir === "CALL" ? "call" : "put"}">${flecha(a.dir)}</span> 10 min · ENTRA YA
      <div class="grande" data-t="${T(a.hasta)}" data-ya="ventana cerrada: ya no">—</div>a cualquier precio, vence a las <b>${hora(T(a.vela) + 600000)}</b>`;
  } else {
    const cer = (C.monedas || []).find(m => m.cerca);
    caja = cer ? `⏳ ATENTA · ${esc(cer.nombre)} está cerca del ${cer.cerca} de 5 h<div class="grande" style="font-size:1.6rem">${cer.cerca === "techo" ? "si lo rompe → ⬇️ PUT" : "si lo rompe → ⬆️ CALL"}</div>la señal sale al cierre de la vela de 5 min. Si se aleja sin romperlo, se cancela: no entres.`
      : `👀 ESPERANDO · próxima revisión en<div class="grande" data-t="${Math.ceil((ahora + 1000) / 300000) * 300000 + 60000}" data-ya="en cualquier momento">—</div>unas ${e.por_dia} señales al día entre las dos, a cualquier hora`;
  }
  const mon = (C.monedas || []).map(m => m.error ? `<div class="vacio">${esc(m.nombre)}: sin datos ahora</div>` : `
    <div class="caja" data-moneda="${esc(m.nombre)}"><div style="display:flex;justify-content:space-between;align-items:baseline"><b>${esc(m.nombre)}</b><b style="font-variant-numeric:tabular-nums">${m.precio.toLocaleString("es-CO")}</b></div>
      ${chispa(m)}<div class="sub" style="margin:4px 0 0">🔴 techo 5 h ${m.techo.toLocaleString("es-CO")} · 🟢 piso ${m.piso.toLocaleString("es-CO")}${m.cerca ? ` · <b style="color:var(--amarillo)">cerca del ${m.cerca}</b>` : ""}</div>${m.cerca ? botonSeguir("cri|" + m.nombre) : ""}</div>`).join("");
  const res = (R.ultimas || []).slice(0, 25).map((o, i) => `<div class="item ${o.resultado === "gano" ? "i-call" : o.resultado ? "i-put" : "cerca"}"${o.resultado ? ` data-crop="${i}"` : ' style="cursor:default"'}>
    <div class="izq"><div class="t1">${esc(o.moneda)} <span class="dir-${o.dir === "CALL" ? "call" : "put"}">${flecha(o.dir)}</span> 10 min</div>
    <div class="t2">${dia(T(o.vela))} ${hora(T(o.vela))} · entrada ${nf(o.entrada)}${o.salida != null ? " → " + nf(o.salida) : ""}</div></div>
    <div class="der"><b>${o.resultado === "gano" ? "✅" : o.resultado ? "❌" : "⏳"}</b>${o.resultado ? "<small>📈 ver</small>" : ""}</div></div>`).join("");
  const pr = R.n ? `${R.g} de ${R.n} = <b style="color:${R.pct >= C.equilibrio ? "var(--verde)" : "var(--rojo)"}">${R.pct}%</b> (equilibrio ${C.equilibrio}%)` : "todavía sin operaciones cerradas";
  el.innerHTML = `<div class="lista" id="criptoAhora" style="margin:12px 0"></div><div class="reloj-caja"${act.length ? ` data-urge="${T(act[0].hasta)}"` : ""}>${caja}</div>${Mentor.tarjeta(act.length ? "ahoraCripto" : (C.monedas || []).some(m => m.cerca) ? "alto" : "descanso")}
    <div class="aviso-imp">🧪 <b>En prueba.</b> En el estudio: ${e.prueba}% en meses que no se usaron para elegirla (${e.n_prueba} casos), ${e.tarde1m}% entrando 1 min tarde, ${e.meses} meses ganando.
      <b>En vivo:</b> ${pr}.</div>
    ${mon}
    <div class="caja"><h3>📋 La regla</h3>
      <p style="margin:0">Cuando una vela de 5 min de Bitcoin o Ethereum <b>cierra por encima del techo</b> de las últimas 5 horas → <b>⬇️ PUT</b>.
      Si <b>cierra por debajo del piso</b> → <b>⬆️ CALL</b>. Vence en <b>10 min</b>. Entra en cuanto llegue el aviso, al precio que haya: esperar un mejor precio no ayudó.</p>
      <p style="margin:8px 0 0">En Exnova usa <b>Bitcoin</b> o <b>Ethereum</b> sin la etiqueta OTC (pago 86%). Si no hay vencimiento de 10 min, sáltala: no cambies el vencimiento.
      Sirve de día, de noche y fines de semana (${esc(e.detalle)}).</p>
      <p style="margin:8px 0 0">No dobles después de perder; 1% de tu cuenta por operación. El precio del bot viene de ${esc(C.fuente || "Binance")} y puede diferir un poco del de Exnova.</p></div>
    <div class="seccion">Registro en vivo (público, en prueba)</div><div class="lista">${res || '<div class="vacio">Aún no hay señales desde el arranque.</div>'}</div>
    <p class="nota">${C.vivo ? "🟢 Precio en vivo, se actualiza cada 20 s" : "Revisado " + (min <= 0 ? "ahora" : "hace " + min + " min")}. Solo análisis educativo, no es consejo financiero.</p>`;
  el.querySelectorAll("[data-crop]").forEach(b => b.onclick = () => {
    const o = R.ultimas[+b.dataset.crop];
    window.verOperacion({mercado: o.moneda, dir: o.dir, min: 10, grupo: "🌙 Rebote cripto", entrada: o.vela, vence: o.vence,
      pe: o.entrada, ps: o.salida, resultado: o.resultado, velas: o.velas});
  });
  pintarAhora(); titilar(); pintarTrades(); abrirTradePendiente();
  tic();
}

// ---------- 📡 Ahora mismo: todas las señales de todos los modos, con su cuenta regresiva y cómo van ----------
const distPrev = {};
function ahoraItems() {
  const ahora = Date.now(), out = [];
  if (C) {
    const precioDe = n => ((C.monedas || []).find(m => m.nombre === n) || {}).precio;
    const vistos = new Set(), ops = [...(C.activas || []), ...((C.registro || {}).ultimas || []).filter(o => !o.resultado)];
    for (const o of ops) {
      if (vistos.has(o.id)) continue; vistos.add(o.id);
      const t0 = T(o.vela), tv = t0 + 600000, th = t0 + 180000;
      if (!(ahora >= t0 && ahora < tv)) continue;
      const p = precioDe(o.moneda), va = p == null || o.entrada == null ? null : o.dir === "CALL" ? p > o.entrada : p < o.entrada;
      out.push({modo: "🌙 Fuera de horario · Rebote cripto", t1: `${o.moneda} ${flecha(o.dir)} 10 min`, dir: o.dir, ruta: "trades/" + encodeURIComponent(o.id),
        estado: ahora < th ? "ya" : "curso", hasta: ahora < th ? th : tv, vence: tv,
        va, detalle: p == null ? "" : `precio ${nf(p)} · entrada ${nf(o.entrada)}`});
    }
    for (const m of C.monedas || []) {
      if (!m.cerca || out.some(x => x.t1.startsWith(m.nombre))) continue;
      const techo = m.cerca === "techo", nivel = techo ? m.techo : m.piso, dist = Math.abs(nivel - m.precio) / m.precio * 100;
      const prev = distPrev[m.nombre]; if (prev == null || Math.abs(prev.d - dist) > 1e-9) distPrev[m.nombre] = {d: dist, antes: prev ? prev.d : null};
      const antes = distPrev[m.nombre].antes;
      out.push({modo: "🌙 Fuera de horario · Rebote cripto", t1: `${m.nombre} ${techo ? "⬇️ PUT" : "⬆️ CALL"} 10 min`, dir: techo ? "PUT" : "CALL", ruta: "cripto",
        estado: "cerca", hasta: Math.ceil((ahora + 1000) / 300000) * 300000,
        gatillo: `cierre ${techo ? "por encima de" : "por debajo de"} ${nf(nivel)}`, dist,
        tendencia: antes == null ? null : dist < antes ? "acerca" : "aleja"});
    }
  }
  if (E) {
    for (const t of E.trades || []) {   // forex y oro que ya entraron y siguen corriendo
      if (!(T(t.entrada) <= ahora && ahora < T(t.vence))) continue;
      if (E.alertas.some(a => a.tipo === "senal" && a.estrategia === t.estrategia && a.mercado === t.mercado && a.vela
        && Math.abs(T(a.vela) - T(t.vela)) <= 15 * 60000 && (!a.hasta || T(a.hasta) > ahora))) continue;   // todavía sale como "entra ya"
      const e = estrategia(t.estrategia), m = merc(t.mercado), p = m && m.precio;
      out.push({modo: `${e.icono} ${e.nombre}`, t1: `${t.mercado} ${flecha(t.dir)} ${t.min} min`, dir: t.dir, ruta: "trades/" + encodeURIComponent(t.id),
        estado: "curso", hasta: T(t.vence), vence: T(t.vence), va: p == null ? null : t.dir === "CALL" ? p > t.pe : p < t.pe,
        detalle: p == null ? "" : `precio ${fmtP(p, t.mercado)} · entrada ${fmtP(t.pe, t.mercado)} (hasta 5 min atrás)`});
    }
    for (const a of E.alertas) {
      if (!PROBADAS.includes(a.estrategia) || a.bloqueo || (a.hasta && T(a.hasta) < ahora) || oculto(a.mercado)) continue;
      const e = estrategia(a.estrategia), m = merc(a.mercado), p = m && m.precio;
      const it = {modo: `${e.icono} ${e.nombre}`, t1: `${a.mercado} ${flecha(a.dir)} ${a.min} min`, dir: a.dir, ruta: "senal/" + encodeURIComponent(a.id),
        estado: a.tipo === "cerca" ? "cerca" : "ya", hasta: T(a.hasta)};
      if (a.tipo === "cerca") {
        it.gatillo = a.regla || "se confirme";
        if (a.nivel && p) { it.dist = Math.abs(a.nivel - p) / p * 100; }
      } else if (p && a.precio) { it.va = a.dir === "CALL" ? p > a.precio : p < a.precio; it.detalle = `precio ${fmtP(p, a.mercado)} (hasta 5 min atrás)`; }
      out.push(it);
    }
    for (const h of E.proximas) {
      const s = T(h.entrada) - ahora;
      if (s < -30000 || s > 3600000 || h.exnova_cerrado || h.bloqueo || oculto(h.mercado)) continue;
      out.push({modo: "⏰ Horarios", t1: `${h.mercado} ${flecha(h.dir)} ${h.min} min`, dir: h.dir, ruta: "senal/" + encodeURIComponent(h.id),
        estado: "pronto", hasta: T(h.entrada), pct: h.pct});
    }
  }
  const orden = {ya: 0, curso: 1, cerca: 2, pronto: 3};
  return out.sort((x, y) => orden[x.estado] - orden[y.estado] || x.hasta - y.hasta);
}
function lineaAhora(it) {
  let t2, der, cls = it.dir === "CALL" ? "i-call" : "i-put", va = "";
  if (it.va != null) va = it.va ? ` · ahora va <b style="color:var(--verde)">✅ ganando</b>` : ` · ahora va <b style="color:var(--rojo)">❌ perdiendo</b>`;
  if (it.estado === "ya") {
    t2 = `🟢 <b>ENTRA YA</b>, al precio que haya${va}`;
    der = `<b data-t="${it.hasta}" data-ya="ya no">—</b><small>para entrar</small>`;
  } else if (it.estado === "curso") {
    t2 = `⏱ <b>En curso</b>${va}${it.detalle ? ` · ${it.detalle}` : ""}`;
    der = `<b data-t="${it.hasta}" data-ya="venció">—</b><small>para vencer</small>`;
  } else if (it.estado === "cerca") {
    cls = "cerca";
    const tend = it.tendencia === "acerca" ? ` · <b style="color:var(--verde)">se acerca</b>` : it.tendencia === "aleja" ? ` · <b style="color:#f59e0b">se aleja: puede cancelarse</b>` : "";
    t2 = `🚨 <b>Prepárate</b> · gatillo: ${esc(it.gatillo)}${it.dist != null ? ` · a ${it.dist.toFixed(2)}%` : ""}${tend}. Si no pasa, se cancela.`;
    der = `<b data-t="${it.hasta}" data-ya="revisando…">—</b><small>cierra la vela</small>`;
  } else {
    t2 = `⏰ Horario${it.pct ? ` · ${Math.round(it.pct)}%` : ""} · entra a las ${hora(it.hasta)}`;
    der = `<b data-t="${it.hasta}">—</b><small>para entrar</small>`;
  }
  return `<button class="item ${cls}${it.estado === "ya" ? " titila verde" : it.estado === "cerca" ? " titila" : ""}" data-ir="${it.ruta}">
    <div class="izq"><div class="modo-tag">${esc(it.modo)}</div><div class="t1">${esc(it.t1.split(" ")[0] === "Oro" ? it.t1 : it.t1)}</div><div class="t2">${t2}</div></div>
    <div class="der">${der}</div></button>`;
}
// por qué no hay señal en cada modo y cuándo puede haber
function porModo(L) {
  const ahora = Date.now(), filas = [], tiene = t => L.some(x => x.modo.startsWith(t));
  const bog = new Date(ahora).toLocaleString("en-US", {timeZone: "America/Bogota", hour: "numeric", hour12: false});
  const hB = +bog % 24;   // hora de Bogotá
  const proxCierre = Math.ceil((ahora + 1000) / 300000) * 300000;
  // 🌙 cripto
  if (!tiene("🌙")) {
    const ms = (C && C.monedas || []).filter(m => m.precio && m.techo);
    const d = ms.map(m => `${m.nombre} a ${((m.techo - m.precio) / m.precio * 100).toFixed(2)}% del techo y ${((m.precio - m.piso) / m.precio * 100).toFixed(2)}% del piso`).join(" · ");
    filas.push(["🌙 Fuera de horario", `Ninguna moneda rompió su techo o piso de 5 h${d ? ": " + d : ""}. La señal sale al cierre de una vela de 5 min fuera de esos niveles (en promedio ~1 por hora, a cualquier hora).`, proxCierre, "próxima revisión"]);
  }
  if (E) {
    const abierto = E.mercado_abierto;
    const abre = !abierto ? Math.min(...E.sesiones.map(x => T(x.abre)).filter(t => t > ahora)) : null;
    const cerrado = `El mercado real de forex y oro está cerrado (fin de semana). Abre ${abre && isFinite(abre) ? dia(abre) + " a las " + hora(abre) : "el domingo en la tarde"}.`;
    if (!abierto && !tiene("⏰") && !tiene("⚡") && !tiene("🧲") && !tiene("🔄")) {
      filas.push(["⏰ ⚡ 🧲 🔄 Forex y oro", cerrado + " Las 4 estrategias vuelven a dar señales en cuanto abra.", abre && isFinite(abre) ? abre : null, "para que abra"]);
    } else {
    if (!tiene("⏰")) {
      const h = E.proximas.find(p => T(p.entrada) > ahora && !p.exnova_cerrado && !p.bloqueo && !oculto(p.mercado));
      filas.push(["⏰ Horarios", h ? `No hay horario en la próxima hora. El siguiente: ${h.mercado} ${flecha(h.dir)} ${h.min} min, ${dia(T(h.entrada))} a las ${hora(T(h.entrada))}.` : (abierto ? "No quedan horarios hoy." : cerrado), h ? T(h.entrada) : null, "para el próximo"]);
    }
    for (const [ico, nom, txt] of [["⚡", "Vela gigante", "sale cuando una vela de 5 min se mueve más de 2.5 veces lo normal (1 a.m.–3 p.m. Bogotá)"],
                                   ["🧲", "Rebote 30m", "solo de 7 a 11 a.m. Bogotá, cuando una vela de 15 min se estira más de 1.5 veces lo normal"],
                                   ["🔄", "Rebote 15m", "solo de 7 a 11 a.m. Bogotá, después de un salto fuerte en 15 min"]]) {
      if (tiene(ico)) continue;
      const fuera = (ico !== "⚡" && (hB < 7 || hB >= 11)) || (ico === "⚡" && (hB < 1 || hB >= 15));
      filas.push([`${ico} ${nom}`, !abierto ? cerrado : fuera ? `Fuera de su horario: ${txt}.` : `Ningún mercado se ha movido lo suficiente: ${txt}.`, null, ""]);
    }
    }
  }
  if (!filas.length) return "";
  return `<div class="caja por-modo"><h3>🔎 Por qué no hay señal (por modo)</h3>${filas.map(([m, t, cuando, et]) =>
    `<div class="pm-fila"><b>${esc(m)}</b><div class="sub" style="margin:2px 0 0">${t}${cuando ? ` · <span data-t="${cuando}">—</span> ${et}` : ""}</div></div>`).join("")}</div>`;
}
function pintarAhora() {
  const el = q("ahoraLista"); if (!el) return;
  const L = ahoraItems();
  el.innerHTML = (L.length ? L.map(lineaAhora).join("") : `<div class="vacio" style="padding:10px">Ninguna señal en este momento. Abajo, por qué y cuándo puede haber.</div>`) + porModo(L);
  const cr = q("criptoAhora");
  if (cr) { const Lc = L.filter(x => x.ruta === "cripto"); cr.innerHTML = Lc.map(lineaAhora).join(""); cr.hidden = !Lc.length; }
  tic();
}
setInterval(() => { if (!document.hidden) pintarAhora(); }, 5000);

// ---------- ✨ titilar: todo lo que tiene que ver con una señal que se acerca (amarillo) o activa (verde) ----------
function titilar() {
  const ahora = Date.now(), vivas = E ? E.alertas.filter(a => PROBADAS.includes(a.estrategia) && !a.bloqueo && (!a.hasta || T(a.hasta) > ahora) && !oculto(a.mercado)) : [];
  const cr = C ? (C.activas || []).filter(a => T(a.hasta) > ahora) : [], crCerca = C ? (C.monedas || []).filter(m => m.cerca) : [];
  document.querySelectorAll(".titila").forEach(el => { el.classList.remove("titila", "verde"); delete el.dataset.irTitila; });
  const marca = (el, ya, r) => { if (el) { el.classList.add("titila"); if (ya) el.classList.add("verde"); if (r && !el.dataset.irTitila) el.dataset.irTitila = r; } };
  const css = s => (window.CSS && CSS.escape) ? CSS.escape(s) : s.replace(/"/g, '\\"');
  vivas.sort((x, y) => (x.tipo === "senal" ? 0 : 1) - (y.tipo === "senal" ? 0 : 1));   // primero las activas
  for (const a of vivas) {
    const ya = a.tipo === "senal", r = "senal/" + encodeURIComponent(a.id);
    marca(document.querySelector(`[data-ir="estrategia/${css(a.estrategia)}"]`), ya, r);
    marca(document.querySelector(`[data-merc="${css(a.mercado)}"]`), ya, r);
    document.querySelectorAll(`[data-ir="${css(r)}"]`).forEach(el => marca(el, ya, r));
  }
  const algoYa = vivas.some(a => a.tipo === "senal");
  if (vivas.length) [".fila-ir[data-ir=\"proximas\"]", ".fchip[data-ir=\"mercados\"]", ".tabbar [data-tab=\"inicio\"]"].forEach(sel =>
    document.querySelectorAll(sel).forEach(el => marca(el, algoYa, "senal/" + encodeURIComponent(vivas[0].id))));
  for (const a of cr) marca(document.querySelector(`[data-moneda="${css(a.moneda)}"]`), true, "cripto#arriba");
  for (const m of crCerca) marca(document.querySelector(`[data-moneda="${css(m.nombre)}"]`), false, "cripto#arriba");
  if (cr.length || crCerca.length) document.querySelectorAll('.fchip[data-ir="cripto"]').forEach(el => marca(el, cr.length > 0, "cripto#arriba"));
  const hero = q("hero");   // la tarjeta grande de inicio también lleva a la operación
  if (hero && vivas.length) marca(hero, algoYa, "senal/" + encodeURIComponent(vivas[0].id));
}

// ---------- pintar ----------
function pintar() {
  const gen = T(E.generado), min = Math.round((Date.now() - gen) / 60000);
  const vivo = E.mercado_abierto && min < 20;
  q("estadoTop").innerHTML = `<span class="punto ${vivo ? "vivo" : ""}"></span>` +
    (E.mercado_abierto ? `mercado abierto · revisado ${min <= 0 ? "ahora" : "hace " + min + " min"}` : "mercado real cerrado (fin de semana)");
  const abiertos = E.mercados.filter(m => (m.operable ?? m.se_mueve) && !oculto(m.nombre));
  q("nMerc").textContent = E.mercado_abierto ? abiertos.length : "0";
  document.querySelectorAll('[data-n="merc"]').forEach(x => x.textContent = E.mercado_abierto && abiertos.length ? abiertos.length : "");
  const {al, hor} = todas();
  q("nProx").textContent = al.length ? al.length + " ya" : hor.length;
  // número en el ícono de la app: señales activas + horarios en los próximos 15 min
  const pronto = hor.filter(p => T(p.entrada) - Date.now() < 15 * 60000).length;
  ponerInsignia(al.filter(a => a.tipo !== "cerca").length + pronto);
  pintarRiesgo(); pintarHero(); pintarMercados(); pintarProximas(); pintarEstrategias(); pintarDesc(); pintarImpulso(); pintarAhora(); titilar(); pintarTrades(); abrirTradePendiente();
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
    if (o.exnova_cerrado) { cls += " gris"; t2 = (o.cerrado_por ? "🔒 " + esc(o.cerrado_por) + ": no se avisa · " : "🔒 A esa hora en Exnova solo hay OTC: no se avisa · ") + t2; urge = ""; }
  }
  if (o.bloqueo) { cls = "gris"; urge = ""; t2 = esc(o.bloqueo_txt || "⏸ Regla de riesgo: no se toma") + " · " + t2; }
  return `<button class="item ${cls}"${urge} data-ir="senal/${encodeURIComponent(o.id)}">
    <div class="izq"><div class="t1">${esc(o.mercado)} <span class="dir-${o.dir === "CALL" ? "call" : "put"}">${flecha(o.dir)}</span> ${o.min} min
      <span class="pill ${o.pct >= 60 ? "verde" : o.pct >= 54.1 ? "amarillo" : "gris"}">${Math.round(o.pct)}%</span>${marcaHor(o)}</div>
      <div class="t2">${t2}</div></div><div class="der">${der}</div></button>`;
}

// ⏰ ✅ probado (siguió ganando en 2023-25) o 🧪 en prueba
const marcaHor = o => o.estrategia !== "hor" || o.probado == null ? "" : o.probado
  ? ` <span class="pill verde">✅ probado</span>` : ` <span class="pill gris">🧪 en prueba</span>`;
function pintarRiesgo() {
  const R = E.riesgo, el = q("riesgoCaja"); if (!el) return;
  if (!R || !E.mercado_abierto) { el.hidden = true; return; }
  el.hidden = false;
  el.className = "riesgo-caja" + (R.pausa ? " pausa" : "");
  el.innerHTML = R.pausa
    ? `<b>⏸ Pausa hasta mañana</b><br>Hoy van ${R.ganadas_hoy} ganadas y ${R.perdidas_hoy} perdidas. La regla dice parar después de ${R.stop} pérdidas: los días así suelen seguir mal. No se avisa nada más hoy.`
    : `🛡️ Regla de hoy: máx ${R.max30} cada 30 min · parar tras ${R.stop} pérdidas. <b>Hoy: ${R.ganadas_hoy} ✅ · ${R.perdidas_hoy} ❌</b>`;
}
// el ninja que acompaña la tarjeta grande: la pose y la frase dependen del momento (mentores.js)
const heroNinja = k => `<div class="dice"><b>${Mentor.nombre(k)}:</b> ${Mentor.frase(k)}</div>${Mentor.img(Mentor.pose(k), "hero-ninja")}`;
function pintarHero() {
  const h = q("hero"), {al, hor} = todas();
  const ya = al.find(a => a.tipo === "senal");
  const o = ya || hor[0] || al[0];
  if (!o) {
    h.className = "hero";
    h.innerHTML = `<div class="etq">Próxima oportunidad</div><div class="que">Nada por ahora</div>
      <div class="pie">${E.mercado_abierto ? "El bot revisa cada 5 minutos." : "El mercado real abre el domingo 5 p.m. (hora de Nueva York)."}</div>${heroNinja(E.riesgo && E.riesgo.pausa ? "pausa" : E.mercado_abierto ? "descanso" : "cerrado")}`;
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
    <div class="reloj">${reloj}</div><div class="pie">${pie}</div>${heroNinja(E.riesgo && E.riesgo.pausa ? "pausa" : ya ? "ahora" : !o.entrada ? "alto" : T(o.entrada) - Date.now() < 10 * 60000 ? "casi" : "vigila")}`;
  h.onclick = () => ir("senal/" + encodeURIComponent(o.id));
}

function pintarMercados() {
  const exAb = m => !m.exnova || m.exnova.abierto;
  const html = E.mercados.slice().sort((a, b) => (exAb(b) - exAb(a)) || (b.se_mueve - a.se_mueve)).map(m => {
    const c = m.cambio_hoy;
    const oc = oculto(m.nombre), cer = !exAb(m);
    return `<div class="merc ${m.se_mueve && !oc && !cer ? "" : "dormido"}" data-merc="${esc(m.nombre)}"><div class="n">${oc ? "🚫" : cer ? "🔒" : m.se_mueve ? "🟢" : "⚪"} ${esc(m.nombre)}</div>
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
  q("listaAhora").innerHTML = (al.length || al.bloqueadas.length) ? [...al, ...al.bloqueadas].map(a => lineaItem(a, true)).join("") :
    `<div class="vacio">Nada ahora mismo. Te aviso con sonido${window.Notification?.permission === "granted" ? " y notificación" : ""} cuando aparezca algo.</div>`;
  const horT = [...hor, ...hor.bloqueadas].sort((x, y) => T(x.entrada) - T(y.entrada));
  q("listaHor").innerHTML = horT.length ? horT.slice(0, 12).map(p => lineaItem(p, false)).join("") :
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
// 🧭 guía "si pasa esto, haz esto" para cada señal (solo lo que se probó; lo demás = no entrar)
function guia(o, m) {
  const put = o.dir === "PUT", D = `<b class="dir-${put ? "put" : "call"}">${put ? "⬇️ PUT" : "⬆️ CALL"} ${o.min} min</b>`;
  const filas = [];
  if (o.entrada) {          // ⏰ horario: la ventaja es la HORA, no el precio
    filas.push(["ok", `el reloj llega a 0 (${hora(T(o.entrada))})`, `Entra ${D} en ese minuto, sin mirar el precio: lo que se probó es la hora.`]);
    filas.push(["no", "quieres entrar 1 min antes, o llegas tarde", "Antes o 1 min tarde baja de 64% a 61%. Si llegas más de 1 min tarde, déjala pasar."]);
  } else if (o.tipo === "cerca") {
    filas.push(["esp", "Ahora mismo", `Abre ${esc(o.mercado)} en Exnova con vencimiento ${o.min} min y espera. Todavía no toques nada.`]);
    filas.push(["ok", `se cumple: ${esc(o.regla || "se confirma la vela")}`, `La app suena y la señal pasa a 🟢. Ahí entras ${D}.`]);
    filas.push(["no", "la vela cierra sin cumplirlo, o el precio se va para el otro lado", "Se cancela: no entres. Te llega \"✋ Cancelada\": ignórala y sigue con lo tuyo. No es 100% seguro, por eso solo se entra con el gatillo."]);
    filas.push(["no", "quieres entrar antes de que cierre la vela", "No. Eso es otra apuesta, que no está probada."]);
  } else {                  // señal activa (⚡ 🧲 🔄): precio de entrada y ventana
    // probado con velas de 1 min en 300 días (investigacion/entrada_resultados.md): entrar YA es lo mejor;
    // esperar "mejor precio" bajó la ganancia en las 4, y filtrar por rango no mejoró nada.
    const tarde = {gig: "Hasta 2 min tarde casi no cambia (59% igual).", r30: "Hasta 2 min tarde cambia poco.",
                   reb: "Esta es la más sensible: 1 min tarde ya pierde la ventaja."}[o.estrategia] || "";
    filas.push(["ok", "la ves y el reloj sigue corriendo", `Entra ${D} enseguida, al precio que haya. ${tarde}`]);
    filas.push(["no", "piensas esperar a que el precio se ponga \"mejor\"", "No esperes: se probó y gana MENOS. Las veces que llega ese precio suelen ser las que se van en tu contra."]);
    filas.push(["no", "el reloj llegó a 0", "Ventana cerrada: ya no. Vendrán otras."]);
  }
  filas.push(["no", `Exnova no tiene ${esc(o.mercado)} real o no ofrece ${o.min} min`, "Sáltala. No cambies de mercado ni de vencimiento."]);
  if (E && E.riesgo) filas.push(["no", `ya hiciste ${E.riesgo.max30} en esta media hora, o llevas ${E.riesgo.stop} pérdidas hoy`, "No entres. Es la regla de riesgo: los días malos llegan en racha y así se cortan a tiempo."]);
  filas.push(["esp", "dudas, o perdiste la anterior", "No entres por ansiedad y nunca dobles el monto. Cada señal es independiente; usa siempre el mismo 1%."]);
  const ico = {ok: "✅", no: "⛔", esp: "⏸️"};
  return `<div class="caja guia"><h3>🧭 Qué hacer según lo que veas</h3>${filas.map(([t, si, haz]) =>
    `<div class="g-fila g-${t}"><span class="g-ico">${ico[t]}</span><div><div class="g-si">${si.startsWith("Ahora") ? si : "Si " + si}</div><div class="g-haz">→ ${haz}</div></div></div>`).join("")}</div>`;
}
function pintarSenal(id) {
  const o = buscar(id), P = q("p-senal");
  if (!o) { P.innerHTML = `<div class="vacio">Esta señal es de hace más de 8 horas y ya no está guardada en la app.<br><br>
    <button class="btn-oro" data-ir="trades">💹 Ver los trades de hoy</button></div>`; return; }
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
  // señal que ya pasó (se abrió desde un aviso viejo): su porqué sigue aquí, y el botón lleva al trade con su gráfico
  const ahoraS = Date.now();
  const pasada = (o.entrada && T(o.entrada) < ahoraS - 90000) || (!o.entrada && o.hasta && T(o.hasta) < ahoraS);
  const trS = pasada ? listaTrades().find(t => t.senal === o.id || (t.estrategia === o.estrategia && t.mercado === o.mercado && o.vela
    && Math.abs(T(t.vela) - T(o.vela)) <= 15 * 60000)) : null;
  if (pasada) {
    const enCurso = trS && T(trS.vence) > ahoraS;
    caja = `<div class="reloj-caja">⌛ <b>Esta señal ya pasó</b>${trS ? ` · entró a las <b>${hora(T(trS.entrada))}</b>, ${enCurso ? `vence a las <b>${hora(T(trS.vence))}</b>` : `venció a las <b>${hora(T(trS.vence))}</b>`}` : ""}.
      ${trS ? `<br><button class="btn-oro" style="margin-top:10px" data-ver-trade>📈 ${enCurso ? "Ver cómo va en vivo" : "Ver cómo terminó"}</button>`
            : o.tipo === "cerca" ? "<br>No llegó a activarse: el precio no cumplió la condición, así que se canceló." : "<br>Ya no se puede entrar."}</div>`;
  }
  let cerca = "";
  if (o.nivel != null && m.precio != null && m.atr) {
    const dist = Math.abs(o.nivel - m.precio), veces = dist / m.atr, pct = Math.max(0, Math.min(100, 100 - veces * 50));
    cerca = `<div class="caja" style="padding:10px 14px"><b>🎯 Punto de entrada ${fmtP(o.nivel, o.mercado)}</b> · precio ${fmtP(m.precio, o.mercado)}
      <div class="cerca-barra"><div style="width:${pct}%"></div></div>
      <div class="sub" style="margin:0">Faltan ${fmtP(dist, o.mercado)} (${o.nivel > m.precio ? "arriba" : "abajo"}), unas ${veces.toFixed(1)} velas normales de 5 min.</div></div>`;
  }
  const porQue = Array.isArray(o.por_que) ? o.por_que : [o.por_que];
  P.innerHTML = `<div class="cab-senal ${claseDir(o.dir)}"><div class="flecha">${o.dir === "CALL" ? "⬆" : "⬇"}</div>
      <div><b>${o.dir} · ${esc(o.mercado)}</b><br>vencimiento <b>${o.min} min</b> · ${e.icono} ${esc(e.nombre)} · ${Math.round(o.pct)}%${marcaHor(o)}</div></div>
    ${o.estrategia === "imp" && I ? `<div class="aviso-imp${textoAviso().col === "r" ? " malo" : ""}">${textoAviso().html}</div>` : ""}
    ${o.bloqueo ? `<div class="riesgo-caja pausa"><b>${esc(o.bloqueo_txt)}</b><br>Se muestra solo para que veas qué pasa; el bot no la cuenta como operación tuya.</div>` : ""}
    ${caja}${Mentor.tarjeta(pasada ? "tarde" : o.bloqueo || (E && E.riesgo && E.riesgo.pausa) ? "pausa" : o.tipo === "cerca" ? "alto" : !o.entrada ? "ahora" : T(o.entrada) - ahoraS < 60000 ? "ahora" : T(o.entrada) - ahoraS < 10 * 60000 ? "casi" : "vigila")}${o.tipo === "cerca" && o.estrategia !== "imp" ? botonSeguir(o.estrategia + "|" + o.mercado) : ""}${cerca}${o.estrategia === "imp" ? "" : guia(o, m)}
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
  const bvt = P.querySelector("[data-ver-trade]"); if (bvt) bvt.onclick = () => verTrade(trS);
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

// ---------- 📷 Análisis en vivo ----------
// La IA solo LEE la foto (qué mercado, qué velas). El consejo sale de nuestras señales y los % de pronosticos.json
// (qué pasó después cuando el gráfico estaba así, en meses que no se usaron para elegir). La IA no opina a dónde va el precio.
let analisis = null;            // {lect, foto, quedan}
const AN_CRIPTO = ["Bitcoin", "Ethereum"];
const AN_TIEMPO = {5: "5 min", 10: "10 min", 30: "30 min", 60: "1 hora", 240: "4 horas"};
const AN_ERROR = {
  limite_persona: "Ya usaste tus fotos de hoy. Mañana tienes más. Mientras tanto puedes elegir el mercado aquí arriba, sin foto.",
  limite_total: "Hoy se acabaron las fotos de la app. Mañana hay más. Mientras tanto puedes elegir el mercado aquí arriba, sin foto.",
  sin_llave: "El lector de fotos todavía no está encendido. Puedes elegir el mercado aquí arriba, sin foto.",
  no_disponible: "El lector de fotos no está disponible ahora. Puedes elegir el mercado aquí arriba, sin foto.",
  foto_mala: "No pude abrir esa imagen. Prueba con otra foto.",
  ia: "No se pudo leer la foto. Intenta de nuevo en un momento.",
  sin_red: "No hay conexión. Revisa tu internet y vuelve a intentar.",
};
function anOpciones(actual) {
  const ns = [...((E && E.mercados) || []).map(m => m.nombre), ...AN_CRIPTO];
  return `<option value="">${actual === undefined ? "Elegir…" : "Es OTC u otro"}</option>` + ns.map(n => `<option${n === actual ? " selected" : ""}>${esc(n)}</option>`).join("");
}
function anMercados() {                   // la lista llega con los datos del bot
  const sel = q("anMercado"), total = ((E && E.mercados) || []).length + AN_CRIPTO.length + 1;
  if (sel.options.length !== total) sel.innerHTML = anOpciones();
}
async function anReducir(archivo) {        // máx. 1280 px en JPEG: gasta menos y borra los datos ocultos (ubicación)
  const url = URL.createObjectURL(archivo);
  try {
    const im = new Image(); im.src = url; await im.decode();
    const k = Math.min(1, 1280 / Math.max(im.naturalWidth, im.naturalHeight)), c = document.createElement("canvas");
    c.width = Math.round(im.naturalWidth * k); c.height = Math.round(im.naturalHeight * k);
    const x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height);
    return c.toDataURL("image/jpeg", 0.85);
  } catch (x) { throw new Error("foto_mala"); }
  finally { URL.revokeObjectURL(url); }
}
async function anFoto(ev) {
  const archivo = ev.target.files[0]; ev.target.value = "";
  if (!archivo) return;
  const cuerpo = q("anCuerpo"), botones = [q("anCamara"), q("anGaleria")];
  botones.forEach(b => { b.disabled = true; });
  analisis = null;
  cuerpo.innerHTML = '<div class="vacio">Preparando la foto…</div>';
  try {
    const foto = await anReducir(archivo);
    cuerpo.innerHTML = `<img class="an-foto" src="${foto}" alt="Tu foto"><div class="vacio">Leyendo tu foto. Tarda unos segundos: respira, no hay afán.</div>`;
    const [r] = await Promise.all([window.Cuenta.funcion("leer-foto", {imagen: foto.split(",")[1]}), cargar(), cargarCripto()]);
    analisis = {lect: r.lectura, foto, quedan: r.quedan, t: Date.now()};
    pintarAnalisis(true);
  } catch (x) {
    cuerpo.innerHTML = `<div class="aviso-imp">${AN_ERROR[x.message] || AN_ERROR.ia}</div>`;
  } finally { botones.forEach(b => { b.disabled = false; }); }
}
q("anCamara").onchange = q("anGaleria").onchange = anFoto;
q("anMercado").onchange = async ev => {
  const n = ev.target.value; if (!n) return;
  analisis = {lect: {es_grafico: true, mercado: n, otc: false}, t: Date.now()};
  await Promise.all([cargar(), cargarCripto()]);
  pintarAnalisis(true);
};
q("anCuerpo").addEventListener("change", ev => {      // la persona corrige el mercado que leyó la IA
  if (ev.target.id !== "anCorregir" || !analisis) return;
  const n = ev.target.value;
  Object.assign(analisis.lect, n ? {mercado: n, otc: false, corregido: true} : {mercado: "otro", corregido: true});
  pintarAnalisis(true);
});
// Dónde está el precio entre el piso y el techo de 5 h
function anLugar(m) {
  const pos = (m.precio - m.piso) / (m.techo - m.piso);
  return !(m.techo > m.piso) ? "" : pos < 0.15 ? "cerca del piso" : pos > 0.85 ? "cerca del techo" : "en medio";
}
// {tipo: "si" | "espera" | "no", titulo, texto, senal?}: solo dice "posible entrada" con una señal nuestra activa
function dictamen(lect) {
  const ahora = Date.now(), n = lect.mercado, cripto = AN_CRIPTO.includes(n);
  if (lect.otc) return {tipo: "no", titulo: "✋ No operes este gráfico: es OTC",
    texto: "El precio OTC lo fabrica el bróker. No hay otra fuente para comprobarlo, así que nadie puede decirte con datos qué va a pasar. Busca el mismo mercado sin la palabra OTC."};
  const m = cripto ? C && (C.monedas || []).find(x => x.nombre === n && x.precio != null) : merc(n);
  if (!m || m.precio == null) return {tipo: "no", titulo: "✋ Aquí no entres: no tengo datos de este mercado",
    texto: "Solo mido 6 pares de divisas, oro, Bitcoin y Ethereum. Sin datos sería adivinar."};
  const F = v => cripto ? nf(v) : fmtP(v, n), sal = {m, F, cripto};
  const viejo = ahora - T(cripto ? (m.vivo && C.vivo) || C.generado : E.generado) > 15 * 60000;
  if (viejo) return {...sal, tipo: "no", titulo: "✋ Espera: mis datos no están al día", texto: "El bot lleva más de 15 minutos sin actualizar. Sin datos frescos no hay consejo honesto."};
  if (!cripto && !m.operable) {
    const abre = m.exnova && m.exnova.abre && T(m.exnova.abre) > ahora ? ` Abre ${dia(T(m.exnova.abre))} a las ${hora(T(m.exnova.abre))}.` : "";
    return {...sal, tipo: "no", titulo: "✋ Ahora no: el mercado real está cerrado", texto: `Lo que veas moverse en ${n} a esta hora en Exnova es OTC.${abre}`};
  }
  if (lect.precio && m.atr && Math.abs(lect.precio - m.precio) > 5 * m.atr) return {...sal, tipo: "no", titulo: "✋ Espera: tu foto no coincide con el precio real",
    texto: `En tu foto leí ${F(lect.precio)} y el precio real está en ${F(m.precio)}. Puede ser una foto vieja, un gráfico OTC o que leí mal. Revisa el nombre del mercado y toma otra.`};
  const {al, hor} = E ? todas() : {al: [], hor: []};
  const sen = cripto ? (C.activas || []).find(a => a.moneda === n && T(a.hasta) > ahora) : al.find(a => a.mercado === n && a.tipo === "senal" && PROBADAS.includes(a.estrategia) && T(a.hasta) > ahora);
  if (sen) return {...sal, tipo: "si", titulo: `🟢 Posible entrada: ${flecha(sen.dir)} ${sen.min || 10} min`, ruta: (cripto ? "trades/" : "senal/") + encodeURIComponent(sen.id),
    texto: `Hay una señal nuestra activa. En casos parecidos acertó ${Math.round(cripto ? C.estudio.prueba : sen.pct)} de cada 100, así que también pierde seguido. Vale hasta las ${hora(T(sen.hasta))}. Si llegas tarde, déjala pasar.`};
  const cer = !cripto && al.find(a => a.mercado === n && a.tipo === "cerca" && PROBADAS.includes(a.estrategia) && T(a.hasta) > ahora);
  if (cer) return {...sal, tipo: "espera", titulo: "⏳ Espera: se puede estar formando una señal", ruta: "senal/" + encodeURIComponent(cer.id),
    texto: `Entra ${flecha(cer.dir)} ${cer.min} min SOLO si ${cer.regla || "se confirma"}. Si no pasa, no entres.`};
  const h = hor.find(p => p.mercado === n && T(p.entrada) > ahora);
  if (h && T(h.entrada) - ahora < 3600000) return {...sal, tipo: "espera", titulo: `⏳ Espera hasta las ${hora(T(h.entrada))}`, ruta: "senal/" + encodeURIComponent(h.id),
    texto: `A esa hora este mercado tiene un horario con señal: ${flecha(h.dir)} ${h.min} min. Antes de esa hora no hay motivo para entrar.`};
  const lugar = anLugar(m);
  if (cripto && m.cerca) return {...sal, tipo: "espera", titulo: `⏳ Espera: está cerca del ${m.cerca}`,
    texto: `Solo hay señal si la vela de 5 min CIERRA ${m.cerca === "techo" ? "por encima de " + F(m.techo) + ": ⬇️ PUT" : "por debajo de " + F(m.piso) + ": ⬆️ CALL"} 10 min. Si no cierra ahí, no entres.`};
  return {...sal, tipo: "no", titulo: "✋ Ahora no: no hay una ventaja clara", prox: h,
    texto: lugar === "en medio" ? "El precio está en medio: ni cerca del piso ni cerca del techo. Desde aquí es adivinar."
      : lugar ? `El precio está ${lugar}, pero todavía no hay una señal. Estar cerca no basta: a veces rebota y a veces lo rompe.` : "Ninguna de nuestras señales está activa en este mercado."};
}
function anCuando(d, n) {                 // cuándo sí
  const li = [];
  if (d.ruta) li.push(`<button class="btn-oro" data-ir="${esc(d.ruta)}">Ver la señal y su porqué</button>`);
  if (d.cripto && d.tipo !== "si") li.push(`Cuando una vela de 5 min cierre por encima de <b>${d.F(d.m.techo)}</b> (⬇️ PUT) o por debajo de <b>${d.F(d.m.piso)}</b> (⬆️ CALL).`);
  if (d.prox) li.push(`El próximo horario de ${esc(n)}: <b>${dia(T(d.prox.entrada))} a las ${hora(T(d.prox.entrada))}</b>, ${flecha(d.prox.dir)} ${d.prox.min} min.`);
  if (!d.cripto && d.tipo !== "si") li.push("De 7 a 11 a. m. (Bogotá) salen la mayoría de nuestras señales. Si activas los avisos, te llega una alarma y no tienes que estar mirando.");
  const otra = E && impLecturas().find(o => o.mercado !== n);
  if (d.tipo === "no" && otra) li.push(`Ahora lo más cercano es <b>${esc(otra.mercado)}</b>. <button class="mini" data-ir="senal/${encodeURIComponent(otra.id)}">Verlo</button>`);
  return li.map(x => `<div class="g-fila"><span class="g-ico">🕒</span><div>${x}</div></div>`).join("");
}
function anFilas(d) {
  const p = d.m && d.m.pronostico;
  if (!p) return '<p class="nota">Ahora no tengo una medición para este mercado. Prefiero decírtelo que inventar un número.</p>';
  const nombre = {moneda: "🪙 Moneda al aire", leve: "Leve hacia LADO: no alcanza", ventaja: "Se inclina hacia LADO"};
  const filas = p.filas.map(f => {
    if (f.que === "sin_datos") return `<div class="an-fila"><div class="an-cab">${AN_TIEMPO[f.min]}<small>Muy pocos casos para medirlo</small></div></div>`;
    const dec = v => v.toLocaleString("es-CO", {maximumFractionDigits: 1});
    return `<div class="an-fila"><div class="an-cab">${AN_TIEMPO[f.min]}<small>${nombre[f.que].replace("LADO", f.lado === "sube" ? "arriba" : "abajo")}</small></div>
      <div class="an-barra"><i class="s" style="width:${f.sube}%"></i><i class="b" style="width:${f.baja}%"></i></div>
      <div class="an-det"><span class="sube">⬆️ subió ${dec(f.sube)}%</span><span class="baja">⬇️ bajó ${dec(f.baja)}%</span></div>
      <p class="nota">8 de cada 10 veces terminó entre ${d.F(d.m.precio + f.abajo)} y ${d.F(d.m.precio + f.arriba)}. ${f.n.toLocaleString("es-CO")} casos, margen ±${dec(f.margen)}.</p></div>`;
  }).join("");
  const todas = p.filas.every(f => f.que === "moneda" || f.que === "sin_datos");
  return `<p class="nota" style="margin-top:0">Situación al cerrar la vela de las ${hora(T(p.vela) + 300000)}: ${p.situacion.map(esc).join(", ")}. Esto fue lo que pasó después, otras veces que estuvo así:</p>${filas}
    <p class="nota">${todas ? "<b>Todos los tiempos salen casi 50 y 50. Nadie sabe hacia dónde va desde aquí</b>, y eso también es información: es momento de esperar. " : ""}Para no perder con pago de 85% necesitas acertar más de 54%. Es lo que pasó antes, no una promesa. Si quieres ver si sigue igual, toma otra foto en unos minutos.</p>`;
}
function anAntes(n, d) {                  // compara con la foto anterior del mismo mercado (hasta 4 h)
  let a = null; try { a = JSON.parse(localStorage.getItem("fotoAntes") || "null"); } catch (x) {}
  if (!a || a.n !== n || Date.now() - a.t > 4 * 3600000 || Date.now() - a.t < 60000 || a.p == null || !d.m) return "";
  const dif = d.m.precio - a.p, mov = Math.abs(dif) < 0.3 * (d.m.atr || 0) ? "casi no se ha movido" : dif > 0 ? "subió" : "bajó";
  return `<div class="caja">🔁 <b>Tu análisis de las ${hora(a.t)}</b> decía «${esc(a.titulo)}». Desde entonces el precio ${mov}. ${a.tipo === d.tipo ? "El consejo sigue igual." : "El consejo cambió."}</div>`;
}
function pintarAnalisis(nuevo) {
  const sel = q("anMercado");
  anMercados();
  const el = q("anCuerpo");
  if (analisis && Date.now() - analisis.t > 10 * 60000) { analisis = null; el.innerHTML = ""; sel.value = ""; }   // ya no vale: toca otra foto
  if (!analisis) {
    if (!el.innerHTML) el.innerHTML = `${Mentor.tarjeta("foto")}<div class="caja"><h3>Antes de entrar, para y mira</h3>El mercado no siempre está en su mejor momento, y no siempre te da una oportunidad.
      Muchas veces el precio no está cerca del piso ni del techo. Operar es saber esperar el momento correcto, no entrar porque tienes ganas o porque quieres recuperar.</div>`;
    return;
  }
  const {lect: L, foto, quedan} = analisis, n = L.mercado;
  const cab = foto ? `<img class="an-foto" src="${foto}" alt="Tu foto">` : "", rest = quedan == null ? "" : `<p class="nota">Te quedan ${quedan} fotos hoy.</p>`;
  if (!L.es_grafico) { el.innerHTML = `${cab}<div class="aviso-imp">No veo un gráfico de precios en esta foto. Acércate, evita los reflejos y que se vea el nombre del mercado. También puedes subir una captura.</div>${rest}`; return; }
  const corr = foto ? `<label class="an-elige">${n === "no_se_ve" ? "No alcanzo a leer el mercado. ¿Cuál es?" : "¿Leí mal el mercado?"} <select id="anCorregir">${anOpciones(L.otc ? "" : n)}</select></label>` : "";
  if (n === "no_se_ve" && !L.otc) { el.innerHTML = cab + `<div class="aviso-imp">Falta saber qué mercado es.</div>` + corr + rest; return; }
  const d = dictamen(L), nombre = AN_CRIPTO.includes(n) || merc(n) ? n : L.mercado_escrito || "este mercado";
  const antes = anAntes(n, d);
  const no = [["Entrar solo por ganas o por desespero", "Si no hay señal, no hacer nada es una decisión, y muchas veces la mejor."],
    ["Entrar para recuperar lo que perdiste", "El mercado no sabe cuánto perdiste. La siguiente entrada no te debe nada."],
    ["Perseguir una vela que ya corrió", "Cuando la ves grande, el movimiento ya pasó."]];
  if (d.tipo === "si") no.unshift(["Entrar tarde", "La señal dura unos minutos. Después ya no es la misma."]);
  el.innerHTML = `<div class="an-dict ${d.tipo}"><b class="g">${esc(d.titulo)}</b>${esc(d.texto.replace(/m\.\./g, "m."))}</div>${Mentor.tarjeta(d.tipo === "si" ? (d.cripto ? "ahoraCripto" : "fotoSi") : d.tipo === "espera" ? "fotoEspera" : "fotoNo")}${antes}${cab}
    ${foto ? `<div class="caja"><h3>Lo que veo en tu foto</h3><b>${esc(nombre)}${L.otc ? " (OTC)" : ""}</b>${L.vela && L.vela !== "no_se_ve" ? ` · velas de ${esc(L.vela)}` : ""}
      ${(L.se_ve || []).length ? `<ul style="margin:6px 0 0;padding-left:20px">${L.se_ve.map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}</div>${corr}` : `<div class="seccion">${esc(nombre)}</div>`}
    <div class="caja guia"><h3>Qué esperar para entrar</h3>${anCuando(d, nombre)}</div>
    <div class="caja guia"><h3>Qué no hacer ahora</h3>${no.map(([a, b]) => `<div class="g-fila g-no"><span class="g-ico">✋</span><div><div class="g-si">${a}</div><div class="g-haz">${b}</div></div></div>`).join("")}</div>
    ${d.m && !L.otc ? `<div class="caja"><h3>Qué pasó antes cuando estaba así</h3>${anFilas(d)}</div>` : ""}
    <div class="caja"><h3>La paciencia también es operar</h3>El mercado no siempre da oportunidades. Haz la cuenta: si entras 100 veces al azar con pago de 85%, ganas unas 50 y pierdes unas 50.
      Recibes 50 × 0,85 = 42,5 y pierdes 50. <b>Terminas 7,5 apuestas abajo, aunque aciertes la mitad.</b> Entrar más veces no lo arregla.
      <br><br><b>Menos entradas, mejores momentos y siempre la misma cantidad pequeña</b>, 1 o 2% de tu saldo. Hasta nuestras mejores señales pierden unas 4 de cada 10,
      y es normal perder 5 seguidas alguna vez en 100 entradas. Si apuestas fuerte en la que «se ve segura», una sola racha te deja sin nada.</div>
    ${rest}<p class="nota">Solo análisis educativo. No es consejo financiero.</p>`;
  if (nuevo) el.scrollIntoView({behavior: "smooth", block: "start"});
  if (nuevo && d.m) localStorage.setItem("fotoAntes", JSON.stringify({n, t: Date.now(), p: d.m.precio, tipo: d.tipo, titulo: d.titulo}));
}

// ---------- navegación (con el botón atrás del teléfono) ----------
const PANTALLAS = ["inicio", "mercados", "proximas", "estrategias", "estrategia", "senal", "eficiencia", "descubrimientos", "cripto", "trades", "analisis", "aprender", "ajustes", "bonos", "perfil", "practica", "comunidad"];
// v31: 4 pestañas. Direcciones viejas siguen funcionando: resultados = eficiencia; 🎲 "Tengo ganas" se quitó (mismas señales que Inicio)
const ALIAS = {resultados: "eficiencia", impulso: "inicio"};
const PESTANA = {inicio: "inicio", mercados: "inicio", cripto: "inicio", proximas: "inicio", senal: "inicio", trades: "trades", analisis: "analisis",
  eficiencia: "trades", comunidad: "comunidad", estrategias: "aprender", estrategia: "aprender", descubrimientos: "aprender", aprender: "aprender", bonos: "bonos"};
const RAIZ = ["inicio", "mercados", "cripto", "trades", "analisis", "eficiencia", "aprender", "bonos", "comunidad"];   // sin botón ‹ atrás
function ruta() { return (location.hash.replace(/^#\/?/, "") || "inicio").split("/"); }
function ir(r) { location.hash = "#" + r; }
function mostrar() {
  const r = ruta(); if (ALIAS[r[0]]) r[0] = ALIAS[r[0]];
  const p = PANTALLAS.includes(r[0]) ? r[0] : "inicio";
  document.querySelectorAll(".pantalla").forEach(s => s.hidden = true);
  const el = p === "eficiencia" ? q("reg") : q("p-" + p);
  el.hidden = false;
  el.style.animation = "none"; void el.offsetWidth; el.style.animation = "";
  q("atras").hidden = RAIZ.includes(p) && !(p === "comunidad" && r[1]);
  document.querySelectorAll(".tabbar [data-tab]").forEach(b => b.classList.toggle("on", b.dataset.tab === PESTANA[p]));
  if (E && p === "senal") pintarSenal(decodeURIComponent(r[1] || ""));
  if (E && p === "estrategia") pintarEstrategia(r[1]);
  if (p === "descubrimientos" && !desc) cargarDesc().then(pintarDesc);
  if (p === "cripto") cargarCripto();
  if (p === "analisis") pintarAnalisis();
  if (p === "trades") { pintarTrades(); if (r[1]) { tradePendiente = decodeURIComponent(r[1]); abrirTradePendiente(); } }
  if (p === "senal" && (r[1] || "").startsWith("imp")) cargarImp();
  window.scrollTo(0, 0);
  if (p === "comunidad" && window.Muro && window.Muro.mostrar) window.Muro.mostrar();
  tic();
}
window.addEventListener("hashchange", mostrar);
window.Lector = {mostrar};                             // lo usa guia.js
q("atras").onclick = () => { if (history.length > 1) history.back(); else ir("inicio"); };
document.addEventListener("click", ev => {
  // lo que titila lleva directo a la operación del aviso, desde donde sea (los botones de adentro siguen funcionando)
  const t = ev.target.closest("[data-ir-titila]");
  if (t && !ev.target.closest("button:not([data-ir-titila]), [data-noesta], [data-seguir], [data-mostrar], [data-crop]")) {
    ev.preventDefault();
    const r = t.dataset.irTitila;
    if (r === "cripto#arriba") { if (ruta()[0] !== "cripto") ir("cripto"); window.scrollTo({top: 0, behavior: "smooth"}); }
    else ir(r);
    return;
  }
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
  for (const p of E.proximas.filter(p => !oculto(p.mercado) && !p.exnova_cerrado && !p.bloqueo)) {   // recordatorios con la app abierta (las notificaciones del servidor llegan aunque esté cerrada)
    const s = (T(p.entrada) - ahora) / 1000, r = "senal/" + encodeURIComponent(p.id);
    const txt = `${p.mercado} ${flecha(p.dir)} ${p.min} min · ${Math.round(p.pct)}%`;
    for (const [lim, nombre, t] of [[900, "15 min", "h15"], [300, "5 min", "h5"]]) {
      if (quiere(t) && s <= lim && s > lim - 60) recordar(p.id + "|" + lim, () => { sonar("previo"); toast(`⏰ En ${nombre}: ${txt}`, r); notificar(`⏰ En ${nombre}: ${p.mercado}`, txt, r, p.id + lim); });
    }
    if (quiere("senal") && s <= 60 && s > 0) recordar(p.id + "|60", () => { alarma(`🟢 Entra en 1 min: ${p.mercado}`, txt, r, "senal"); notificar(`🟢 Entra en 1 min: ${p.mercado}`, txt, r, p.id + "60"); });
  }
}
setInterval(tic, 500);
setInterval(() => { if (!document.hidden) titilar(); }, 5000);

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
  const suscrito = !window.OneSignal || OneSignal.User?.PushSubscription?.optedIn !== false;
  caja.hidden = Notification.permission === "granted" && suscrito;
  const t = caja.querySelector(".t");
  if (Notification.permission === "denied") {
    t.innerHTML = `<b>Las notificaciones están bloqueadas</b><br><span class='sub' style='margin:0'>Toca el candado 🔒 junto a la dirección (o Ajustes del teléfono → Notificaciones → ${MARCA.corto}) y permítelas. Sin eso no te llegan los avisos con la app cerrada.</span>`;
    q("btnNoti").hidden = true;
  } else if (Notification.permission === "granted" && !suscrito) {
    t.innerHTML = "<b>Falta un paso para recibir avisos</b><br><span class='sub' style='margin:0'>Este teléfono tiene permiso pero aún no está inscrito para recibir avisos con la app cerrada.</span>";
    q("btnNoti").hidden = false; q("btnNoti").textContent = "Inscribir";
  }
}
q("btnNoti").onclick = async () => {
  sonar();
  if (ONESIGNAL_APP_ID && window.OneSignal) {
    try { await OneSignal.Notifications.requestPermission(); } catch (x) {}
    try { if (Notification.permission === "granted") await OneSignal.User.PushSubscription.optIn(); } catch (x) {}
  }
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
        welcomeNotification: {title: MARCA.nombre, message: "¡Listo! Te avisaremos antes de cada oportunidad."}});
      window.OneSignal = OS; pintarNoti(); pintarEstadoAvisos(); sincronizarEtiquetas();
      // con la app abierta: el aviso que llega suena con su sonido y sale en grande
      OS.Notifications.addEventListener("foregroundWillDisplay", ev => {
        const n = ev.notification || {}, tipo = (n.additionalData || {}).tipo || "senal";
        const ruta = (n.launchURL || "").split("#")[1] || null;
        if (tipo === "cancela") { sonar("perdida"); toast("✋ " + (n.title || "Cancelada") + " · " + (n.body || ""), null); }
        else if (["ganada", "perdida", "senal", "cripto", "prepara"].includes(tipo)) alarma(n.title || "", n.body || "", ruta, tipo === "cripto" ? ((n.title || "").includes("Prepárate") ? "cerca" : "senal") : tipo === "prepara" ? "cerca" : tipo);
        else sonar(tipo === "prueba" ? "prueba" : "previo");
      });
      OS.User.PushSubscription.addEventListener("change", () => { pintarNoti(); pintarEstadoAvisos(); });
    } catch (x) { console.warn("OneSignal", x); }
  });
}
pintarNoti();

// estado de los avisos en este teléfono + botón de prueba
function pintarEstadoAvisos() {
  const el = q("estadoAvisos"); if (!el) return;
  const per = !("Notification" in window) ? "no" : Notification.permission;
  const ins = window.OneSignal ? OneSignal.User?.PushSubscription?.optedIn : null;
  const fila = (ok, txt) => `<div>${ok ? "✅" : "❌"} ${txt}</div>`;
  el.innerHTML = fila(sonido, "Sonido en la app " + (sonido ? "activado" : "apagado (toca 🔕 arriba)")) +
    fila(per === "granted", per === "granted" ? "Permiso de notificaciones" : per === "denied" ? "Notificaciones bloqueadas en este teléfono" : per === "no" ? (esIOS ? "En iPhone: instala la app y ábrela desde su ícono" : "Este navegador no tiene notificaciones") : "Falta dar permiso de notificaciones") +
    fila(ins === true, ins === true ? "Inscrito: te llegan con la app cerrada" : ins === false ? "No inscrito todavía para avisos con la app cerrada" : "Conectando con el servicio de avisos…") +
    fila(enAppInstalada, enAppInstalada ? "App instalada" : "Mejor instalada: los avisos llegan más seguros");
  const sw = q("tiposAvisos");
  if (sw && !sw.dataset.listo) {
    sw.dataset.listo = "1";
    sw.innerHTML = TIPOS_AV.map(([t, txt]) => `<label class="interruptor"><span>${txt}</span><input type="checkbox" data-av="${t}"><i></i></label>`).join("");
    sw.querySelectorAll("input").forEach(inp => {
      inp.checked = quiere(inp.dataset.av);
      inp.onchange = () => {
        localStorage.setItem("av_" + inp.dataset.av, inp.checked ? "1" : "0"); sincronizarEtiquetas();
        if (inp.checked) sonar({ganada: "ganada", perdida: "perdida", h15: "previo", h5: "previo"}[inp.dataset.av] || "prueba");
      };
    });
  }
}
q("btnProbar").onclick = async () => {
  if (!sonido) { sonido = true; localStorage.setItem("sonido", "1"); pintarSonido(); }
  alarma("🔔 Así suena una señal", "Si no escuchaste nada, sube el volumen del teléfono y quita el modo silencio.", null, "senal");
  if ("Notification" in window && Notification.permission === "granted") {
    try { const reg = await navigator.serviceWorker.ready;
      reg.showNotification(`🔔 Prueba de ${MARCA.nombre}`, {body: "Así te llega un aviso con la app cerrada.", icon: "ninja-192.png", badge: "ninja-insignia-96.png",
        tag: "prueba", renotify: true, requireInteraction: true, vibrate: [500, 150, 500, 150, 500], data: {url: location.pathname + "#inicio"}}); } catch (x) {}
  }
  ponerInsignia(1); setTimeout(() => { if (E) pintar(); else ponerInsignia(0); }, 8000);
  pintarEstadoAvisos();
};
q("btnProbarGano").onclick = () => alarma("🏆 ¡Ganada! Así suena", "Te avisa cuando una operación del registro gana.", null, "ganada");
pintarEstadoAvisos();

// ---------- arranque ----------
mostrar();
cargar();
if (sonidoImp) cargarImp();
setInterval(() => { if (!document.hidden) cargar(); }, 60000);
cargarCripto();
setInterval(() => { if (!document.hidden) cargarCripto(); }, 20000);
setInterval(() => { const p = ruta(); if (!document.hidden && (sonidoImp || p[0] === "impulso" || (p[0] === "senal" && (p[1] || "").startsWith("imp")))) cargarImp(); }, 60000);
document.addEventListener("visibilitychange", () => { if (!document.hidden) cargar(); });
// el registro de miembros avisa cuando se abre, para mostrar el % en vivo en Estrategias
setInterval(() => { try { if (typeof ops !== "undefined" && ops.length && q("nEf").textContent === "🔒") { q("nEf").textContent = ops.length; if (E) pintarEstrategias(); } } catch (x) {} }, 2000);
})();

// ---------- cuentas (solo si están encendidas) ----------
(function () {
  const conCuenta = () => {
    if (!window.Cuenta) return;
    document.querySelectorAll("[data-cuenta]").forEach(b => {
      b.hidden = false;
      b.onclick = () => { try { b.dataset.cuenta === "abrir" ? window.Cuenta.abrir() : window.Cuenta.comentar(); } catch (x) {} };
    });
  };
  conCuenta(); window.addEventListener("load", conCuenta);
})();

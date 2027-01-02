// Sonidos suaves al navegar, hechos en el navegador (sin archivos). Aparte de los avisos: se apagan solos en Ajustes.
// A propósito, ganar, perder o entrar a una señal no tiene sonido de premio aquí: solo se celebra anotar, aprender y participar.
(() => {
const app = window.sonidoApp, fila = document.getElementById("btnToques"), txt = document.getElementById("icoToques");
let on = localStorage.getItem("toques") !== "0", callado = 0, ultimoGesto = 0, sonado = null, cx = null, salida = null;
// salida de audio propia y con poca reserva: la normal puede tardar 300 ms en algunos Android. Los avisos siguen usando la suya, más segura.
function ctx() {
  if (!cx) cx = new (window.AudioContext || window.webkitAudioContext)({latencyHint: .01});
  if (cx.state !== "running") cx.resume().catch(() => {});
  return cx;
}
const activo = () => on && app.encendido() && !document.hidden && Date.now() >= callado;
function onda(f, a, vol, dur) {
  const o = cx.createOscillator(), g = cx.createGain(), fin = a + dur;
  o.frequency.value = f; g.gain.setValueAtTime(0, a); g.gain.linearRampToValueAtTime(vol, a + .004); g.gain.exponentialRampToValueAtTime(Math.min(.0005, vol / 2), fin);
  o.connect(g).connect(salida); o.start(a); o.stop(fin + .02);
}
// kalimba: tono redondo con dos brillos cortos encima
function nota(f, t, vol, dur) { for (const [m, v, d] of [[1, 1, 1], [3, .1, .3], [5.4, .05, .12]]) onda(f * m, cx.currentTime + t, vol * v, Math.max(.05, dur * d)); }
function preparar() { ctx(); if (!salida) { salida = cx.createGain(); salida.connect(cx.destination); } }
const TABS = {inicio: 392, trades: 440, analisis: 523.3, comunidad: 587.3, bonos: 659.3, aprender: 784};      // cada pestaña, su nota
const SONIDOS = {
  toque: () => nota(523.3, 0, .1, .16),
  pestana: t => nota(TABS[t] || 523.3, 0, .15, .45),
  volver: () => { nota(523.3, 0, .1, .18); nota(392, .07, .1, .28); },
  enciende: () => { nota(523.3, 0, .12, .2); nota(784, .08, .12, .4); },
  apaga: () => { nota(659.3, 0, .1, .18); nota(440, .08, .1, .3); },
  sirvio: () => { nota(784, 0, .12, .25); nota(1046.5, .07, .12, .5); },
  hecho: () => [523.3, 659.3, 784, 1046.5].forEach((f, i) => nota(f, i * .09, .14, i === 3 ? 1.1 : .5)),
};
function tocar(cual, dato) {
  if (!activo()) return;
  try { preparar(); SONIDOS[cual](dato); api.ultimo = cual; } catch (x) {}
}
// qué suena con cada botón; lo que no está aquí queda en silencio
function elegir(e) {
  if (e.closest("#alarma, #btnSonido, #btnToques, [disabled]")) return;
  const tab = e.closest(".tabbar [data-tab]"), util = e.closest("[data-m=util]");
  if (tab) return ["pestana", tab.dataset.tab];
  if (util) return [util.getAttribute("aria-pressed") === "true" ? "apaga" : "sirvio"];
  if (e.closest("#atras, .volver")) return ["volver"];
  if (e.closest("[data-ir], .btn-oro, .btn-linea, .prim, .fchip, .fila-ir, .icono-btn, .velitas, [role=tab]")) return ["toque"];
}
// las barras fijas no se pueden arrastrar: suenan apenas baja el dedo. El resto espera al toque, para no sonar al deslizar la pantalla.
document.addEventListener("pointerdown", ev => {
  sonado = null;
  if (!ev.isTrusted || !activo()) return;
  try { preparar(); onda(200, cx.currentTime, .00002, .05); } catch (x) { return; }      // despierta el parlante sin oírse
  const fijo = ev.target.closest(".tabbar button, .app-top button"), s = fijo && cx.state === "running" && elegir(ev.target);
  if (s) { sonado = fijo; tocar(...s); }
}, {capture: true, passive: true});
document.addEventListener("click", ev => {
  if (!ev.isTrusted) return;
  ultimoGesto = Date.now();
  const ya = sonado && sonado.contains(ev.target), s = !ya && elegir(ev.target); sonado = null;
  if (s) tocar(...s);      // aquí mismo, antes de que la app dibuje la pantalla nueva
}, true);
document.addEventListener("change", ev => { if (ev.isTrusted && ev.target.type === "checkbox") tocar(ev.target.checked ? "enciende" : "apaga"); }, true);
document.addEventListener("visibilitychange", () => { if (cx) (document.hidden ? cx.suspend() : ctx().resume()).catch(() => {}); });
const LOGROS = ["muro_publicar", "muro_responder", "anotar_practica", "anotar_aprendido", "guardar_perfil"];
const api = window.Toques = {ultimo: "", tocar,
  callar: () => { callado = Date.now() + 2500; api.ultimo = ""; if (salida) { salida.disconnect(); salida = null; } },      // lo llama sonar(): corta lo que suene, nada tapa una señal
  hecho: n => { if (LOGROS.includes(n) && Date.now() - ultimoGesto < 30000) tocar("hecho"); },          // lo llama cuenta.js cuando algo se guardó
  pintar: () => { fila.disabled = !app.encendido(); txt.textContent = on && app.encendido() ? "🎵 encendido" : "🔕 apagado"; }};
fila.onclick = () => { on = !on; localStorage.setItem("toques", on ? "1" : "0"); api.pintar(); tocar("enciende"); };
api.pintar();
})();

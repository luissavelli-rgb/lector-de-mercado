// Sonidos suaves al navegar, hechos en el navegador (sin archivos). Aparte de los avisos: se apagan solos en Ajustes.
// A propósito, ganar, perder o entrar a una señal no tiene sonido de premio aquí: solo se celebra anotar, aprender y participar.
(() => {
const app = window.sonidoApp, fila = document.getElementById("btnToques"), txt = document.getElementById("icoToques");
let on = localStorage.getItem("toques") !== "0", callado = 0, ultimoGesto = 0, pendiente = 0;
// cada timbre: [armónico, fuerza, duración]. "kalimba" = madera y metal, redondo; "cuerda" = koto, pulsado
const TIMBRES = {kalimba: [[1, 1, 1], [3, .1, .3], [5.4, .05, .12]], cuerda: [[1, .8, 1], [2, .32, .6], [3, .18, .4], [4, .08, .25]]};
function nota(f, t, vol, dur) {
  const c = app.ctx(), a = c.currentTime + .01 + t;
  for (const [m, v, d] of TIMBRES[api.timbre]) {
    const o = c.createOscillator(), g = c.createGain(), fin = a + Math.max(.05, dur * d);
    if (api.timbre === "cuerda") { o.detune.setValueAtTime(18, a); o.detune.linearRampToValueAtTime(0, a + .06); }
    o.frequency.value = f * m; g.gain.setValueAtTime(0, a); g.gain.linearRampToValueAtTime(vol * v, a + .006); g.gain.exponentialRampToValueAtTime(.0005, fin);
    o.connect(g).connect(c.destination); o.start(a); o.stop(fin + .02);
  }
}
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
  if (!on || !app.encendido() || document.hidden || Date.now() < callado) return;
  try { SONIDOS[cual](dato); api.ultimo = cual; } catch (x) {}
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
document.addEventListener("click", ev => {
  if (!ev.isTrusted) return;
  ultimoGesto = Date.now();
  const s = elegir(ev.target); if (!s) return;
  clearTimeout(pendiente); pendiente = setTimeout(() => tocar(...s), 0);      // si el mismo botón dispara un aviso, gana el aviso
}, true);
document.addEventListener("change", ev => {
  if (ev.isTrusted && ev.target.type === "checkbox") { const v = ev.target.checked; setTimeout(() => tocar(v ? "enciende" : "apaga"), 0); }
}, true);
const LOGROS = ["muro_publicar", "muro_responder", "anotar_practica", "anotar_aprendido", "guardar_perfil"];
const api = window.Toques = {timbre: "kalimba", ultimo: "", tocar,
  callar: () => { callado = Date.now() + 2500; },                                                     // lo llama sonar(): nada tapa una señal
  hecho: n => { if (LOGROS.includes(n) && Date.now() - ultimoGesto < 30000) tocar("hecho"); },          // lo llama cuenta.js cuando algo se guardó
  pintar: () => { fila.disabled = !app.encendido(); txt.textContent = on && app.encendido() ? "🎵 encendido" : "🔕 apagado"; }};
fila.onclick = () => { on = !on; localStorage.setItem("toques", on ? "1" : "0"); api.pintar(); tocar("enciende"); };
api.pintar();
})();

"use strict";
// Cuentas personales: entrada con Google solo para invitados, permiso de datos y registro de uso.
// Se carga después de cuenta-config.js. Si la configuración está incompleta no hace nada.
//   Cuenta.lista            promesa: se cumple cuando la persona ya puede usar la app
//   Cuenta.leer(archivo)    datos en vivo protegidos ("estado.json", "cripto.json"…)
//   Cuenta.evento(tipo, d)  anota uso; las secciones se anotan solas al cambiar de pantalla
//   Cuenta.abrir()          panel "Mi cuenta";  Cuenta.comentar()  "¿Qué te confundió?"
(() => {
const C = window.CUENTA_CONFIG || {}, R = C.responsable || {};
const activa = !!(C.url && C.llave && R.nombre && R.direccion && R.correo && R.telefono);
const api = window.Cuenta = {activa, yo: null, lista: null, evento() {}, abrir() {}, comentar() {},
  leer: async () => { throw new Error("cuentas_apagadas"); }};
if (!activa) { api.lista = Promise.resolve(null); return; }

const LIB = "supabase-2.121.0.js";
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const G = '<svg width="20" height="20" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.5 0 6.7 1.2 9.2 3.6l6.9-6.9C35.9 2.4 30.5 0 24 0 14.6 0 6.5 5.4 2.6 13.2l8 6.2C12.4 13.7 17.7 9.5 24 9.5z"/><path fill="#4285F4" d="M47 24.6c0-1.6-.2-3.1-.4-4.6H24v9h12.9c-.6 3-2.2 5.5-4.8 7.2l7.7 6C44.4 38 47 31.9 47 24.6z"/><path fill="#FBBC05" d="M10.5 28.6A14.5 14.5 0 0 1 9.5 24c0-1.6.3-3.2.8-4.6l-8-6.2A24 24 0 0 0 0 24c0 3.9.9 7.5 2.6 10.8z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.7-6c-2.2 1.5-4.9 2.3-8.2 2.3-6.3 0-11.6-4.2-13.5-9.9l-8 6.2C6.5 42.6 14.6 48 24 48z"/></svg>';
let sb = null, capa = null, listo;
api.lista = new Promise(r => { listo = r; });

function pantalla(html) {
  if (!capa) {
    capa = document.createElement("div"); capa.className = "cta-fondo";
    capa.setAttribute("role", "dialog"); capa.setAttribute("aria-modal", "true");
    document.body.appendChild(capa);
  }
  document.documentElement.style.overflow = "hidden";
  capa.innerHTML = `<div class="cta-caja"><img src="icono-192.png" alt="">${html}<div class="cta-error" role="alert"></div></div>`;
  return capa;
}
function cerrar() { if (capa) { capa.remove(); capa = null; } document.documentElement.style.overflow = ""; }
const el = s => capa.querySelector(s);
const error = t => { if (capa) el(".cta-error").textContent = t; };
const SIN_RED = "No hay conexión. Revisa tu internet y vuelve a intentar.";
async function rpc(nombre, datos) {
  const {data, error: e} = await sb.rpc(nombre, datos);
  if (e) throw Object.assign(new Error(e.message || "error"), {code: e.code});
  return data;
}
const recarga = () => location.reload();          // replace() con un #ancla no recargaría

// ---------- entrada ----------
function pedirEntrada(motivo) {
  pantalla(`<h1>Entra a Lector de Mercado</h1>
    <p>Por ahora solo entran personas invitadas. Usa la cuenta de Google con la que te invitaron.</p>
    <button class="cta-bt google" type="button">${G} Continuar con Google</button>
    <p><a href="privacidad.html">Privacidad: qué datos guardamos</a></p>`);
  if (motivo) error(motivo);
  el(".google").onclick = async ev => {
    ev.currentTarget.disabled = true;
    sessionStorage.setItem("cta_ruta", location.hash);       // volver a la misma pantalla después de Google
    const {error: e} = await sb.auth.signInWithOAuth({provider: "google",
      options: {redirectTo: location.origin + location.pathname, queryParams: {prompt: "select_account"}}});
    if (e) { error("No se pudo abrir Google. Intenta de nuevo."); if (capa) el(".google").disabled = false; }
  };
}
function sinInvitacion(correo) {
  pantalla(`<h1>Todavía no tienes invitación</h1>
    <p>Entraste como <b>${esc(correo)}</b>, y ese correo no está en la lista. Pide que lo agreguen a
    <a href="mailto:${esc(R.correo)}?subject=${encodeURIComponent("Quiero entrar a Lector de Mercado")}">${esc(R.correo)}</a>.</p>
    <button class="cta-bt otra" type="button">Usar otra cuenta</button>
    <button class="cta-bt linea revisar" type="button">Ya me invitaron: revisar</button>
    <button class="cta-bt peligro borrar" type="button">Borrar mis datos</button>`);
  el(".otra").onclick = salir;
  el(".revisar").onclick = recarga;
  el(".borrar").onclick = confirmarBorrado;
}
function pedirPermiso(yo) {
  pantalla(`<h1>Antes de empezar</h1>
    <p>Para darte acceso y mejorar la app guardamos:</p>
    <ul><li>Tu nombre y correo de Google.</li>
      <li>Cuándo entras, qué secciones, señales y trades abres, y qué avisos tienes encendidos.</li>
      <li>Los comentarios que nos escribas.</li></ul>
    <p>No guardamos tu cuenta de Exnova, tu saldo ni tu ubicación. Puedes borrar todo cuando quieras en "Mi cuenta".</p>
    <label class="cta-check"><input type="checkbox" id="ctaDatos"><span>Autorizo a ${esc(R.nombre)} a usar estos datos según la
      <a href="privacidad.html" target="_blank" rel="noopener">política de privacidad</a>.</span></label>
    <label class="cta-check"><input type="checkbox" id="ctaEdad"><span>Tengo 18 años o más.</span></label>
    <button class="cta-bt aceptar" type="button" disabled>Aceptar y entrar</button>
    <button class="cta-bt linea no" type="button">No acepto</button>`);
  const a = el("#ctaDatos"), b = el("#ctaEdad"), ok = el(".aceptar");
  a.onchange = b.onchange = () => { ok.disabled = !(a.checked && b.checked); };
  ok.onclick = async () => {
    ok.disabled = true;
    try { await rpc("aceptar_politica", {version_leida: yo.version, mayor_de_edad: b.checked}); recarga(); }
    catch (e) { ok.disabled = false; error(SIN_RED); }
  };
  el(".no").onclick = salir;
}
async function salir() {
  await mandar();
  try { await sb.auth.signOut({scope: "local"}); } catch (e) {}
  olvidar(); recarga();
}
function olvidar() {   // en un teléfono compartido no quedan las señales ni el código de miembros de la persona anterior
  ["cta_yo", "estado", "codigo", "codigoReal", "miembro"].forEach(k => localStorage.removeItem(k));
  sessionStorage.removeItem("codigo");
}
function confirmarBorrado() {
  pantalla(`<h1>¿Borrar tu cuenta?</h1>
    <p>Se borran tu correo, tu registro de uso, tus comentarios y tu invitación. No se puede deshacer, y para volver a entrar te tendrán que invitar otra vez.</p>
    <button class="cta-bt peligro si" type="button">Sí, borrar todo</button>
    <button class="cta-bt linea no" type="button">Cancelar</button>`);
  el(".no").onclick = () => api.yo ? cerrar() : recarga();
  el(".si").onclick = async ev => {
    ev.currentTarget.disabled = true; cola = [];
    try { await rpc("borrar_mi_cuenta"); }
    catch (e) {
      error(/ultimo_admin/.test(e.message) ? "Eres la única persona administradora: primero nombra a otra." : SIN_RED);
      el(".si").disabled = false; return;
    }
    try { await sb.auth.signOut({scope: "local"}); } catch (e) {}
    olvidar(); recarga();
  };
}

// ---------- panel ----------
api.abrir = () => {
  if (!api.yo) return;
  pantalla(`<h1>${esc(api.yo.nombre || "Mi cuenta")}</h1><p>${esc(api.yo.correo)}</p>
    ${api.yo.es_admin ? '<button class="cta-bt uso" type="button">Uso de la app e invitados</button>' : ""}
    <button class="cta-bt linea coment" type="button">¿Qué te confundió?</button>
    <button class="cta-bt linea fuera" type="button">Cerrar sesión</button>
    <button class="cta-bt peligro borrar" type="button">Borrar mi cuenta</button>
    <p><a href="privacidad.html">Privacidad</a></p>
    <button class="cta-bt volver" type="button">Volver a la app</button>`);
  if (api.yo.es_admin) el(".uso").onclick = () => { location.href = "uso.html"; };
  el(".coment").onclick = api.comentar;
  el(".fuera").onclick = salir;
  el(".borrar").onclick = confirmarBorrado;
  el(".volver").onclick = cerrar;
};
api.comentar = () => {
  if (!api.yo) return;
  const donde = seccion();
  pantalla(`<h1>¿Qué te confundió?</h1><p>Cuéntalo con tus palabras. Nos ayuda más que cualquier número.</p>
    <textarea maxlength="1000" aria-label="Tu comentario"></textarea>
    <button class="cta-bt enviar" type="button">Enviar</button>
    <button class="cta-bt linea volver" type="button">Volver a la app</button>`);
  el(".volver").onclick = cerrar;
  el(".enviar").onclick = async () => {
    const t = el("textarea").value.trim();
    if (!t) return error("Escribe algo primero.");
    el(".enviar").disabled = true;
    try {
      await rpc("enviar_comentario", {texto_comentario: t, en_pantalla: donde});
      pantalla('<h1>Gracias, ya lo recibimos</h1><button class="cta-bt volver" type="button">Volver a la app</button>');
      el(".volver").onclick = cerrar;
    } catch (e) {
      el(".enviar").disabled = false;
      error(/demasiados/.test(e.message) ? "Ya enviaste muchos hoy. Mañana puedes enviar más." : SIN_RED);
    }
  };
};

// ---------- uso ----------
let cola = [], visita = crypto.randomUUID(), oculta = 0;
const ruta = () => decodeURIComponent((location.hash || "").replace(/^#\/?/, "") || "inicio").split("/");
const seccion = () => ruta()[0].slice(0, 60);
api.evento = (tipo, detalle = "") => {
  if (!api.yo) return;
  cola.push({visita, tipo, detalle: String(detalle).slice(0, 60)});
  if (cola.length >= 25) mandar();
};
async function mandar() {
  if (!cola.length || !api.yo) return;
  const lote = cola.splice(0, 50);
  try { await rpc("registrar_uso", {lista: lote}); }
  catch (e) { if (!e.code) cola = lote.concat(cola).slice(-200); }   // sin red: se reintenta; si el servidor lo rechazó, no
}
const IGUALES = {eficiencia: "resultados", impulso: "inicio"};      // direcciones viejas de la misma pantalla
function anotarPantalla() {
  const [s, id] = ruta();
  // de una señal o un trade solo se anota la estrategia, no cuál operación fue
  if (id && s === "senal") api.evento("senal", id.split("|")[0]);
  else if (id && s === "trades") api.evento("trade", id.split("|")[0]);
  else api.evento("seccion", IGUALES[s] || s);
}
function anotarEntrada() {
  api.evento("entrada");
  const apagados = Object.keys(localStorage).filter(k => k.startsWith("av_") && localStorage.getItem(k) === "0").map(k => k.slice(3)).sort();
  const permiso = "Notification" in window ? Notification.permission : "no";
  api.evento("avisos", permiso + (apagados.length ? " sin:" + apagados.join(",") : ""));
  anotarPantalla();
}
function medir() {
  anotarEntrada();
  addEventListener("hashchange", anotarPantalla);
  setInterval(mandar, 15000);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) { oculta = Date.now(); mandar(); }
    else if (oculta && Date.now() - oculta > 30 * 60e3) { visita = crypto.randomUUID(); anotarEntrada(); }   // media hora fuera = otra visita
  });
}

// ---------- datos en vivo ----------
const guardados = {};
api.leer = async archivo => {
  const g = guardados[archivo];
  let r;
  try { r = await rpc("leer_datos", {nombre_archivo: archivo, ya_tengo: g ? g.actualizado : null}); }
  catch (e) { if (e.code === "42501") recarga(); throw e; }         // le quitaron la invitación
  if (!r) throw new Error("sin_datos");
  if (r.contenido) guardados[archivo] = {actualizado: r.actualizado, contenido: r.contenido};
  return guardados[archivo].contenido;
};
api.rpc = (n, d) => rpc(n, d);

// ---------- arranque ----------
async function arrancar() {
  pantalla("<p>Abriendo…</p>");
  try {
    if (!window.supabase) await new Promise((si, no) => {
      const s = document.createElement("script"); s.src = LIB; s.onload = si; s.onerror = no; document.head.appendChild(s);
    });
    sb = window.supabase.createClient(C.url, C.llave, {auth: {flowType: "pkce", detectSessionInUrl: true, persistSession: true},
      global: {fetch: (u, o = {}) => fetch(u, {...o, keepalive: String(u).includes("/rpc/registrar_uso")})}});
    const vuelve = new URLSearchParams(location.search);
    const {data: {session}} = await sb.auth.getSession();
    if (vuelve.has("code") || vuelve.has("error")) {
      history.replaceState(null, "", location.pathname + (sessionStorage.getItem("cta_ruta") || location.hash));
      sessionStorage.removeItem("cta_ruta");
      if (session) dispatchEvent(new HashChangeEvent("hashchange"));
    }
    if (!session) return pedirEntrada(vuelve.has("error") ? "No se completó la entrada con Google. Intenta de nuevo." : "");
    const yo = await rpc("mi_cuenta");
    const correo = session.user.email || "";
    if (!yo.invitado) { olvidar(); return sinInvitacion(correo); }
    if (!yo.acepto) return pedirPermiso(yo);
    api.yo = {...yo, correo};
    cerrar(); if (!window.CUENTA_SIN_MEDIR) medir(); listo(api.yo);
  } catch (e) {
    pantalla('<h1>No pudimos abrir tu cuenta</h1><button class="cta-bt otra" type="button">Intentar de nuevo</button>');
    error(SIN_RED); el(".otra").onclick = recarga;
  }
}
if (document.body) arrancar(); else addEventListener("DOMContentLoaded", arrancar);
})();

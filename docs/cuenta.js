"use strict";
// Cuentas personales: entrada con Google para quien tenga el enlace o la invitación, nombre de usuario, permiso de datos y registro de uso.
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
// El enlace para registrarse es la dirección de la app con ?i=CODIGO. Se guarda porque Google nos saca de la página.
const codigo = () => localStorage.getItem("cta_codigo") || "";
function pedirEntrada(motivo) {
  pantalla(`${codigo() ? `<h1>Crea tu cuenta en Lector de Mercado</h1>
    <p>Te invitaron. Entra con tu cuenta de Google y elige tu nombre de usuario. No creas otra contraseña. Aprobamos cada cuenta en un máximo de 24 horas.</p>` : `<h1>Entra a Lector de Mercado</h1>
    <p>Usa la cuenta de Google con la que te registraste. Si todavía no tienes cuenta, pide el enlace de invitación.</p>`}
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
  const viejo = !!codigo();
  pantalla(`<h1>${viejo ? "Este enlace ya no sirve" : "Te falta el enlace de invitación"}</h1>
    <p>Entraste como <b>${esc(correo)}</b>, y ese correo todavía no tiene cuenta.
      ${viejo ? "Pide uno nuevo a quien te invitó y pégalo aquí." : "Pega aquí el enlace que te enviaron para pedir tu cuenta."}</p>
    <label class="cta-campo">Enlace de invitación<input id="ctaEnlace" inputmode="url" autocapitalize="none" autocomplete="off" spellcheck="false"></label>
    <button class="cta-bt seguir" type="button">Continuar</button>
    <button class="cta-bt linea otra" type="button">Usar otra cuenta</button>
    <button class="cta-bt linea revisar" type="button">Ya me aprobaron: revisar</button>
    <button class="cta-bt peligro borrar" type="button">Borrar mis datos</button>`);
  el(".seguir").onclick = () => {
    const t = el("#ctaEnlace").value.trim(), c = (t.match(/[?&]i=([\w-]+)/) || t.match(/^([\w-]{6,40})$/) || [])[1];
    if (!c) return error("Ese no parece el enlace de invitación. Cópialo completo, tal como te llegó.");
    localStorage.setItem("cta_codigo", c); recarga();
  };
  el(".otra").onclick = salir;
  el(".revisar").onclick = recarga;
  el(".borrar").onclick = confirmarBorrado;
}
function esperando(yo) {
  pantalla(`<h1>Recibimos tu solicitud, ${esc(yo.usuario)}</h1>
    <p>Una persona la revisa. Tendrás respuesta en un máximo de 24 horas.</p>
    <p>No te llega un correo: vuelve a abrir la app y, si ya te aprobaron, entras directo.</p>
    <button class="cta-bt revisar" type="button">Ver si ya me aprobaron</button>
    <button class="cta-bt linea otra" type="button">Usar otra cuenta</button>
    <button class="cta-bt peligro borrar" type="button">Cancelar y borrar mis datos</button>`);
  el(".revisar").onclick = recarga;
  el(".otra").onclick = salir;
  el(".borrar").onclick = confirmarBorrado;
}
function pedirPermiso(yo) {
  pantalla(`<h1>${yo.usuario ? "Actualizamos la política de privacidad" : "Crea tu cuenta"}</h1>
    <label class="cta-campo">Nombre de usuario<input id="ctaUsuario" value="${esc(yo.usuario || "")}" maxlength="20" autocomplete="username"
      autocapitalize="none" spellcheck="false" aria-describedby="ctaAyuda"></label>
    <p id="ctaAyuda" class="cta-ayuda">De 3 a 20 letras sin tilde, números, punto o guion bajo.</p>
    <p>Para darte acceso y mejorar la app guardamos:</p>
    <ul><li>Tu nombre y correo de Google, y tu nombre de usuario.</li>
      <li>Cuándo entras, qué secciones, señales y trades abres, y qué avisos tienes encendidos.</li>
      <li>Los comentarios que nos escribas.</li>
      <li>Cuántas fotos analizas. La foto la lee una IA (Anthropic) y nosotros no la guardamos.</li></ul>
    <p>No guardamos tu cuenta de Exnova, tu saldo ni tu ubicación. Puedes borrar todo cuando quieras en "Mi cuenta".</p>
    <label class="cta-check"><input type="checkbox" id="ctaDatos"><span>Autorizo a ${esc(R.nombre)} a usar estos datos según la
      <a href="privacidad.html" target="_blank" rel="noopener">política de privacidad</a>.</span></label>
    <label class="cta-check"><input type="checkbox" id="ctaEdad"><span>Tengo 18 años o más.</span></label>
    <button class="cta-bt aceptar" type="button" disabled>${yo.usuario ? "Aceptar y entrar" : yo.invitado ? "Crear mi cuenta" : "Enviar solicitud"}</button>
    <button class="cta-bt linea no" type="button">No acepto</button>`);
  const a = el("#ctaDatos"), b = el("#ctaEdad"), n = el("#ctaUsuario"), ok = el(".aceptar");
  const usuario = () => n.value.trim().toLowerCase();
  a.onchange = b.onchange = n.oninput = () => { error(""); ok.disabled = !(a.checked && b.checked && /^[a-z0-9._]{3,20}$/.test(usuario())); };
  ok.onclick = async () => {
    ok.disabled = true;
    try {
      await rpc("registrarme", {codigo: codigo(), usuario_nuevo: usuario(), version_leida: yo.version, mayor_de_edad: b.checked});
      localStorage.removeItem("cta_codigo"); recarga();
    } catch (e) {
      ok.disabled = false;
      if (/usuario_ocupado/.test(e.message)) { error("Ese nombre de usuario ya está en uso. Prueba con otro."); n.focus(); }
      else if (e.code === "42501" || /version_vieja/.test(e.message)) recarga();      // el enlace o la política cambió mientras tanto
      else error(SIN_RED);
    }
  };
  el(".no").onclick = salir;
}
async function salir() {
  await mandar();
  try { await sb.auth.signOut({scope: "local"}); } catch (e) {}
  olvidar(); recarga();
}
function olvidar() {   // en un teléfono compartido no quedan las señales ni el código de miembros de la persona anterior
  ["cta_yo", "cta_codigo", "estado", "fotoAntes", "codigo", "codigoReal", "miembro"].forEach(k => localStorage.removeItem(k));
  sessionStorage.removeItem("codigo");
}
function confirmarBorrado() {
  pantalla(`<h1>¿Borrar tu cuenta?</h1>
    <p>Se borran tu correo, tu registro de uso, tu nombre de usuario y tus comentarios. No se puede deshacer, y para volver a entrar necesitarás un enlace de invitación.</p>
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
  pantalla(`<h1>${esc(api.yo.usuario || api.yo.nombre || "Mi cuenta")}</h1><p>${esc(api.yo.correo)}</p>
    ${api.yo.es_admin ? `<button class="cta-bt uso" type="button">Uso de la app y personas${api.yo.por_aprobar ? ` (${api.yo.por_aprobar} por aprobar)` : ""}</button>` : ""}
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
api.funcion = async (nombre, cuerpo) => {          // funciones del servidor, con la sesión de la persona
  const {data, error: e} = await sb.functions.invoke(nombre, {body: cuerpo});
  if (!e) return data;
  let codigo = "";
  try { codigo = (await e.context.json()).error; } catch (x) {}
  throw new Error(codigo || (e.context && e.context.status ? "no_disponible" : "sin_red"));
};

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
    if (vuelve.get("i")) {
      localStorage.setItem("cta_codigo", vuelve.get("i").slice(0, 40));
      history.replaceState(null, "", location.pathname + location.hash);
    }
    const {data: {session}} = await sb.auth.getSession();
    if (vuelve.has("code") || vuelve.has("error")) {
      history.replaceState(null, "", location.pathname + (sessionStorage.getItem("cta_ruta") || location.hash));
      sessionStorage.removeItem("cta_ruta");
      if (session) dispatchEvent(new HashChangeEvent("hashchange"));
    }
    if (!session) return pedirEntrada(vuelve.has("error") ? "No se completó la entrada con Google. Intenta de nuevo." : "");
    const yo = await rpc("mi_cuenta");
    const correo = session.user.email || "";
    if (yo.pendiente) { localStorage.removeItem("cta_codigo"); return esperando(yo); }
    if (!yo.invitado) {
      if (codigo() && await rpc("puedo_registrarme", {codigo: codigo()})) return pedirPermiso(yo);
      sinInvitacion(correo); return olvidar();
    }
    if (!yo.acepto || !yo.usuario) return pedirPermiso(yo);
    localStorage.removeItem("cta_codigo");
    api.yo = {...yo, correo};
    cerrar(); if (!window.CUENTA_SIN_MEDIR) medir(); listo(api.yo);
  } catch (e) {
    pantalla('<h1>No pudimos abrir tu cuenta</h1><button class="cta-bt otra" type="button">Intentar de nuevo</button>');
    error(SIN_RED); el(".otra").onclick = recarga;
  }
}
if (document.body) arrancar(); else addEventListener("DOMContentLoaded", arrancar);
})();

"use strict";
// Cuentas personales: entrada con Google, solicitud de acceso que aprueba una persona, nombre de usuario, permiso de datos y registro de uso.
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

function pantalla(html, escena) {
  if (!capa) {
    capa = document.createElement("div"); capa.className = "cta-fondo";
    capa.setAttribute("role", "dialog"); capa.setAttribute("aria-modal", "true");
    document.body.appendChild(capa);
  }
  document.documentElement.style.overflow = "hidden";
  capa.innerHTML = `<div class="cta-caja"><img${escena ? ' class="escena" src="ninja-escena.jpg"' : ' src="equipo-192.png"'} alt="">${html}<div class="cta-error" role="alert"></div></div>`;
  return capa;
}
function cerrar() { if (capa) { capa.remove(); capa = null; } document.documentElement.style.overflow = ""; }
const el = s => capa.querySelector(s);
const error = t => { const e = capa && el(".cta-error"); if (e) e.textContent = t; };
const SIN_RED = "No hay conexión. Revisa tu internet y vuelve a intentar.";
async function rpc(nombre, datos) {
  const {data, error: e} = await sb.rpc(nombre, datos);
  if (e) throw Object.assign(new Error(e.message || "error"), {code: e.code});
  return data;
}
const recarga = () => location.reload();          // replace() con un #ancla no recargaría

// ---------- entrada ----------
// El enlace de invitación es la dirección de la app con ?i=CODIGO. El código solo marca de dónde viene la solicitud: quien llega sin él
// también puede pedir su cuenta, y nadie entra hasta que la persona administradora lo aprueba.
const codigo = () => localStorage.getItem("cta_codigo") || "";
const refe = () => localStorage.getItem("cta_ref") || "";              // ?r=CODIGO: el enlace propio de un miembro
const ua = navigator.userAgent, esIOS = /iPhone|iPad|iPod/.test(ua) || (/Mac/.test(ua) && navigator.maxTouchPoints > 1);
// Google no deja entrar desde el navegador interno de otra app: hay que pasar al navegador del teléfono sin perder la invitación
const DENTRO = /FBAN|FBAV|FB_IAB|Instagram|WhatsApp|Line\/|TikTok|musical_ly|Snapchat|Telegram|; wv\)/i.test(ua);
function abrirAfuera() {
  const u = new URL(location.pathname, location.origin); if (codigo()) u.searchParams.set("i", codigo()); if (refe()) u.searchParams.set("r", refe());
  const sinEsquema = u.href.replace(/^https?:\/\//, "");
  pantalla(`<h1>Ábrelo en ${esIOS ? "Safari" : "Chrome"}</h1>
    <p>Estás dentro de otra app, y desde aquí Google no permite entrar.</p>
    <a class="cta-bt afuera" href="${esc(esIOS ? "x-safari-https://" + sinEsquema : `intent://${sinEsquema}#Intent;scheme=https;package=com.android.chrome;S.browser_fallback_url=${encodeURIComponent(u.href)};end`)}">Abrir en ${esIOS ? "Safari" : "Chrome"}</a>
    <p>Si el botón no hace nada, toca el menú <b>⋯</b> de arriba y elige <b>Abrir en ${esIOS ? "Safari" : "el navegador"}</b>.</p>`);
}
const P = {entrada: "aprobar", dias: 7, precio: "", ...C.prueba};
const directa = modo => modo === "todos" || (modo === "enlace" && !!codigo()) || (modo === "enlaces" && !!(codigo() || refe()));     // ¿empieza su prueba sin esperar aprobación?
// Qué es la app, antes de pedir nada. El ejemplo es un dibujo; las cifras salen de las pruebas de las estrategias (feed.py, ESTRATEGIAS).
const velas = [[92, 84, 96, 80], [84, 88, 92, 80], [88, 78, 92, 74], [78, 82, 86, 72], [82, 72, 86, 68], [72, 76, 80, 66], [76, 30, 80, 24], [30, 38, 42, 26], [38, 46, 50, 34], [46, 54, 58, 42]];
const DIBUJO = `<svg class="cta-graf" viewBox="0 0 300 112" role="img" aria-label="Dibujo de ejemplo: el precio sube de golpe, el bot avisa y luego el precio baja un poco">
  ${velas.map(([o, c, x, n], k) => `<g class="${c < o ? "sube" : "baja"}"><path d="M${22 + k * 28} ${n}V${x}"/><rect x="${14 + k * 28}" y="${Math.min(o, c)}" width="16" height="${Math.abs(o - c)}" rx="2"/></g>`).join("")}
  <path class="marca" d="M204 30H296"/><circle class="marca" cx="204" cy="30" r="5"/></svg>`;
const PRESENTA = () => `<section class="cta-pres">
  <div class="cta-ej"><small>Ejemplo inventado</small>${DIBUJO}<p><b>🔔 EUR/USD ⬇️ PUT 30 min</b>Subió de golpe. En casos parecidos, el precio suele devolver una parte.</p></div>
  <h2>Cómo funciona</h2>
  <ol><li><b>El bot mira el mercado por ti.</b> Revisa precios reales de monedas, oro y cripto cada pocos minutos.</li>
    <li><b>Te avisa al teléfono.</b> Te dice qué mercado, si espera que suba o baje, por cuánto tiempo y por qué.</li>
    <li><b>Tú decides.</b> Practicas en una cuenta demo y ves cómo terminó cada señal, también las que pierden.</li></ol>
  <h2>Lo que puedes esperar</h2>
  <div class="cta-barra" role="img" aria-label="De cada 100 señales, ganaron entre 54 y 58 y perdieron entre 42 y 46"><i></i><i></i><i></i></div>
  <p class="cta-pie"><span>Ganaron 54 a 58</span><span>Perdieron 42 a 46</span></p>
  <p>Es lo que pasó con cada 100 señales de nuestras estrategias en precios pasados. Para no perder dinero hay que acertar unas 54, así que <b>la ventaja es pequeña y puedes perder</b>. Lo que pasó antes no asegura lo que viene.</p>
  <h2>Lo que no hace</h2>
  <p>No opera por ti, no toca tu dinero y no promete ganancias. Es para aprender y practicar, no es consejo financiero. Solo para mayores de 18 años.</p>
  </section>`;
function pedirEntrada(motivo) {
  if (DENTRO) return abrirAfuera();
  const ya = directa(P.entrada);
  pantalla(`<div class="cta-marca">${MARCA.nombre}</div><h1>Espera en silencio. Entra con calma.</h1>
    <p>${codigo() || refe() ? `Te invitaron a ${MARCA.nombre}. ` : ""}Un bot vigila el mercado y te avisa cuándo mirar, con el porqué en palabras simples. Es para aprender y practicar.</p>
    ${PRESENTA()}
    <div class="cta-fijo"><p>${ya ? `<b>${P.dias} días gratis, sin tarjeta.</b>${P.precio ? ` Después costará ${P.precio} al mes, solo si quieres seguir.` : ""}` : "<b>¿Primera vez?</b> Pides acceso y te respondemos en un máximo de 24 horas."}</p>
    <button class="cta-bt google" type="button">${G} ${ya ? "Empezar gratis con Google" : "Continuar con Google"}</button>
    <div class="cta-error" role="alert"></div>
    <small>¿Ya tienes cuenta? Entra con el mismo botón. <a href="privacidad.html">Privacidad</a></small></div>`, true);
  if (motivo) error(motivo);
  el(".google").onclick = async ev => {
    ev.currentTarget.disabled = true;
    sessionStorage.setItem("cta_ruta", location.hash);       // volver a la misma pantalla después de Google
    const {error: e} = await sb.auth.signInWithOAuth({provider: "google",
      options: {redirectTo: location.origin + location.pathname, queryParams: {prompt: "select_account"}}});
    if (e) { error("No se pudo abrir Google. Intenta de nuevo."); if (capa) el(".google").disabled = false; }
  };
}
function sinAcceso(yo, correo) {
  pantalla(`<h1>${yo.fuera ? "Esta cuenta no tiene acceso" : "Ahora no recibimos personas nuevas"}</h1>
    <p>Entraste como <b>${esc(correo)}</b>. ${yo.fuera ? "Si crees que es un error, escríbele a la persona que te invitó." : "Escríbele a la persona que te invitó y vuelve a intentar más tarde."}</p>
    <button class="cta-bt otra" type="button">Usar otra cuenta</button>
    <button class="cta-bt linea revisar" type="button">Volver a intentar</button>
    <button class="cta-bt peligro borrar" type="button">Borrar mis datos</button>`);
  el(".otra").onclick = salir;
  el(".revisar").onclick = recarga;
  el(".borrar").onclick = confirmarBorrado;
}
const diasQueQuedan = hasta => Math.max(0, Math.ceil((Date.parse(hasta) - Date.now()) / 864e5));
const dias = n => `${n} ${n === 1 ? "día" : "días"}`;
function terminada(yo) {
  pantalla(`<h1>${yo.sigue ? "Gracias, ya lo sabemos" : "Tu prueba gratis terminó"}</h1>
    ${yo.sigue ? `<p>Te vamos a escribir para contarte cómo seguir. Todavía no te cobramos nada.</p>
      <p class="cta-espera" role="status"><span></span>Cuando te demos acceso otra vez, la app se abre sola.</p>`
    : `<p>Esperamos que te haya servido para aprender. Si quieres seguir, costará <b>${esc(P.precio)} al mes</b>.</p>
      <p>Toca el botón y te escribimos. Hoy no se cobra nada y no te compromete.</p>
      <button class="cta-bt sigo" type="button">Quiero seguir</button>`}
    <button class="cta-bt linea otra" type="button">Usar otra cuenta</button>
    <button class="cta-bt peligro borrar" type="button">Borrar mi cuenta</button>`);
  if (!yo.sigue) el(".sigo").onclick = async ev => {
    ev.currentTarget.disabled = true;
    try { await rpc("quiero_seguir"); terminada({...yo, sigue: true}); } catch (e) { error(SIN_RED); el(".sigo").disabled = false; }
  };
  else vigilar(r => r.terminada);
  el(".otra").onclick = salir;
  el(".borrar").onclick = confirmarBorrado;
}
function esperando(yo) {
  pantalla(`<h1>Recibimos tu solicitud, ${esc((yo.nombre || "").split(" ")[0] || yo.usuario)}</h1>
    <p>Ya no tienes que hacer nada más. Una persona la revisa y tendrás respuesta en un máximo de 24 horas.</p>
    <p class="cta-espera" role="status"><span></span>Cuando te aprueben, la app se abre sola en esta pantalla. Si la cierras, entras directo al volver.</p>
    <button class="cta-bt linea otra" type="button">Usar otra cuenta</button>
    <button class="cta-bt peligro borrar" type="button">Cancelar y borrar mis datos</button>`);
  el(".otra").onclick = salir;
  el(".borrar").onclick = confirmarBorrado;
  vigilar(r => r.pendiente);
}
function vigilar(sigueIgual) {          // mira cada tanto si ya tiene acceso y abre la app sola
  const pantallaEspera = el(".cta-espera"); let mirando = false;
  const mirar = async () => {
    if (!pantallaEspera.isConnected) { clearInterval(reloj); document.removeEventListener("visibilitychange", mirar); return; }
    if (document.hidden || mirando) return;
    mirando = true;
    try { if (!sigueIgual(await rpc("mi_cuenta"))) recarga(); } catch (e) {}      // sin red: se vuelve a mirar
    mirando = false;
  };
  const reloj = setInterval(mirar, window.CUENTA_ESPERA || 15000);
  document.addEventListener("visibilitychange", mirar);
}
function sugerirUsuario(nombre, correo) {
  const limpio = t => String(t || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim().replace(/\s+/g, ".").replace(/[^a-z0-9._]/g, "").replace(/^\.+/, "").slice(0, 20).replace(/\.+$/, "");
  return [limpio(nombre), limpio(correo.split("@")[0])].find(t => t.length >= 3) || "";
}
// Solicitud de alguien nuevo (con sus datos), o usuario y permiso de alguien que ya tiene acceso
function pedirPermiso(yo, persona) {
  const nueva = !yo.invitado, ya = nueva && directa(yo.prueba_entrada);
  pantalla(`<h1>${ya ? `Empieza tus ${P.dias} días gratis` : nueva ? "Pide tu acceso" : yo.usuario ? "Actualizamos la política de privacidad" : "Crea tu cuenta"}</h1>
    ${nueva ? `<p>Llena estos datos para saber quién eres. Solo los ve quien administra la app.</p>
    <label class="cta-campo">Tu nombre<input id="ctaNombre" value="${esc(persona.nombre)}" maxlength="80" autocomplete="name"></label>
    ${persona.invita ? `<p class="cta-invita">Te invitó <b>${esc(persona.invita)}</b></p>` : `<label class="cta-campo">¿Quién te invitó?<input id="ctaInvito" maxlength="80" autocomplete="off" autocapitalize="none" placeholder="Su código, su usuario o su nombre"></label>`}
    <label class="cta-campo">Tu WhatsApp <small>(opcional, para avisarte)</small><input id="ctaTel" type="tel" inputmode="tel" maxlength="24" autocomplete="tel" placeholder="300 123 4567"></label>` : ""}
    <label class="cta-campo">Nombre de usuario<input id="ctaUsuario" value="${esc(yo.usuario || sugerirUsuario(persona.nombre, persona.correo))}" maxlength="20" autocomplete="username"
      autocapitalize="none" spellcheck="false" aria-describedby="ctaAyuda"></label>
    <p id="ctaAyuda" class="cta-ayuda">Así te verás en la app. De 3 a 20 letras sin tilde, números, punto o guion bajo.</p>
    <details class="cta-datos"${nueva ? "" : " open"}><summary>Qué datos guardamos</summary>
    <ul><li>Tu nombre y correo de Google, y tu nombre de usuario.</li>
      <li>Si pides acceso: el nombre que escribes, quién te invitó, a quiénes invitas tú y tu WhatsApp, si lo das.</li>
      <li>Cuándo entras, qué secciones, señales y trades abres, y qué avisos tienes encendidos.</li>
      <li>Los comentarios que nos escribas.</li>
      <li>Tu perfil (foto y biografía, si las pones), tus lecciones, puntos y rango. Otros miembros ven tu perfil, tus puntos, tu rango y cuántos días has entrado.</li>
      <li>Lo que anotes en tu registro de práctica. Los demás miembros no lo ven.</li>
      <li>Lo que publiques en la comunidad: textos, respuestas, fotos y si la operación fue demo o real. Lo ven los demás miembros.</li>
      <li>Si estás en prueba gratis, hasta cuándo va.</li>
      <li>Cuántas fotos analizas. La foto la lee una IA (Anthropic) y nosotros no la guardamos.</li></ul>
    <p>No guardamos tu cuenta de Exnova, tu saldo ni tu ubicación. Puedes borrar todo cuando quieras en "Mi cuenta".</p></details>
    <label class="cta-check"><input type="checkbox" id="ctaDatos"><span>Autorizo a ${esc(R.nombre)} a usar estos datos según la
      <a href="privacidad.html" target="_blank" rel="noopener">política de privacidad</a>.</span></label>
    <label class="cta-check"><input type="checkbox" id="ctaEdad"><span>Tengo 18 años o más.</span></label>
    <button class="cta-bt aceptar" type="button">${ya ? "Empezar ahora" : nueva ? "Enviar solicitud" : yo.usuario ? "Aceptar y entrar" : "Crear mi cuenta"}</button>
    <button class="cta-bt linea no" type="button">No acepto</button>`);
  const v = id => el(id) ? el(id).value.trim().replace(/\s+/g, " ") : "", ok = el(".aceptar");
  const usuario = () => v("#ctaUsuario").toLowerCase();
  // qué falta, en orden: se dice al tocar el botón, en vez de dejarlo apagado sin explicar
  const falta = () => nueva && v("#ctaNombre").length < 3 ? ["#ctaNombre", "Escribe tu nombre."]
    : nueva && !persona.invita && v("#ctaInvito").length < 2 ? ["#ctaInvito", "Escribe quién te invitó, o cómo nos conociste."]
    : v("#ctaTel") && !/^\+?\d{7,15}$/.test(v("#ctaTel").replace(/[\s().-]/g, "")) ? ["#ctaTel", "Revisa tu WhatsApp: parece que le faltan o le sobran números."]
    : !/^[a-z0-9._]{3,20}$/.test(usuario()) ? ["#ctaUsuario", "El nombre de usuario lleva de 3 a 20 letras sin tilde, números, punto o guion bajo."]
    : !el("#ctaDatos").checked ? ["#ctaDatos", "Falta autorizar el uso de tus datos."]
    : !el("#ctaEdad").checked ? ["#ctaEdad", "La app es solo para mayores de 18 años."] : null;
  const avisa = (id, t) => { el(id).closest("label").after(el(".cta-error")); error(t); el(id).focus(); };      // el mensaje va junto al campo
  capa.oninput = () => error("");
  ok.onclick = async () => {
    const f = falta(); if (f) { avisa(f[0], f[1]); return; }
    ok.disabled = true; ok.after(el(".cta-error"));
    const datos = {codigo: codigo(), usuario_nuevo: usuario(), version_leida: yo.version, mayor_de_edad: el("#ctaEdad").checked};
    try {
      if (nueva) await rpc("solicitar", {...datos, nombre_nuevo: v("#ctaNombre"), quien_invito: persona.invita || v("#ctaInvito"), referido: persona.invita ? refe() : null, telefono_nuevo: v("#ctaTel").replace(/[\s().-]/g, "")});
      else await rpc("registrarme", datos);
      localStorage.removeItem("cta_codigo"); localStorage.removeItem("cta_ref"); recarga();
    } catch (e) {
      ok.disabled = false;
      if (/usuario_ocupado/.test(e.message)) {
        const n = el("#ctaUsuario"); n.value = usuario().slice(0, 17) + (10 + Math.floor(Math.random() * 90));
        avisa("#ctaUsuario", "Ese nombre de usuario ya está en uso. Te propongo este otro: puedes cambiarlo o enviar así.");
      } else if (/muchas_solicitudes/.test(e.message)) error("Hay muchas solicitudes en espera. Intenta más tarde o pide el enlace de invitación.");
      else if (e.code === "42501" || /version_vieja/.test(e.message)) recarga();      // cambió el acceso o la política mientras tanto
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
// en un teléfono compartido no quedan las señales ni el código de miembros de la persona anterior; la invitación sí, para usar otra cuenta de Google
function olvidar() {
  ["cta_yo", "estado", "fotoAntes", "codigo", "codigoReal", "miembro"].forEach(k => localStorage.removeItem(k));
  sessionStorage.removeItem("codigo");
  if ("caches" in window) caches.delete("caras").catch(() => {});
}
function confirmarBorrado() {
  pantalla(`<h1>¿Borrar tu cuenta?</h1>
    <p>Se borran tu correo, tu registro de uso, tu perfil, tus comentarios y todo lo que publicaste en la comunidad, con las respuestas que recibió. No se puede deshacer, y para volver a entrar tendrás que pedir acceso otra vez.</p>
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
    ${api.yo.prueba_hasta ? `<p>Prueba gratis: ${diasQueQuedan(api.yo.prueba_hasta) > 1 ? `te quedan ${dias(diasQueQuedan(api.yo.prueba_hasta))}` : "termina en menos de un día"}.</p>` : ""}
    ${api.yo.es_admin ? `<button class="cta-bt uso" type="button">Uso de la app y personas${api.yo.por_aprobar ? ` (${api.yo.por_aprobar} por aprobar)` : ""}</button>` : ""}
    <button class="cta-bt linea invitar" type="button">Invitar a alguien</button>
    <button class="cta-bt linea coment" type="button">¿Qué te confundió?</button>
    <button class="cta-bt linea fuera" type="button">Cerrar sesión</button>
    <button class="cta-bt peligro borrar" type="button">Borrar mi cuenta</button>
    <p><a href="privacidad.html">Privacidad</a></p>
    <button class="cta-bt volver" type="button">Volver a la app</button>`);
  if (api.yo.es_admin) el(".uso").onclick = () => { location.href = "uso.html"; };
  el(".invitar").onclick = api.invitar;
  el(".coment").onclick = api.comentar;
  el(".fuera").onclick = salir;
  el(".borrar").onclick = confirmarBorrado;
  el(".volver").onclick = cerrar;
};
api.invitar = async () => {
  if (!api.yo) return;
  pantalla('<h1>Invita a alguien</h1><p>Abriendo tu código…</p><button class="cta-bt volver" type="button">Volver a la app</button>');
  el(".volver").onclick = cerrar; const mia = capa.firstChild;
  let m; try { m = await rpc("mis_referidos"); } catch (e) { error(SIN_RED); return; }
  if (!mia.isConnected) return;                       // ya cerró o cambió de pantalla
  if (m.apagado) {
    pantalla(`<h1>Invita a alguien</h1><p>Tu enlace está apagado por ahora. Si crees que es un error, escríbele a quien administra la app.</p><button class="cta-bt linea volver" type="button">Volver a la app</button>`);
    el(".volver").onclick = cerrar; return;
  }
  const enlace = `${location.origin}${location.pathname}?r=${m.codigo}`;
  pantalla(`<h1>Invita a alguien</h1>
    <p>Envía tu enlace. Cuando esa persona se registre, queda anotado que la invitaste tú.</p>
    <label class="cta-campo">Tu enlace<input id="ctaMio" readonly value="${esc(enlace)}"></label>
    <button class="cta-bt compartir" type="button">${navigator.share ? "Enviar mi enlace" : "Copiar mi enlace"}</button>
    <p>Si te pregunta por un código, el tuyo es <b class="cta-codigo">${esc(m.codigo)}</b>. También sirve tu nombre de usuario.</p>
    <p>${m.pidieron ? `Se ${m.pidieron === 1 ? "registró 1 persona" : `registraron ${m.pidieron} personas`} con tu invitación. Con acceso hoy: ${m.activas}.` : "Todavía nadie se ha registrado con tu invitación."}</p>
    <p class="cta-ok" role="status"></p>
    <button class="cta-bt linea volver" type="button">Volver a la app</button>`);
  el(".volver").onclick = cerrar;
  el(".compartir").onclick = async () => {
    try {
      if (navigator.share) return await navigator.share({title: MARCA.nombre, text: `Te invito a probar ${MARCA.nombre}, una app para aprender a leer el mercado.`, url: enlace});
      await navigator.clipboard.writeText(enlace); el(".cta-ok").textContent = "Enlace copiado.";
    } catch (e) { if (e.name !== "AbortError") { el("#ctaMio").select(); el(".cta-ok").textContent = "Mantén presionado el enlace para copiarlo."; } }
  };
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
api.rpc = async (n, d) => { const r = await rpc(n, d); if (window.Toques) Toques.hecho(n); return r; };
// fotos de la comunidad: cajón privado "muro". El nombre nunca se repite, así que el teléfono puede guardarlas
api.subirFoto = async (nombre, archivo) => { const {error: e} = await sb.storage.from("muro").upload(nombre, archivo, {contentType: "image/jpeg", cacheControl: "31536000"}); if (e) throw e; };
api.foto = async nombre => { const {data, error: e} = await sb.storage.from("muro").download(nombre); if (e) throw e; return data; };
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
    if (vuelve.get("i") || vuelve.get("r")) {
      if (vuelve.get("i")) localStorage.setItem("cta_codigo", vuelve.get("i").slice(0, 40));
      if (vuelve.get("r")) localStorage.setItem("cta_ref", vuelve.get("r").slice(0, 40));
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
    const correo = session.user.email || "", g = session.user.user_metadata || {}, persona = {correo, nombre: g.full_name || g.name || ""};
    if (yo.pendiente) { localStorage.removeItem("cta_codigo"); return esperando(yo); }
    if (yo.terminada) { terminada(yo); return olvidar(); }
    if (!yo.invitado) {
      if (yo.abierto && !yo.fuera) {
        if (refe()) { persona.invita = await rpc("quien_invita", {codigo_de: refe()}); if (!persona.invita) localStorage.removeItem("cta_ref"); }
        return pedirPermiso(yo, persona);
      }
      sinAcceso(yo, correo); return olvidar();
    }
    if (!yo.acepto || !yo.usuario) return pedirPermiso(yo, persona);
    localStorage.removeItem("cta_codigo"); localStorage.removeItem("cta_ref");
    api.yo = {...yo, correo};
    cerrar(); if (!window.CUENTA_SIN_MEDIR) medir(); listo(api.yo);
    if (yo.prueba_hasta && diasQueQuedan(yo.prueba_hasta) <= 2 && typeof toast === "function") toast(`Tu prueba gratis termina en ${diasQueQuedan(yo.prueba_hasta) > 1 ? "2 días" : "menos de un día"}.`);
  } catch (e) {
    pantalla('<h1>No pudimos abrir tu cuenta</h1><button class="cta-bt otra" type="button">Intentar de nuevo</button>');
    error(SIN_RED); el(".otra").onclick = recarga;
  }
}
if (document.body) arrancar(); else addEventListener("DOMContentLoaded", arrancar);
})();

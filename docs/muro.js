"use strict";
// 👥 Comunidad: el muro donde los miembros publican operaciones y preguntas, se responden y se cuidan entre ellos.
// Lo que se puede ver, los límites y los permisos los decide la base (cuentas/muro.sql); aquí solo se dibuja.
// Direcciones: #comunidad · #comunidad/nueva · #comunidad/ID · #comunidad/revisar (equipo)
(() => {
window.Muro = {};                                                     // perfil.js abre un espacio para las publicaciones (#perfilMuro)
const q = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const rpc = (n, d) => window.Cuenta.rpc(n, d);
const aviso = t => { if (typeof window.toast === "function") window.toast(t); };
const ruta = () => (location.hash.replace(/^#\/?/, "") || "inicio").split("/");
const ir = r => { location.hash = "#" + r; };
const pl = (n, uno, varios) => `${n} ${n === 1 ? uno : varios}`;
const svg = (d, mas = "") => `<svg viewBox="0 0 24 24" aria-hidden="true"${mas}><path d="${d}"/></svg>`;
const I = {util: svg("M7 11l4-8c2 0 3 1 3 3l-1 4h6c1.5 0 2.3 1 2 2.5l-1.4 6.5c-.3 1.2-1 2-2.3 2H7M7 11v10H3V11z"), resp: svg("M4 5h16v11H10l-5 4v-4H4z"), mas: svg("M5 12h.01M12 12h.01M19 12h.01", ' class="puntos"'),
  foto: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 8h4l2-3h6l2 3h4v12H3z"/><circle cx="12" cy="13.5" r="3.7"/></svg>', fijo: svg("M9 3h6l-1 7 4 4H6l4-4zM12 14v7"), ok: svg("M5 13l4 4L19 7")};
const MALO = {con_contacto: "No se pueden poner teléfonos, correos ni enlaces. Así evitamos estafas.", sin_texto: "Escribe algo antes de publicar.", falta_cuenta: "Di si fue en demo o real, y cómo terminó.",
  demasiados: "Llegaste al límite de hoy. Mañana puedes seguir.", sin_foto: "La foto no llegó completa. Vuelve a elegirla.", no_existe: "Esto ya no está disponible.", es_tuya: "Esta la escribiste tú.",
  es_equipo: "A quien administra la app no se le puede bloquear.", ya_hay_dos: "Ya hay dos publicaciones fijadas. Quita una primero.", solo_equipo: "Solo el equipo puede hacer esto.", solo_admin: "Solo quien administra la app puede hacer esto.", foto_no_sube: "No se pudo subir la foto. Intenta de nuevo o publica sin ella."};
const error = e => MALO[Object.keys(MALO).find(k => String(e.message).includes(k))] || "No se pudo completar. Revisa tu internet y vuelve a intentar.";
function hace(c) {
  const m = Math.floor((Date.now() - Date.parse(c)) / 6e4);
  return m < 1 ? "Ahora" : m < 60 ? `Hace ${m} min` : m < 1440 ? `Hace ${Math.floor(m / 60)} h` : m < 10080 ? `Hace ${pl(Math.floor(m / 1440), "día", "días")}` : new Date(c).toLocaleDateString("es-CO", {day: "numeric", month: "short", year: "numeric"});
}

// ---------- estado ----------
let yo = null, filtro = "todo", lista = [], mas = false, leido = 0, alto = 0, turno = 0;
const cosas = new Map();                                              // "post:12" → lo último que mandó la base
const clave = (que, x) => `${que}:${x.id}`;
const guardar = (que, x) => { cosas.set(clave(que, x), x); return x; };
async function traerYo() { yo = await rpc("muro_yo"); numero(); return yo; }
function numero() {
  const n = yo ? yo.nuevas + yo.por_revisar : 0, t = q("tabMuro");
  t.textContent = n > 99 ? "99+" : n; t.hidden = !n;
  const r = q("muroRevisar"); r.hidden = !(yo && yo.modera); r.querySelector("b").textContent = yo ? yo.por_revisar || "›" : "";
  const m = q("muroNuevas"); m.textContent = yo && yo.nuevas ? yo.nuevas : "";
}

// ---------- caras: viajan aparte y se guardan en el teléfono hasta que la persona cambie su foto ----------
const caras = new Map();
const cajon = () => "caches" in window ? caches.open("caras").catch(() => null) : Promise.resolve(null);
const cara = (a, clase = "") => `<span class="mu-cara" data-cara="${esc(a.usuario || "")}" data-h="${esc(a.cara || "")}" data-clase="${clase}">${window.Perfil.cara({usuario: a.usuario, foto: caras.get(a.usuario + "/" + a.cara)}, clase)}</span>`;
async function ponerCaras(caja) {
  const faltan = new Map();
  caja.querySelectorAll("[data-h]").forEach(e => { if (e.dataset.h && !e.querySelector("img")) faltan.set(`${e.dataset.cara}/${e.dataset.h}`, e.dataset.cara); });
  if (!faltan.size) return;
  const c = await cajon(), pedir = [];
  for (const [k, u] of faltan) {
    if (caras.has(k)) continue;
    const r = c && await c.match("caras/" + k).catch(() => null);
    if (r) caras.set(k, await r.text()); else pedir.push([k, u]);
  }
  if (pedir.length) try {
    const fotos = await rpc("muro_caras", {de: pedir.map(x => x[1])});
    for (const [k, u] of pedir) if (fotos[u]) { caras.set(k, fotos[u]); if (c) c.put("caras/" + k, new Response(fotos[u])).catch(() => {}); }
  } catch (e) {}                                                      // sin red queda la inicial
  caja.querySelectorAll("[data-h]").forEach(e => { const f = caras.get(`${e.dataset.cara}/${e.dataset.h}`); if (f && !e.querySelector("img")) e.innerHTML = window.Perfil.cara({usuario: e.dataset.cara, foto: f}, e.dataset.clase); });
}

// ---------- fotos: se piden solo cuando van a verse ----------
const fotos = new Map(), listas = new Map();                          // listas: ya dibujadas una vez, con su tamaño, para que la página no salte al volver
const bajarFoto = n => { if (!fotos.has(n)) fotos.set(n, window.Cuenta.foto(n).then(b => URL.createObjectURL(b)).catch(e => { fotos.delete(n); throw e; })); return fotos.get(n); };
async function ponerFoto(e) {
  try { const u = await bajarFoto(e.dataset.foto), im = new Image(); im.alt = "Foto de la publicación. Toca para verla grande."; im.src = u; await im.decode(); im.width = im.naturalWidth; im.height = im.naturalHeight; listas.set(e.dataset.foto, im); e.replaceChildren(im.cloneNode()); }
  catch (x) { e.textContent = "No se pudo cargar la foto. Toca para intentar de nuevo."; }
}
const mirador = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { mirador.unobserve(x.target); ponerFoto(x.target); } }), {rootMargin: "300px"});
function vestir(caja) { ponerCaras(caja); caja.querySelectorAll(".mu-foto:not(:has(img))").forEach(e => mirador.observe(e)); }

// ---------- dibujar ----------
const RES = {gano: ["Ganó", "v"], perdio: ["Perdió", "r"], curso: ["En curso", "a"]};
const chipRango = r => r ? `<span class="rango r${+r.orden}">${esc(r.icono)} ${esc(r.nombre)}</span>` : "";
function autor(x, que) {
  const a = x.autor, quien = a.usuario ? `<button class="mu-quien" type="button" data-ir="perfil/${encodeURIComponent(a.usuario)}" aria-label="Ver el perfil de ${esc(a.usuario)}">${cara(a)}<span><b>${esc(a.usuario)}</b>${a.equipo ? '<span class="rango r5">Equipo</span>' : chipRango(a.rango)}<small>${hace(x.cuando)}</small></span></button>`
    : a.app ? `<div class="mu-quien"><img class="mu-app" src="icono-192.png" alt=""><span><b>Lector de Mercado</b><span class="rango r5">App</span><small>${hace(x.cuando)}</small></span></div>`
    : `<div class="mu-quien">${window.Perfil.cara({usuario: "·"})}<span><b>Exmiembro</b><small>${hace(x.cuando)}</small></span></div>`;
  return `<div class="mu-cab">${quien}<button class="mu-mas" type="button" data-m="menu" data-de="${clave(que, x)}" aria-label="Más opciones">${I.mas}</button></div>`;
}
const PORQUE = {primera: "El equipo la está revisando. Tu primera publicación siempre pasa por ahí.", palabras: "El equipo la revisa antes de que salga.", reportes: "Varias personas la reportaron. El equipo la está revisando.", equipo: "El equipo la ocultó. Solo la ves tú."};
const estado = x => x.mio && x.estado !== "visible" ? `<div class="mu-estado">${PORQUE[x.motivo] || PORQUE.palabras}</div>` : "";
const util = (x, que) => `<button type="button" class="mu-util" data-m="util" data-de="${clave(que, x)}" aria-pressed="${!!x.util}"${x.mio ? " disabled" : ""}>${I.util}<span>Me sirvió${x.utiles ? ` · ${x.utiles}` : ""}</span></button>`;
const chips = p => p.tipo === "operacion" ? `<div class="mu-chips"><span class="${p.cuenta}">${p.cuenta === "demo" ? "Demo" : "Dinero real"}</span><span class="${RES[p.resultado][1]}">${RES[p.resultado][0]}</span>${p.mercado ? `<span>${esc(p.mercado)}</span>` : ""}</div>` : p.tipo === "pregunta" ? '<div class="mu-chips"><span class="a">Pregunta</span></div>' : "";
const cuerpo = p => `${chips(p)}<p class="mu-texto">${esc(p.texto)}</p>${p.foto ? `<button type="button" class="mu-foto" data-m="foto" data-foto="${esc(p.foto)}">${listas.has(p.foto) ? listas.get(p.foto).outerHTML : "Cargando la foto…"}</button>` : ""}${/^leccion-\d+$/.test(p.enlace || "") ? `<a class="btn-linea ancho mu-leccion" href="https://luissavelli-rgb.github.io/velitas/${p.enlace}.html" target="_blank" rel="noopener">Abrir la lección</a>` : ""}`;
function tarjeta(p, entera) {
  guardar("post", p);
  return `<article class="mu-post${p.fijado ? " fijo" : ""}" data-tarjeta="${clave("post", p)}">${p.fijado ? `<div class="mu-fijo">${I.fijo} Fijado por el equipo</div>` : ""}${autor(p, "post")}${estado(p)}${cuerpo(p)}
    ${!entera && p.elegida ? `<button type="button" class="mu-elegida" data-ir="comunidad/${p.id}"><b>${I.ok} Le sirvió esta respuesta</b><span>${esc(p.elegida.texto)}</span></button>` : ""}
    <div class="mu-pie">${util(p, "post")}${entera ? "" : `<button type="button" data-ir="comunidad/${p.id}">${I.resp}<span>${p.nuevas ? `<b class="mu-nuevas">${pl(p.nuevas, "nueva", "nuevas")}</b>` : p.respuestas ? pl(p.respuestas, "respuesta", "respuestas") : "Responder"}</span></button>`}</div></article>`;
}
const fallo = otra => `<div class="vacio">No se pudo cargar. Revisa tu internet.<br><button class="btn-linea" type="button" data-m="${otra}" style="margin-top:10px">Volver a intentar</button></div>`;

// ---------- el muro ----------
const VACIO = {todo: "Todavía no hay publicaciones. Empieza tú: cuenta una operación en demo o haz una pregunta.", operacion: "Todavía nadie ha publicado una operación.", pregunta: "Todavía no hay preguntas. Si algo te confunde, pregúntalo.", mias: "Todavía no has publicado nada."};
function pintarMuro() {
  document.querySelectorAll("#muroFiltros [data-filtro]").forEach(b => { const si = b.dataset.filtro === filtro; b.classList.toggle("on", si); b.setAttribute("aria-pressed", si); });
  q("muroPosts").innerHTML = (lista.length ? lista.map(p => tarjeta(p)).join("") : `<div class="vacio">${VACIO[filtro]}</div>`) + (mas ? '<button class="btn-linea ancho" type="button" data-m="mas">Ver más</button>' : "");
  vestir(q("muroPosts"));
}
async function cargarMuro(seguir) {
  const t = ++turno;
  if (!seguir && !lista.length) q("muroPosts").innerHTML = '<div class="vacio">Cargando…</div>';
  try {
    const r = await rpc("muro", {filtro, antes: seguir ? Math.min(...lista.filter(p => !p.fijado || filtro !== "todo").map(p => p.id)) : null});
    if (t !== turno) return;
    lista = seguir ? [...lista, ...r.posts] : r.posts; mas = r.mas; leido = Date.now(); pintarMuro();
    if (filtro === "mias" && !seguir && yo && yo.nuevas) { await rpc("muro_visto"); yo.nuevas = 0; numero(); }
  } catch (e) { if (t === turno) { if (lista.length) { pintarMuro(); aviso(error(e)); } else q("muroPosts").innerHTML = fallo("otra"); } }
}
function elegirFiltro(f) { filtro = f; lista = []; mas = false; pintarMuro(); cargarMuro(); }

// ---------- una publicación con sus respuestas ----------
const respuesta = (r, p) => { guardar("respuesta", r); const si = p.elegida && p.elegida.id === r.id;
  return `<article class="mu-resp${si ? " elegida" : ""}" data-tarjeta="${clave("respuesta", r)}">${si ? `<div class="mu-fijo">${I.ok} La que más le sirvió a quien preguntó</div>` : ""}${autor(r, "respuesta")}${estado(r)}<p class="mu-texto">${esc(r.texto)}</p>
    <div class="mu-pie">${util(r, "respuesta")}${p.mio && p.tipo === "pregunta" && !r.mio ? `<button type="button" data-m="elegir" data-de="${clave("respuesta", r)}">${I.ok}<span>${si ? "Quitar" : "Elegir esta"}</span></button>` : ""}</div></article>`; };
async function abrirPost(id, abajo) {
  const aqui = location.hash, antes = q("muroTexto") ? q("muroTexto").value : "";
  if (!abajo) q("muroHoja").innerHTML = '<div class="vacio">Cargando…</div>';
  let p; try { p = await rpc("muro_post", {cual: id}); } catch (e) { if (location.hash === aqui) { if (abajo) aviso(error(e)); else q("muroHoja").innerHTML = fallo("otra"); } return; }
  if (location.hash !== aqui) return;
  if (!p) { q("muroHoja").innerHTML = '<div class="vacio">Esta publicación ya no está.<br><button class="btn-linea" type="button" data-ir="comunidad" style="margin-top:10px">Ver la comunidad</button></div>'; return; }
  const k = lista.findIndex(x => x.id === p.id); if (k >= 0) { lista[k] = {...p, lista: undefined, nuevas: 0}; }
  q("muroHoja").innerHTML = `${tarjeta(p, true)}<div class="seccion">${p.lista.length ? pl(p.lista.length, "respuesta", "respuestas") : "Sin respuestas todavía"}</div><div class="mu-lista">${p.lista.map(r => respuesta(r, p)).join("")}</div>
    ${p.estado === "visible" ? `<form class="mu-responder" id="muroResponder"><div class="error" role="alert"></div><div><textarea id="muroTexto" rows="1" maxlength="600" aria-label="Tu respuesta" placeholder="Escribe una respuesta…"></textarea><button class="btn-oro" type="submit">Enviar</button></div></form>` : ""}`;
  vestir(q("muroHoja"));
  if (p.nuevas && yo && p.nuevas >= yo.nuevas) rpc("muro_visto").then(() => { yo.nuevas = 0; numero(); }).catch(() => {});      // todo lo nuevo estaba aquí
  const f = q("muroResponder"); if (!f) return;
  const t = q("muroTexto"); if (!abajo) t.value = antes; t.oninput = () => { t.style.height = "auto"; t.style.height = Math.min(t.scrollHeight + 2, 150) + "px"; };
  if (abajo) { const u = q("muroHoja").querySelector(".mu-lista>:last-child"); if (u) u.scrollIntoView({block: "center"}); }
  f.onsubmit = async ev => {
    ev.preventDefault(); const b = f.querySelector("button"), e = f.querySelector(".error"); e.textContent = "";
    if (!t.value.trim()) { e.textContent = "Escribe algo primero."; t.focus(); return; }
    if (!await reglas()) return;
    b.disabled = true;
    try { const r = await rpc("muro_responder", {en: id, texto_de: t.value}); if (location.hash === aqui) await abrirPost(id, true); aviso(r.estado === "visible" ? "Respuesta publicada." : "El equipo la revisa antes de que salga."); }
    catch (x) { b.disabled = false; e.textContent = error(x); }
  };
}

// ---------- publicar ----------
let taller = null;                                                    // el formulario se conserva si la persona sale y vuelve
const uno = (nombre, ops) => `<div class="mu-uno">${ops.map(([v, t], i) => `<label><input type="radio" name="${nombre}" value="${v}"${nombre === "tipo" && !i ? " checked" : ""}><span>${t}</span></label>`).join("")}</div>`;
function hacerTaller() {
  const f = document.createElement("form"); f.className = "pf-form mu-nueva"; f.noValidate = true;
  f.innerHTML = `<div class="tit">Nueva publicación</div>
    <fieldset><legend>¿Qué vas a publicar?</legend>${uno("tipo", [["operacion", "Operación"], ["pregunta", "Pregunta"], ["comentario", "Comentario"]])}</fieldset>
    <div data-op><fieldset><legend>¿Con qué cuenta?</legend>${uno("cuenta", [["demo", "Demo"], ["real", "Dinero real"]])}</fieldset>
      <fieldset><legend>¿Cómo terminó?</legend>${uno("resultado", [["gano", "Ganó"], ["perdio", "Perdió"], ["curso", "En curso"]])}</fieldset>
      <label>Mercado (si quieres)<input name="mercado" maxlength="20" list="muroMercados" autocomplete="off" placeholder="EUR/USD"></label><datalist id="muroMercados">${[...q("anMercado").options].filter(o => o.value).map(o => `<option value="${esc(o.value)}">`).join("")}</datalist></div>
    <label><span data-que></span><textarea name="texto" maxlength="1000" rows="4"></textarea></label>
    <div class="mu-sube"><label class="btn-linea">${I.foto}<span>Agregar una foto</span><input type="file" accept="image/*"></label></div>
    <div class="mu-tapar" hidden><p>¿Se ve tu saldo, tu nombre o tu correo? <b>Pasa el dedo por encima para taparlo.</b></p><canvas aria-label="Tu foto. Arrastra para tapar una parte."></canvas>
      <div class="fila-btn"><button class="btn-linea" type="button" data-tapa="deshacer" disabled>Deshacer</button><button class="btn-linea" type="button" data-tapa="quitar">Quitar la foto</button></div></div>
    <p class="nota">No pongas teléfonos, enlaces ni montos de dinero. La ven los demás miembros. <button type="button" class="mu-enlace" data-m="reglas">Ver las reglas</button></p>
    <div class="error" role="alert"></div><button class="btn-oro ancho" type="submit">Publicar</button>`;
  const e = s => f.querySelector(s), v = n => f.elements[n].value, mal = t => { e(".error").textContent = t; };
  let imagen = null, tapas = [], subida = null;
  const lz = e("canvas"), c = lz.getContext("2d");
  const TEXTO = {operacion: ["¿Qué pasó y qué aprendiste?", "Entré tarde, cuando la vela ya iba muy arriba. La próxima vez espero el cierre."], pregunta: ["Tu pregunta", "¿Por qué la señal dice «prepárate» y después se cancela?"], comentario: ["Tu comentario", "Hoy decidí esperar y me ahorré una entrada mala."]};
  const tipo = () => { const t = v("tipo"); e("[data-op]").hidden = t !== "operacion"; e("[data-que]").textContent = TEXTO[t][0]; f.elements.texto.placeholder = TEXTO[t][1]; }; tipo();
  f.onchange = ev => { if (ev.target.name === "tipo") tipo(); mal(""); };
  const pintar = () => { c.drawImage(imagen, 0, 0, lz.width, lz.height); c.fillStyle = "#000"; for (const [x, y, w, h] of tapas) c.fillRect(x, y, w, h); e("[data-tapa=deshacer]").disabled = !tapas.length; subida = null; };
  e("[type=file]").onchange = async ev => {
    const a = ev.target.files[0]; ev.target.value = ""; if (!a) return; mal("");
    const u = URL.createObjectURL(a);
    try {
      const im = new Image(); im.src = u; await im.decode(); const k = Math.min(1, 1080 / Math.max(im.naturalWidth, im.naturalHeight));
      lz.width = Math.round(im.naturalWidth * k); lz.height = Math.round(im.naturalHeight * k);
      imagen = document.createElement("canvas"); imagen.width = lz.width; imagen.height = lz.height; const d = imagen.getContext("2d"); d.fillStyle = "#fff"; d.fillRect(0, 0, lz.width, lz.height); d.drawImage(im, 0, 0, lz.width, lz.height);
      tapas = []; pintar(); e(".mu-tapar").hidden = false; e(".mu-sube span").textContent = "Cambiar la foto";
    } catch (x) { mal("No pude abrir esa foto. Prueba con otra."); } finally { URL.revokeObjectURL(u); }
  };
  e("[data-tapa=deshacer]").onclick = () => { tapas.pop(); pintar(); };
  e("[data-tapa=quitar]").onclick = () => { imagen = null; subida = null; e(".mu-tapar").hidden = true; e(".mu-sube span").textContent = "Agregar una foto"; };
  let desde = null;                                                   // arrastrar dibuja un cuadro negro, ya dentro de la foto que se sube
  const punto = ev => { const r = lz.getBoundingClientRect(); return [(ev.clientX - r.left) * lz.width / r.width, (ev.clientY - r.top) * lz.height / r.height]; };
  lz.onpointerdown = ev => { lz.setPointerCapture(ev.pointerId); desde = punto(ev); tapas.push([...desde, 0, 0]); };
  lz.onpointermove = ev => { if (!desde) return; const [x, y] = punto(ev), g = lz.width / 14;      // mínimo un dedo de alto: una pasada recta también tapa
    tapas[tapas.length - 1] = [Math.min(x, desde[0]), Math.min(y, desde[1]) - (Math.abs(y - desde[1]) < g ? g / 2 : 0), Math.abs(x - desde[0]), Math.max(Math.abs(y - desde[1]), g)]; pintar(); };
  lz.onpointerup = lz.onpointercancel = () => { if (!desde) return; desde = null; if (tapas.at(-1)[2] < 6) tapas.pop(); pintar(); };
  const archivo = async () => { for (const k of [.82, .7, .55, .4, .25]) { const b = await new Promise(r => lz.toBlob(r, "image/jpeg", k)); if (b && b.size <= 390000) return b; } throw new Error("foto_no_sube"); };
  f.onsubmit = async ev => {
    ev.preventDefault(); mal(""); const op = v("tipo") === "operacion", b = e("[type=submit]");
    if (op && !(v("cuenta") && v("resultado"))) return mal(MALO.falta_cuenta);
    if (!v("texto").trim()) { mal(MALO.sin_texto); f.elements.texto.focus(); return; }
    if (!await reglas()) return;
    b.disabled = true; b.textContent = "Publicando…";
    try {
      if (imagen && !subida) { const n = crypto.randomUUID() + ".jpg"; await window.Cuenta.subirFoto(n, await archivo()).catch(() => { throw new Error("foto_no_sube"); }); subida = n; }
      const r = await rpc("muro_publicar", {tipo_de: v("tipo"), texto_de: v("texto"), cuenta_de: op ? v("cuenta") : null, resultado_de: op ? v("resultado") : null, mercado_de: op ? v("mercado") : "", foto_de: imagen ? subida : null});
      taller = null; filtro = "todo"; lista = []; leido = 0;
      if (ruta()[1] === "nueva") { history.replaceState(null, "", "#comunidad"); window.Lector.mostrar(); }
      aviso(r.estado === "visible" ? "¡Publicado!" : r.motivo === "primera" ? "Recibida. La primera publicación la revisa el equipo antes de salir." : "Recibida. El equipo la revisa antes de que salga.");
    } catch (x) { mal(error(x)); b.disabled = false; b.textContent = "Publicar"; }
  };
  return f;
}

// ---------- ventanas: reglas, opciones, reportar, bloqueados ----------
function ventana(html, clase = "") {
  const d = document.createElement("dialog"); d.className = "mu-dialogo " + clase; d.innerHTML = html;
  document.body.appendChild(d); d.onclose = () => d.remove(); d.onclick = ev => { if (ev.target === d || ev.target.closest("[data-cerrar]")) d.close(); };
  d.showModal(); return d;
}
const cerrar = '<button class="btn-linea ancho" type="button" data-cerrar>Cerrar</button>';
const REGLAS = [["Di si es demo o dinero real", "Siempre, en cada operación que publiques."], ["Muestra también las pérdidas", "Publicar solo las ganadas engaña a los demás."], ["No prometas ganancias", "Nadie puede asegurar que una operación va a ganar."],
  ["No ofrezcas manejar dinero", "Ni pidas prestado, ni vendas señales o cursos. Quien lo haga sale de la app."], ["Cuida tus datos", "Sin teléfonos, enlaces, saldos ni documentos."], ["Trata bien a quien pregunta", "Aquí todos estamos aprendiendo."]];
function verReglas(aceptar) {                                         // con aceptar, devuelve si las aceptó
  return new Promise(fin => {
    const d = ventana(`<h2>Reglas de la comunidad</h2>${aceptar ? "<p>Las aceptas una vez, antes de escribir por primera vez.</p>" : ""}<ol>${REGLAS.map(([a, b]) => `<li><b>${a}</b>${b}</li>`).join("")}</ol>
      <div class="aviso-imp"><b>El equipo nunca te va a pedir dinero ni claves.</b> Si alguien lo hace en nuestro nombre, repórtalo.</div><div class="error" role="alert"></div>
      ${aceptar ? '<button class="btn-oro ancho" type="button" data-si>Entendido, las acepto</button><button class="btn-linea ancho" type="button" data-cerrar>Ahora no</button>' : cerrar}`);
    let si = false; d.addEventListener("close", () => fin(si));
    if (aceptar) d.querySelector("[data-si]").onclick = async ev => { ev.target.disabled = true; try { await rpc("muro_reglas"); yo.reglas = true; si = true; d.close(); } catch (e) { ev.target.disabled = false; d.querySelector(".error").textContent = error(e); } };
  });
}
async function reglas() {
  try { if (!yo) await traerYo(); } catch (e) { aviso(error(e)); return false; }
  return yo.reglas || verReglas(true);
}
// quita de la pantalla algo que ya no debe verse
function quitar(k) {
  const [que, id] = k.split(":"); lista = lista.filter(p => que !== "post" || p.id !== +id);
  if (que === "post" && ruta()[0] === "comunidad" && ruta()[1] === id) { leido = 0; history.replaceState(null, "", "#comunidad"); window.Lector.mostrar(); return; }
  document.querySelectorAll(`[data-tarjeta="${k}"]`).forEach(e => e.remove());
}
function opciones(k) {
  const x = cosas.get(k), [que, id] = k.split(":"), a = x.autor.usuario, esto = que === "post" ? "publicación" : "respuesta", ajeno = !x.mio, f = (c, t, rojo) => `<button type="button" data-o="${c}"${rojo ? ' class="rojo"' : ""}>${t}</button>`;
  const ventanaDe = ventana(`<div class="mu-ops">${ajeno ? f("reportar", `Reportar esta ${esto}`) : ""}${ajeno && a && !x.autor.equipo ? f("bloquear", `No quiero ver a ${esc(a)}`) : ""}
    ${que === "post" && yo && yo.admin && x.estado === "visible" ? f("fijar", x.fijado ? "Dejar de fijar" : "Fijar arriba del muro") : ""}${ajeno && yo && yo.modera && x.estado === "visible" && (yo.admin || !x.autor.equipo) ? f("ocultar", `Ocultar esta ${esto} (equipo)`) : ""}
    ${x.mio || yo && yo.admin ? f("borrar", `Borrar esta ${esto}`, true) : ""}${ajeno && a && yo && yo.admin && !x.autor.equipo ? f("sacar", `Sacar a ${esc(a)} de la app`, true) : ""}</div><div class="error" role="alert"></div>${cerrar}`, "hoja");
  const hacer = async (b, fn) => { b.disabled = true; try { await fn(); ventanaDe.close(); } catch (e) { b.disabled = false; ventanaDe.querySelector(".error").textContent = error(e); } };
  const seguro = (b, t) => { if (b.dataset.seguro) return true; b.dataset.seguro = 1; b.textContent = t; return false; };
  ventanaDe.querySelectorAll("[data-o]").forEach(b => b.onclick = () => ({
    reportar: () => { ventanaDe.close(); reportar(k, esto); },
    bloquear: () => { ventanaDe.close(); bloquear(a); },
    fijar: () => hacer(b, async () => { await rpc("muro_fijar", {cual: +id, si: !x.fijado}); aviso(x.fijado ? "Ya no está fijada." : "Quedó fijada arriba del muro."); leido = 0; alCambiar(); }),
    ocultar: () => hacer(b, async () => { await rpc("muro_decidir", {que_es: que, cual_es: +id, accion: "ocultar"}); quitar(k); aviso("Oculta. Solo la ve quien la escribió."); }),
    borrar: () => seguro(b, "¿Seguro? Toca otra vez para borrar") && hacer(b, async () => { await rpc("muro_borrar", {que_es: que, cual_es: +id}); quitar(k); aviso("Borrada."); }),
    sacar: () => seguro(b, `¿Sacar a ${a}? Pierde el acceso. Toca otra vez`) && hacer(b, async () => { await rpc("muro_sacar", {de: a}); refrescar(); aviso("Ya no tiene acceso, y lo que publicó dejó de verse."); }),
  })[b.dataset.o]());
}
const MOTIVOS = {dinero: "Ofrece manejar dinero o vende algo", promete: "Promete ganancias", engano: "Oculta que es demo o inventa resultados", insulto: "Insulta o acosa", otra: "Otra cosa"};
function reportar(k, esto) {
  const [que, id] = k.split(":"), d = ventana(`<form><h2>¿Qué pasa con esta ${esto}?</h2><div class="mu-motivos">${Object.entries(MOTIVOS).map(([v, t]) => `<label><input type="radio" name="motivo" value="${v}"><span>${t}</span></label>`).join("")}</div>
    <p class="nota">La otra persona no sabrá que fuiste tú.</p><div class="error" role="alert"></div><button class="btn-oro ancho" type="submit">Enviar reporte</button>${cerrar}</form>`);
  d.querySelector("form").onchange = () => { d.querySelector(".error").textContent = ""; };
  d.querySelector("form").onsubmit = async ev => {
    ev.preventDefault(); const m = ev.target.elements.motivo.value, e = d.querySelector(".error"), b = d.querySelector("[type=submit]");
    if (!m) { e.textContent = "Elige qué pasa."; return; }
    b.disabled = true;
    try { await rpc("muro_reportar", {que_es: que, cual_es: +id, motivo_de: m}); d.close(); quitar(k); aviso("Gracias. El equipo la va a revisar."); } catch (x) { b.disabled = false; e.textContent = error(x); }
  };
}
function bloquear(u) {
  const d = ventana(`<h2>¿No quieres ver a ${esc(u)}?</h2><p>Ni tú verás lo suyo, ni esa persona verá lo tuyo. No le avisamos. Puedes cambiarlo cuando quieras en Comunidad, botón ⋯.</p><div class="error" role="alert"></div><button class="btn-oro ancho" type="button" data-si>Sí, no quiero verla</button>${cerrar}`);
  d.querySelector("[data-si]").onclick = async ev => { ev.target.disabled = true; try { await rpc("muro_bloquear", {de: u, si: true}); d.close(); refrescar(); aviso("Listo. Ya no verás sus publicaciones."); } catch (e) { ev.target.disabled = false; d.querySelector(".error").textContent = error(e); } };
}
async function bloqueados() {
  let l; try { l = await rpc("muro_bloqueados"); } catch (e) { aviso(error(e)); return; }
  const d = ventana(`<h2>Personas que no quieres ver</h2>${l.length ? `<div class="mu-bloq">${l.map(u => `<div><b>${esc(u)}</b><button class="btn-linea" type="button" data-u="${esc(u)}">Volver a ver</button></div>`).join("")}</div>` : "<p>No has bloqueado a nadie.</p>"}<div class="error" role="alert"></div>${cerrar}`);
  d.querySelectorAll("[data-u]").forEach(b => b.onclick = async () => { b.disabled = true; try { await rpc("muro_bloquear", {de: b.dataset.u, si: false}); b.parentNode.remove(); leido = 0; } catch (e) { b.disabled = false; d.querySelector(".error").textContent = error(e); } });
  d.addEventListener("close", () => { if (!leido && !ruta()[1]) refrescar(); });
}
function masComunidad() {
  const d = ventana(`<div class="mu-ops"><button type="button" data-o="reglas">Reglas de la comunidad</button><button type="button" data-o="bloqueados">Personas que no quieres ver</button></div>${cerrar}`, "hoja");
  d.querySelectorAll("[data-o]").forEach(b => b.onclick = () => { d.close(); b.dataset.o === "reglas" ? verReglas() : bloqueados(); });
}

// ---------- el equipo ----------
const TITULO = {primera: "Primera publicación", palabras: "La app la detuvo por sus palabras", reportes: "Oculta por reportes"};
async function revisar() {
  const aqui = location.hash; q("muroHoja").innerHTML = '<div class="vacio">Cargando…</div>';
  let l; try { l = await rpc("muro_revisar"); } catch (e) { if (location.hash === aqui) q("muroHoja").innerHTML = `<div class="vacio">${error(e)}</div>`; return; }
  if (location.hash !== aqui) return;
  if (yo) { yo.por_revisar = l.length; numero(); }
  q("muroHoja").innerHTML = `<div class="tit">Por revisar</div><p class="sub">Solo lo ve el equipo. Lo más antiguo va primero.</p>${l.length ? "" : '<div class="vacio">No hay nada pendiente.</div>'}${l.map(({que, item: x, porque, reportes}) => { guardar(que, x); const k = clave(que, x), r = Object.entries(reportes), sigue = x.estado === "visible";
    return `<article class="mu-post" data-tarjeta="${k}"><div class="mu-fijo">${sigue ? "Reportada, todavía se ve" : TITULO[porque] || "En revisión"}${que === "respuesta" ? " · respuesta" : ""}</div>${autor(x, que)}${que === "post" ? cuerpo(x) : `<p class="mu-texto">${esc(x.texto)}</p>`}
      ${r.length ? `<ul class="mu-rep">${r.map(([m, n]) => `<li>${esc(MOTIVOS[m] || m)}: ${n}</li>`).join("")}</ul>` : ""}<div class="mu-decide"><button class="btn-oro" type="button" data-m="decidir" data-de="${k}" data-accion="mostrar">${r.length ? "Está bien, dejarla" : "Publicar"}</button><button class="btn-linea" type="button" data-m="decidir" data-de="${k}" data-accion="ocultar">${sigue ? "Ocultar" : "No publicar"}</button></div></article>`; }).join("")}`;
  vestir(q("muroHoja"));
}

// ---------- publicaciones dentro del perfil ----------
async function enPerfil(seguir) {
  const e = q("perfilMuro"); if (!e) return;
  const u = e.dataset.usuario, mio = window.Cuenta.yo && u === window.Cuenta.yo.usuario;
  if (!seguir) e.innerHTML = '<div class="vacio">Cargando…</div>';
  const boton = e.querySelector("[data-m=masPerfil]"); if (boton) boton.disabled = true;
  try {
    const r = await rpc("muro", {filtro: "todo", antes: seguir || null, de: u}); if (q("perfilMuro") !== e) return;
    if (boton) boton.remove();
    const h = r.posts.map(p => tarjeta(p)).join("") + (r.mas ? `<button class="btn-linea ancho" type="button" data-m="masPerfil" data-antes="${r.posts.at(-1).id}">Ver más</button>` : "");
    if (seguir) e.insertAdjacentHTML("beforeend", h);
    else e.innerHTML = (mio ? "" : '<div class="seccion">Publicaciones</div>') + (h || `<div class="vacio">${mio ? 'Todavía no has publicado nada.<br><button class="btn-oro" type="button" data-ir="comunidad/nueva" style="margin-top:10px">Publicar algo</button>' : "Todavía no hay publicaciones."}</div>`) + (mio ? "" : `<button class="confundio" type="button" data-m="bloquear" data-u="${esc(u)}">No quiero ver a esta persona</button>`);
    vestir(e);
  } catch (x) { if (q("perfilMuro") === e && !seguir) e.innerHTML = fallo("perfil"); else if (boton) { boton.disabled = false; aviso(error(x)); } }
}
function refrescar() { lista = []; leido = 0; if (ruta()[0] === "perfil") enPerfil(); else if (ruta()[1]) ir("comunidad"); else alCambiar(); }

// ---------- toques ----------
const HACER = {
  menu: b => opciones(b.dataset.de), reglas: () => verReglas(), mas: b => { b.disabled = true; cargarMuro(true); }, otra: () => { leido = 0; alCambiar(); }, perfil: () => enPerfil(), comunidad: masComunidad,
  masPerfil: b => enPerfil(+b.dataset.antes), bloquear: b => bloquear(b.dataset.u),
  foto: async b => { if (!b.querySelector("img")) return ponerFoto(b); ventana(`<img src="${await bajarFoto(b.dataset.foto)}" alt="Foto de la publicación"><button class="btn-oro" type="button" data-cerrar>Cerrar</button>`, "grande"); },
  util: async b => {
    const k = b.dataset.de, x = cosas.get(k), [que, id] = k.split(":"), si = !x.util, pinta = () => document.querySelectorAll(`.mu-util[data-de="${k}"]`).forEach(e => { e.outerHTML = util(x, que); });
    if (x.ocupado) return; x.ocupado = true; x.util = si; x.utiles += si ? 1 : -1; pinta();
    try { x.utiles = await rpc("muro_util", {que_es: que, cual_es: +id, si}); } catch (e) { x.util = !si; x.utiles += si ? -1 : 1; aviso(error(e)); }
    x.ocupado = false; pinta(); const l = lista.find(p => que === "post" && p.id === +id); if (l && l !== x) Object.assign(l, {util: x.util, utiles: x.utiles});
  },
  elegir: async b => { b.disabled = true; try { await rpc("muro_elegir", {respuesta_de: +b.dataset.de.split(":")[1]}); await abrirPost(+ruta()[1], false); } catch (e) { b.disabled = false; aviso(error(e)); } },
  decidir: async b => { const [que, id] = b.dataset.de.split(":"), caja = b.parentNode.querySelectorAll("button"); caja.forEach(x => { x.disabled = true; });
    try { await rpc("muro_decidir", {que_es: que, cual_es: +id, accion: b.dataset.accion}); leido = 0; await revisar(); } catch (e) { caja.forEach(x => { x.disabled = false; }); aviso(error(e)); } },
};
document.addEventListener("click", ev => {
  const b = ev.target.closest("[data-m]"); if (b) return HACER[b.dataset.m](b);
  const f = ev.target.closest("[data-filtro]"); if (f) return elegirFiltro(f.dataset.filtro);
  if (ev.target.closest("[data-ir]") && ruta()[0] === "comunidad" && !ruta()[1]) {
    alto = scrollY;                                                   // al volver, sigue donde iba
    if (ev.target.closest('.tabbar [data-tab="comunidad"]')) { window.scrollTo({top: 0, behavior: "smooth"}); cargarMuro(); traerYo().catch(() => {}); }      // tocar la pestaña otra vez trae lo nuevo
  }
}, true);

async function alCambiar() {
  const [s, x] = ruta(); if (s !== "comunidad") return;
  const hoja = !!x; q("muroInicio").hidden = hoja; q("muroHoja").hidden = !hoja;
  if (!hoja) {
    q("muroHoja").innerHTML = ""; q("muroYo").innerHTML = window.Perfil.cara({usuario: window.Cuenta.yo.usuario}); const mia = document.querySelector("#btnPerfil .cara"); if (mia) q("muroYo").innerHTML = mia.outerHTML;
    if (lista.length) { pintarMuro(); window.scrollTo(0, alto); }
    if (Date.now() - leido > 6e4) { cargarMuro(); traerYo().catch(() => {}); }
  } else if (x === "nueva") { taller ||= hacerTaller(); q("muroHoja").replaceChildren(taller); reglas().then(si => { if (!si && ruta()[1] === "nueva") ir("comunidad"); }); }
  else if (x === "revisar") revisar();
  else if (/^\d+$/.test(x)) { q("muroHoja").innerHTML = ""; abrirPost(+x); }
  else ir("comunidad");
}

if (window.Cuenta && window.Cuenta.lista) window.Cuenta.lista.then(cuenta => {
  if (!cuenta) return;
  q("muroSin").hidden = true;
  window.Muro.mostrar = alCambiar; addEventListener("perfil:listo", () => enPerfil());
  let visto = Date.now(); traerYo().catch(() => {}); alCambiar();
  document.addEventListener("visibilitychange", () => { if (document.hidden || Date.now() - visto < 12e4) return; visto = Date.now(); traerYo().catch(() => {}); });
});
})();

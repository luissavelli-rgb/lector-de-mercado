"use strict";
// Bonos por invitar, perfil (foto, nivel, rango, beneficios) y registro de práctica.
// Montos de los bonos: BONOS. Rangos, requisitos y beneficios: tabla "rangos" de la base; aquí solo se dibujan.
//   Perfil.ficha(p)   foto + usuario + rango de un miembro; al tocarla abre su perfil (la usará el muro)
(() => {
const q = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const SIN_RED = "No se pudo cargar. Revisa tu internet y vuelve a intentar.";
const rpc = (n, d) => window.Cuenta.rpc(n, d);
const plata = n => "$" + n.toLocaleString("es-CO").replace(/\s/g, ".");
const pl = (n, uno, varios) => `${n} ${n === 1 ? uno : varios}`;
const aviso = t => { if (typeof toast === "function") toast(t); };
const seccion = () => (location.hash.replace(/^#\/?/, "") || "inicio").split("/");

// ---------- bonos ----------
const BONOS = {porAmigo: 10000, gratis: 3, extra: {3: 0, 6: 35000, 9: 75000}, cada3: 40000};     // pesos al mes, mientras esos amigos sigan pagando
const extraDe = n => BONOS.extra[n] ?? BONOS.extra[9] + (n - 9) / 3 * BONOS.cada3;
const premio = n => n < BONOS.gratis ? `${plata(n * BONOS.porAmigo)} menos al mes` : extraDe(n) ? `App gratis + ${plata(extraDe(n))} al mes` : "App gratis";
const meta = n => (Math.floor(n / 3) + 1) * 3;                       // próxima meta de 3 en 3
// el enlace propio, para enviarlo desde Bonos y desde el perfil
const enlaceDe = codigo => `${location.origin}${location.pathname}?r=${encodeURIComponent(codigo)}`;
const invitacion = codigo => `Te invito a ${MARCA.nombre}, una app para aprender a leer el mercado y practicar en demo. Entra con mi enlace: ${enlaceDe(codigo)}`;
const cajaEnlace = codigo => !codigo ? '<div class="caja"><h3>Tu enlace para invitar</h3>Está apagado por ahora. Si crees que es un error, escríbele a quien administra la app.</div>' : `<div class="caja mi-enlace"><h3>Tu enlace para invitar</h3><input readonly value="${esc(enlaceDe(codigo))}" aria-label="Tu enlace para invitar">
  <a class="btn-oro ancho" href="https://wa.me/?text=${encodeURIComponent(invitacion(codigo))}" target="_blank" rel="noopener">Enviar por WhatsApp</a>
  <button class="btn-linea ancho" data-copiar type="button">Copiar mi enlace</button></div>`;
function activarEnlace(caja) {
  const b = caja.querySelector("[data-copiar]"), i = caja.querySelector(".mi-enlace input");
  if (b) b.onclick = async () => {
    try { await navigator.clipboard.writeText(i.value); b.textContent = "✓ Enlace copiado"; setTimeout(() => { b.textContent = "Copiar mi enlace"; }, 2500); }
    catch (e) { i.focus(); i.select(); aviso("Mantén presionado el enlace para copiarlo."); }
  };
}
function pintarBonos(m) {
  const codigo = m.apagado ? null : m.codigo;                        // la administración puede apagar el enlace de alguien
  const paga = m.pagan, hay = paga != null, n = paga || 0, sig = meta(n), base = sig - 3;      // "pagan" llega cuando existan los pagos
  const filas = [1, 2, 3, 6, 9, 12];
  q("bonosCuerpo").innerHTML = `
    <div class="hero bono-meta"><div class="etq">Tu próxima meta</div>
      <div class="que">${premio(sig)}</div>
      <div class="bono-amigos" role="img" aria-label="${n} de ${sig} amigos que pagan">${[0, 1, 2].map(k => `<i class="${base + k < n ? "si" : ""}"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-5 3.5-7 8-7s8 2 8 7"/></svg></i>`).join("")}<b>${n} de ${sig}</b></div>
      <div class="pie">${hay ? `Te ${sig - n === 1 ? "falta 1 amigo que pague" : `faltan ${sig - n} amigos que paguen`} su suscripción.${n ? ` Hoy tienes: ${premio(n).toLowerCase()}.` : ""}` : `Necesitas ${sig} amigos que paguen su suscripción.`}</div></div>
    ${hay ? "" : `<div class="aviso-imp"><b>Los bonos empiezan cuando abramos los pagos.</b> Hoy nadie paga todavía, así que aún no hay bonos ganados. Quienes invites desde ahora quedan anotados a tu nombre.</div>`}
    <div class="fila"><div class="dato"><span class="suave">Se registraron contigo</span><b>${m.pidieron}</b></div><div class="dato"><span class="suave">Tienen acceso hoy</span><b>${m.activas}</b></div></div>
    ${cajaEnlace(codigo)}
    ${codigo ? '<button class="btn-linea ancho" id="bonoTabla" type="button">Enviar la tabla de bonos</button>' : ""}
    <div class="seccion">Todas las metas</div>
    <div class="caja bono-lista">${filas.map(f => `<div class="${hay && f <= n ? "ok" : f === sig ? "sig" : ""}"><span>${pl(f, "amigo", "amigos")}</span><b>${premio(f)}</b></div>`).join("")}
      <div><span>Cada 3 más</span><b>+ ${plata(BONOS.cada3)} al mes</b></div></div>
    <div class="caja"><h3>Cómo funciona</h3><ul>
      <li>Cuenta cada amigo que llegó con tu invitación y <b>paga su suscripción</b>. La prueba gratis no cuenta.</li>
      <li>El bono dura mientras esos amigos sigan pagando. Si alguno se va, baja.</li>
      <li>Hay <b>un solo nivel</b>: no ganas por las personas que inviten tus amigos, y no tienes que invitar para usar la app.</li>
      <li>No es un ingreso asegurado, y los montos pueden cambiar antes de abrir los pagos.</li></ul></div>
    <button class="fila-ir" data-ir="perfil"><span>🧭 También hay beneficios por estudiar y ser constante</span><b>›</b></button>`;
  activarEnlace(q("bonosCuerpo"));
  if (codigo) q("bonoTabla").onclick = ev => enviarTabla(ev.currentTarget, codigo);
}
async function enviarTabla(b, codigo) {
  b.disabled = true;
  const texto = invitacion(codigo);
  try {
    const r = await fetch("bonos.png?v=42"); if (!r.ok) throw new Error("sin_imagen");
    const img = await r.blob(), f = new File([img], "lector-de-mercado-bonos.png", {type: "image/png"});
    if (navigator.canShare && navigator.canShare({files: [f]})) await navigator.share({files: [f], text: texto});
    else {
      const a = document.createElement("a"); a.href = URL.createObjectURL(img); a.download = f.name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
      aviso("La imagen quedó en tus descargas. Envíala junto con tu enlace.");
    }
  } catch (e) { if (e.name !== "AbortError") aviso("No se pudo enviar la tabla. Intenta de nuevo."); }
  b.disabled = false;
}
async function abrirBonos() {
  try { pintarBonos(await rpc("mis_referidos")); } catch (e) { fallo("bonosCuerpo", abrirBonos); }
}
function fallo(id, otra) {
  q(id).innerHTML = `<div class="vacio">${SIN_RED}<br><button class="btn-linea" type="button" style="margin-top:10px">Volver a intentar</button></div>`;
  q(id).querySelector("button").onclick = otra;
}

// ---------- foto, rango y ficha ----------
const fotoOk = f => /^data:image\/jpeg;base64,[A-Za-z0-9+/]+=*$/.test(f || "");
const cara = (p, clase = "") => `<span class="cara ${clase}">${fotoOk(p.foto) ? `<img src="${p.foto}" alt="">` : esc((p.usuario || "?")[0].toUpperCase())}</span>`;
const chip = r => r ? `<span class="rango r${+r.orden}">${esc(r.icono)} ${esc(r.nombre)}</span>` : "";
const ficha = p => `<button class="ficha" type="button" data-ir="perfil/${encodeURIComponent(p.usuario)}">${cara(p)}<span><b>${esc(p.usuario)}</b>${chip(p.rango)}</span></button>`;
const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];
const desde = d => { const [a, m] = d.split("-"); return `${MESES[m - 1]} de ${a}`; };
const inicioNivel = n => 25 * n * (n - 1);                            // igual que interno.nivel() en la base
async function cuadrar(archivo) {                                     // 256 px, centrada, sin datos ocultos como la ubicación
  const url = URL.createObjectURL(archivo);
  try {
    const im = new Image(); im.src = url; await im.decode();
    const l = Math.min(im.naturalWidth, im.naturalHeight), c = document.createElement("canvas"); c.width = c.height = 256;
    const x = c.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, 256, 256);
    x.drawImage(im, (im.naturalWidth - l) / 2, (im.naturalHeight - l) / 2, l, l, 0, 0, 256, 256);
    for (const calidad of [.82, .6, .4]) { const f = c.toDataURL("image/jpeg", calidad); if (f.length <= 60000) return f; }
    throw new Error("foto_mala");
  } finally { URL.revokeObjectURL(url); }
}

// ---------- mi perfil ----------
let yo = null, pestana = "";
async function traer() { yo = await rpc("mi_perfil"); q("btnPerfil").innerHTML = cara(yo); return yo; }
const REQ = {lecciones: "Lecciones de Velitas", dias_demo: "Días con registro en demo", dias_activos: "Días en la app", anotaciones: "Prácticas anotadas con su motivo",
  ayudas: "Respuestas que le sirvieron a otros", elegido: "Te eligen quienes administran"};
const LECCIONES = [["leccion-1", "Tu primera vela", "escuela-l1-v1", 5], ["leccion-2", "Patrones que parecen reales", "escuela-l2-v1", 6], ["leccion-3", "Pisos y techos", "escuela-l3-v1", 5],
  ["leccion-4", "Cuida tu dinero", "escuela-l4-v1", 5], ["leccion-5", "Por qué las señales también fallan", "escuela-l5-v1", 5], ["leccion-6", "¿La tendencia sigue?", "escuela-l6-v1", 5],
  ...["De lejos y de cerca", "Mercado quieto y movido", "Esperar también es decidir", "Líneas de promedio e indicadores", "Los días de noticias", "Arma y prueba tu propia regla"].map((t, i) => [`leccion-${i + 7}`, t, `escuela-l${i + 7}-v1`, 5])];
const barra = (v, de) => `<div class="medidor"><div style="width:${Math.min(100, 100 * v / de)}%"></div></div>`;
const COLORES = [["Azul", "#18306a", "#3b6fd8"], ["Verde", "#0b5a43", "#16a878"], ["Morado", "#3d2b7a", "#8b6cf0"], ["Dorado", "#6b5212", "#d4af37"], ["Rosado", "#7a2450", "#e0679b"], ["Gris", "#1e293b", "#64748b"]];
const portada = n => { const c = COLORES[n] || COLORES[0]; return `linear-gradient(120deg,${c[1]},${c[2]})`; };
const cabeza = (p, mio) => `<div class="pf-portada" style="background:${portada(p.color)}">${mio ? '<button id="pfCuenta" type="button" aria-label="Mi cuenta">⚙️</button>' : ""}</div>
  <div class="pf-cab">${cara(p, "grande")}<div class="pf-cifras"><div><b>${p.nivel}</b><span>Nivel</span></div><div><b>${p.puntos}</b><span>Puntos</span></div><div><b>${p.dias}</b><span>${p.dias === 1 ? "Día" : "Días"}</span></div></div></div>
  <div class="pf-nom"><b>${esc(p.usuario)}</b>${chip(p.rango)}</div>${p.frase ? `<p class="pf-frase">${esc(p.frase)}</p>` : mio ? '<button class="pf-falta" data-editar type="button">+ Escribe algo sobre ti</button>' : ""}
  <small class="pf-nota">En la app desde ${desde(p.desde)}</small>`;
// Las publicaciones las dibuja el muro (docs/muro.js): con window.Muro puesto, llena #perfilMuro al recibir "perfil:listo".
const hueco = p => `<div id="perfilMuro" data-usuario="${esc(p.usuario)}"></div>`;
const listo = () => dispatchEvent(new Event("perfil:listo"));

function pintarMio() {
  const p = yo;
  const hojas = [...(window.Muro ? [["muro", "Publicaciones"]] : []), ["avance", "Mi avance"], ["invitar", "Invitar"]];
  if (!hojas.some(h => h[0] === pestana)) pestana = hojas[0][0];
  q("perfilCuerpo").innerHTML = `${cabeza(p, true)}
    <div class="pf-dos"><button class="btn-oro" data-editar type="button">Editar perfil</button><button class="btn-linea" data-hoja="invitar" type="button">Compartir enlace</button></div>
    <div class="pf-hojas" role="tablist">${hojas.map(([id, t]) => `<button role="tab" aria-selected="${id === pestana}" data-hoja="${id}" type="button">${t}</button>`).join("")}</div>
    ${pestana === "muro" ? hueco(p) : pestana === "invitar" ? `${cajaEnlace(p.codigo)}<button class="fila-ir" data-ir="bonos"><span>🎁 Ver los bonos por invitar</span><b>›</b></button>` : avance(p)}`;
  const C = q("perfilCuerpo");
  C.querySelectorAll("[data-editar]").forEach(b => b.onclick = editar); q("pfCuenta").onclick = () => window.Cuenta.abrir(); activarEnlace(C);
  C.querySelectorAll("[data-hoja]").forEach(b => b.onclick = () => { pestana = b.dataset.hoja; pintarMio(); C.querySelector(`[role=tab][data-hoja=${pestana}]`).focus({preventScroll: true}); });
  q("perfilCuerpo").querySelectorAll("[data-hecha]").forEach(b => b.onclick = async () => {
    b.disabled = true;
    try { await aprendido(b.dataset.hecha); await traer(); pintarMio(); Mentor.cierre("Lección terminada", "Sumaste 20 puntos. Descansa un momento antes de la siguiente."); } catch (e) { b.disabled = false; aviso(SIN_RED); }
  });
  if (pestana === "muro") listo();
}
function avance(p) {
  const tope = p.nivel >= 10, a = inicioNivel(p.nivel), b = inicioNivel(p.nivel + 1), sig = p.rangos.find(r => r.orden > p.rango.orden), por = p.por;
  const porHacer = LECCIONES.filter(([id]) => !p.aprendido.includes(id));
  const fila = ([id, t]) => `<div><span>${id.split("-")[1]}. ${t}</span>${p.aprendido.includes(id) ? '<b class="ok">✓ Hecha</b>' : `<a class="mini" href="https://luissavelli-rgb.github.io/velitas/${id}.html" target="_blank" rel="noopener">Abrir</a><button class="mini" data-hecha="${id}" type="button">Ya la hice</button>`}</div>`;
  return `
    <div class="caja"><h3>Nivel ${p.nivel}${tope ? ", el más alto" : ""}</h3>${tope ? "" : barra(p.puntos - a, b - a)}
      <small class="pf-nota">${tope ? pl(p.puntos, "punto", "puntos") : `${pl(p.puntos, "punto", "puntos")}. Te faltan ${b - p.puntos} para el nivel ${p.nivel + 1}.`}</small></div>
    ${sig ? `<div class="caja pf-sig"><h3>Próximo rango: ${esc(sig.icono)} ${esc(sig.nombre)}</h3>
      ${Object.entries(sig.pide).map(([k, v]) => { const t = Math.min(p.avance[k] || 0, v); return `<div class="pf-req${t >= v ? " ok" : ""}"><span>${REQ[k] || esc(k)}</span><b>${t >= v ? "✓" : k === "elegido" ? "" : `${t} de ${v}`}</b></div>${k === "elegido" ? "" : barra(t, v)}`; }).join("")}
      <p class="pf-ben">🎁 ${esc(sig.beneficio)}</p></div>` : ""}
    <button class="btn-oro ancho" data-ir="practica" type="button">${p.hoy ? "Ver mi registro de práctica" : "Anotar mi práctica de hoy (+10)"}</button>
    <div class="seccion">Lecciones de Velitas</div>
    <div class="caja pf-lec">${porHacer.slice(0, 3).map(fila).join("")}<details${porHacer.length ? "" : " open"}><summary>${porHacer.length ? "Ver las demás" : "¡Las terminaste todas!"} · ${LECCIONES.length - porHacer.length} de ${LECCIONES.length} hechas</summary>${LECCIONES.filter(l => !porHacer.slice(0, 3).includes(l)).map(fila).join("")}</details></div>
    <div class="seccion">Rangos y beneficios</div>
    <div class="lista">${p.rangos.map(r => `<div class="pf-rango${r.orden === p.rango.orden ? " aqui" : ""}">${chip(r)}${r.orden === p.rango.orden ? "<em>Estás aquí</em>" : ""}
      <div>${esc(r.beneficio)}</div><small>${Object.entries(r.pide).map(([k, v]) => k === "elegido" ? REQ[k] : `${v} ${(REQ[k] || k).toLowerCase().replace("velitas", "Velitas")}`).join(" · ") || "Al entrar"}</small></div>`).join("")}</div>
    <p class="nota">Los beneficios empiezan cuando abramos la comunidad y los pagos. Tu avance ya cuenta desde hoy.</p>
    <div class="seccion">Cómo sumas puntos</div>
    <div class="caja pf-pts"><div><span>Terminar una lección</span><b>20</b></div><div><span>Leer cómo funciona una estrategia</span><b>5</b></div><div><span>Anotar tu práctica, una vez al día</span><b>10</b></div><div><span>Entrar a la app, una vez al día</span><b>2</b></div>
      <div><span>Ayudar a otra persona <em>(con la comunidad)</em></span><b>5</b></div>
      <div class="total"><span>Llevas: estudio ${por.aprender || 0}, práctica ${por.demo || 0}, constancia ${por.constancia || 0}, ayuda ${por.ayudar || 0}</span></div></div>
    <p class="nota">Ganar o perder suma lo mismo, y operar más veces no suma más. Si faltas un día, no pierdes nada. El rango no se compra ni sube por traer amigos.</p>
    <button class="fila-ir" data-ir="perfil/${encodeURIComponent(p.usuario)}"><span>👀 Ver cómo me ven los demás</span><b>›</b></button>`;
}
function editar() {
  let foto = null, color = yo.color;                                  // foto null: no cambió; "": quitarla
  q("perfilCuerpo").innerHTML = `<form class="pf-form"><div class="tit">Editar perfil</div>
    <div class="pf-portada" id="pfPortada" style="background:${portada(color)}"></div>
    <div class="pf-cab"><span id="pfVista">${cara(yo, "grande")}</span><div class="pf-botones"><label class="btn-linea pf-elige">Cambiar foto<input type="file" id="pfFoto" accept="image/*"></label>
      <button class="mini" id="pfQuitar" type="button"${yo.foto ? "" : " hidden"}>Quitar</button></div></div>
    <label>Nombre de usuario<input id="pfUsuario" value="${esc(yo.usuario)}" maxlength="20" autocapitalize="none" autocomplete="off" spellcheck="false"></label>
    <label>Biografía<textarea id="pfFrase" maxlength="150" rows="3" placeholder="Aprendo con calma, todos los días un poco.">${esc(yo.frase)}</textarea></label><small class="pf-nota" id="pfCuantas"></small>
    <fieldset><legend>Color de portada</legend><div class="pf-colores">${COLORES.map(([t], i) => `<label><input type="radio" name="pfColor" value="${i}" aria-label="${t}"${i === color ? " checked" : ""}><span style="background:${portada(i)}"></span></label>`).join("")}</div></fieldset>
    <p class="nota">Otros miembros ven todo esto, más tu nivel, tus puntos, tus días y tu rango. No ven tu nombre, tu correo, tus bonos ni tu práctica. Pon una foto tuya o un dibujo, no la de otra persona.</p>
    <div class="error" id="pfError" role="alert"></div>
    <button class="btn-oro ancho" type="submit">Guardar</button><button class="btn-linea ancho" id="pfNo" type="button">Cancelar</button></form>`;
  window.scrollTo(0, 0);
  const ver = () => { q("pfVista").innerHTML = cara({...yo, foto: foto ?? yo.foto}, "grande"); q("pfQuitar").hidden = !(foto ?? yo.foto); };
  const contar = () => { q("pfCuantas").textContent = `${q("pfFrase").value.length} de 150`; }; contar(); q("pfFrase").oninput = contar;
  q("perfilCuerpo").querySelectorAll("[name=pfColor]").forEach(r => r.onchange = () => { color = +r.value; q("pfPortada").style.background = portada(color); });
  q("pfFoto").onchange = async e => {
    const f = e.target.files[0]; e.target.value = ""; if (!f) return;
    q("pfError").textContent = "";
    try { foto = await cuadrar(f); ver(); } catch (x) { q("pfError").textContent = "No pude abrir esa foto. Prueba con otra."; }
  };
  q("pfQuitar").onclick = () => { foto = ""; ver(); };
  q("pfNo").onclick = () => { pintarMio(); window.scrollTo(0, 0); };
  q("perfilCuerpo").firstElementChild.onsubmit = async e => {
    e.preventDefault(); const b = e.target.querySelector("[type=submit]"), u = q("pfUsuario").value.trim().toLowerCase(), antes = yo.usuario;
    if (!/^[a-z0-9._]{3,20}$/.test(u)) { q("pfError").textContent = MALO.usuario_invalido; q("pfUsuario").focus(); return; }
    b.disabled = true;
    try {
      await rpc("guardar_perfil", {frase_nueva: q("pfFrase").value, foto_nueva: foto, usuario_nuevo: u, color_nuevo: color});
      if (u !== antes) {                                              // lo guardado en este teléfono va por usuario: que no se repita el recorrido
        for (const k of ["guia:", "aprendido:"]) { const v = localStorage.getItem(k + antes); if (v) { localStorage.setItem(k + u, v); localStorage.removeItem(k + antes); } }
        window.Cuenta.yo.usuario = u;
      }
      await traer(); if (q("pfFrase")) { pintarMio(); window.scrollTo(0, 0); } aviso("Perfil guardado.");
    } catch (x) { b.disabled = false; if (q("pfError")) q("pfError").textContent = MALO[Object.keys(MALO).find(k => x.message.includes(k))] || "No se pudo guardar. Revisa tu internet."; }
  };
}
const MALO = {frase_con_contacto: "La biografía no puede llevar enlaces, correos ni teléfonos. Así evitamos estafas.", usuario_ocupado: "Ese nombre de usuario no está disponible. Prueba con otro.",
  usuario_reciente: "Ya cambiaste tu usuario hace poco. Puedes hacerlo una vez cada 14 días.", usuario_invalido: "El usuario lleva de 3 a 20 letras sin tilde, números, punto o guion bajo."};
function pintarOtro(p) {
  if (!p) { q("perfilCuerpo").innerHTML = '<div class="vacio">Este perfil no existe o ya no tiene acceso.</div>'; return; }
  const admin = window.Cuenta.yo.es_admin, o = p.rango.orden;
  q("perfilCuerpo").innerHTML = `${cabeza(p)}
    ${admin ? `${p.foto ? '<button class="btn-linea ancho" data-admin="foto" type="button">Quitar esta foto</button>' : ""}${o >= 4 ? `<button class="btn-linea ancho" data-admin="mentor" type="button">${o === 5 ? "Ya no es Mentor" : "Nombrar Mentor"}</button>` : ""}` : ""}
    ${window.Muro ? hueco(p) : ""}
    <p class="nota">Los puntos son por estudiar, practicar, ser constante y ayudar. No dicen nada sobre ganancias.</p>`;
  q("perfilCuerpo").querySelectorAll("[data-admin]").forEach(b => b.onclick = async () => {
    b.disabled = true;
    try { await (b.dataset.admin === "foto" ? rpc("quitar_foto", {de: p.usuario}) : rpc("nombrar_mentor", {de: p.usuario, si: o !== 5})); pintarOtro(await rpc("ver_perfil", {de: p.usuario})); }
    catch (e) { b.disabled = false; aviso(SIN_RED); }
  });
  if (window.Muro) listo();
}
async function abrirPerfil(de) {
  const aqui = location.hash;
  if (!de && yo) pintarMio(); else q("perfilCuerpo").innerHTML = '<div class="vacio">Cargando…</div>';
  try {
    const p = de ? await rpc("ver_perfil", {de}) : await traer();
    if (location.hash !== aqui || (!de && q("pfFrase"))) return;       // cambió de pantalla o ya está editando
    de ? pintarOtro(p) : pintarMio();
  } catch (e) { if (location.hash === aqui && (de || !yo)) fallo("perfilCuerpo", () => abrirPerfil(de)); }
}

// ---------- registro de práctica ----------
const QUE = {gano: ["✅", "Ganó"], perdio: ["❌", "Perdió"], espere: ["✋", "Decidí esperar", "esperaste"]};
function pintarPractica() {
  const c = yo.cuenta, hechas = c.gano + c.perdio;
  q("practicaCuerpo").innerHTML = `<form class="caja pf-form" id="prForm">
    <label>Mercado<input id="prMercado" maxlength="20" list="prLista" autocomplete="off" placeholder="EUR/USD" required minlength="2"></label><datalist id="prLista">${[...q("anMercado").options].filter(o => o.value).map(o => `<option value="${esc(o.value)}">`).join("")}</datalist>
    <fieldset><legend>¿Qué pasó?</legend><div class="pr-que">${Object.entries(QUE).map(([k, [i, t]]) => `<label><input type="radio" name="prQue" value="${k}" required><span>${i} ${t}</span></label>`).join("")}</div></fieldset>
    <label>¿Por qué entraste, o por qué no?<textarea id="prNota" maxlength="300" rows="2" placeholder="La señal decía PUT y todavía quedaban 3 minutos."></textarea></label>
    <p class="nota">Con el motivo escrito, cuenta para el rango Constante.</p>
    <div class="error" id="prError" role="alert"></div><button class="btn-oro ancho" type="submit">Anotar${yo.hoy ? "" : " (+10 puntos)"}</button></form>
    ${hechas + c.espere ? `<div class="fila"><div class="dato"><span class="suave">Ganó</span><b>${c.gano}</b></div><div class="dato"><span class="suave">Perdió</span><b>${c.perdio}</b></div><div class="dato"><span class="suave">Esperaste</span><b>${c.espere}</b></div></div>
      <p class="nota">${hechas < 30 ? `Con ${pl(hechas, "operación", "operaciones")} todavía no se sabe si te va bien o fue suerte. Espera a tener muchas más.` : `Ganaste ${Math.round(100 * c.gano / hechas)} de cada 100. Con pago de 85% hay que pasar de 54 para no perder dinero.`}</p>
      <div class="seccion">Lo último que anotaste</div><div class="lista">${yo.practicas.map(x => `<div class="pr-fila"><span aria-hidden="true">${QUE[x.resultado][0]}</span><div><b>${esc(x.mercado)}</b>: ${QUE[x.resultado][2] || QUE[x.resultado][1].toLowerCase()}<small>${new Date(x.cuando).toLocaleString("es-CO", {day: "numeric", month: "short", hour: "numeric", minute: "2-digit"})}</small>${x.nota ? `<p>${esc(x.nota)}</p>` : ""}</div><button type="button" data-borra="${+x.id}" aria-label="Borrar ${esc(x.mercado)}">✕</button></div>`).join("")}</div>`
    : '<div class="vacio">Todavía no has anotado nada. Anota también las que pierdes: son las que más enseñan.</div>'}`;
  q("prForm").onsubmit = async e => {
    e.preventDefault(); const b = e.target.querySelector("[type=submit]"), nueva = !yo.hoy; b.disabled = true;
    try {
      await rpc("anotar_practica", {mercado_de: q("prMercado").value, resultado_de: e.target.elements.prQue.value, nota_de: q("prNota").value});
      await traer(); pintarPractica(); Mentor.cierre("Práctica anotada", `${nueva ? "Sumaste 10 puntos. " : ""}Anotar lo que pasó, salga como salga, es lo que enseña.`);
    } catch (x) { b.disabled = false; if (q("prError")) q("prError").textContent = /demasiados/.test(x.message) ? "Ya anotaste 30 hoy. Descansa: mañana sigues." : "No se pudo guardar. Revisa tu internet."; }
  };
  q("practicaCuerpo").querySelectorAll("[data-borra]").forEach(b => b.onclick = async () => {
    if (!b.dataset.seguro) { b.dataset.seguro = 1; b.textContent = "¿Borrar?"; return; }
    b.disabled = true; try { await rpc("borrar_practica", {cual: +b.dataset.borra}); await traer(); pintarPractica(); } catch (e) { b.disabled = false; aviso(SIN_RED); }
  });
}
async function abrirPractica() {
  try { if (!yo) await traer(); pintarPractica(); } catch (e) { fallo("practicaCuerpo", abrirPractica); }
}

// ---------- lo aprendido se anota solo ----------
const clave = () => "aprendido:" + window.Cuenta.yo.usuario;
const anotados = () => { try { return JSON.parse(localStorage.getItem(clave())) || []; } catch (e) { return []; } };
async function aprendido(que) {
  if (anotados().includes(que)) return;
  await rpc("anotar_aprendido", {que}); localStorage.setItem(clave(), JSON.stringify([...anotados(), que]));
}
// Velitas vive en la misma dirección web: si la persona la usa en este navegador, su avance se puede leer sin cambiarla. "fin" guarda las terminadas; "v", la última parte vista, vuelve a 0 si se repite la lección.
async function leerVelitas() {
  const lee = k => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch (e) { return {}; } }, fin = lee("velitas-app-v1").fin || {};
  for (const [id, , k, ultima] of LECCIONES) {
    if ((fin["l" + id.split("-")[1]] || lee(k).v >= ultima) && yo && !yo.aprendido.includes(id)) await aprendido(id);
  }
}
let espera = 0;
function alCambiar() {
  const [s, x] = seccion(); clearTimeout(espera);
  if (s === "bonos") abrirBonos();
  if (s === "perfil") abrirPerfil(x ? decodeURIComponent(x) : "");
  if (s === "practica") abrirPractica();
  if (s === "estrategia" && /^(hor|gig|reb|r30|zon)$/.test(x)) espera = setTimeout(() => aprendido("estrategia-" + x).catch(() => {}), 8000);    // se quedó a leerla
}

window.Perfil = {ficha, cara};
if (window.Cuenta && window.Cuenta.lista) window.Cuenta.lista.then(async cuenta => {
  if (!cuenta) return;
  q("btnPerfil").hidden = false; q("btnPerfil").innerHTML = cara(cuenta);
  addEventListener("hashchange", alCambiar);
  const revisar = async () => { try { const antes = (await traer()).aprendido.length; await leerVelitas(); if (anotados().length && (await traer()).aprendido.length > antes && seccion()[0] === "perfil" && !seccion()[1] && !q("pfFrase")) pintarMio(); } catch (e) {} };
  alCambiar(); revisar();
  document.addEventListener("visibilitychange", () => { if (!document.hidden) revisar(); });        // al volver de una lección
});
})();

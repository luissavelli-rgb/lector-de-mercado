"use strict";
// Recorrido de bienvenida, botón de ayuda (?) y lista de primeros pasos.
// Empieza solo la primera vez que cada persona entra, después de que su cuenta está aprobada (Cuenta.lista).
// Para cambiar el recorrido basta con editar PASOS. "ver" = qué se ilumina; "pantalla" = en qué sección ocurre.
(() => {
const q = id => document.getElementById(id);
const VELITAS = "https://luissavelli-rgb.github.io/velitas/";
const tab = t => `.tabbar [data-tab="${t}"]`;

const PASOS = [
  {nivel: 1, pantalla: "aprender", ver: [tab("aprender"), ".velitas"], titulo: "Primero, aprende aquí",
    texto: "<b>Velitas</b> te enseña desde cero, con dibujos y ejercicios: qué es una vela, cómo funciona el pago y cómo cuidar tu dinero. Si estás empezando, este es tu primer lugar."},
  {nivel: 1, desdeCero: true, titulo: "Tres palabras que vas a ver siempre",
    texto: `<dl><dt class="dir-call">⬆️ CALL</dt><dd>La señal espera que el precio <b>suba</b>.</dd>
      <dt class="dir-put">⬇️ PUT</dt><dd>La señal espera que el precio <b>baje</b>.</dd>
      <dt>⏱ 15 min</dt><dd>Es el <b>vencimiento</b>: cuánto dura la operación. Al terminar ese tiempo se sabe si ganó o perdió.</dd></dl>`},
  {nivel: 1, pantalla: "inicio", ninja: "el-vigila", ver: [tab("inicio"), "#hero"], titulo: "Inicio: qué viene y cuánto falta",
    texto: "Aquí está la próxima señal con su cuenta regresiva. Si dice «Nada por ahora», no hay nada que hacer. <b>Esperar también es parte de operar.</b>"},
  {nivel: 1, ninja: "el-senala", titulo: "Así se lee una señal", texto: `
    <div class="item i-call guia-ej"><div class="izq"><div class="t1">EUR/USD <span class="dir-call">⬆️ CALL</span> 15 min <span class="pill verde">60%</span></div>
      <div class="t2">Ejemplo inventado</div></div><div class="der"><b>4:30</b><small>para entrar</small></div></div>
    <ul><li><b>EUR/USD</b>: el mercado, sin «OTC».</li><li><b>CALL 15 min</b>: espera que suba en 15 min.</li>
      <li><b>60%</b>: de 100 casos parecidos ganaron unos 60 y <b>perdieron unos 40</b>. No es una promesa.</li>
      <li><b>4:30</b>: lo que falta para entrar. Si se te pasó, déjala ir.</li></ul>
    <p>Toca una señal para ver su porqué y los pasos.</p>`},
  {nivel: 1, pantalla: "inicio", ninja: "ella-alto", ver: ["#ahoraLista"], titulo: "¿Entro ya o espero?",
    texto: `<ul><li>🟢 <b>Entra ya</b>: la señal está activa por pocos minutos.</li><li>🚨 <b>Prepárate</b>: todavía no. Puede cancelarse.</li>
      <li>⏱ <b>En curso</b>: ya empezó, no entres tarde.</li></ul>`},
  {nivel: 2, pantalla: "trades", ninja: "el-paciente", ver: [tab("trades"), "#tradesCuerpo"], titulo: "Trades: cómo van y cómo terminaron",
    texto: "Cada señal que entra aparece aquí. Toca una para ver en el gráfico dónde entró y dónde terminó. Mirar varias <b>sin operar</b> es una buena forma de practicar."},
  {nivel: 2, pantalla: "resultados", ninja: "el-senala", ver: [tab("trades"), '#reg .fila-ir[data-ir="estrategias"]'], titulo: "Resultados: aquí están las estadísticas",
    texto: "Se abren desde Trades, arriba. Mira qué porcentaje gana cada estrategia, con las que pierden incluidas. Para no perder dinero hay que acertar más de <b>54 de cada 100</b>, no 50, porque al ganar te pagan menos de lo que arriesgas."},
  {nivel: 3, pantalla: "analisis", ver: [tab("analisis"), ".foto-grande"], titulo: "Análisis: pregunta con una foto",
    texto: "Cuando ya entiendas las señales, toma una foto de tu gráfico. Te dice qué esperar y qué no hacer. Muchas veces la respuesta es «ahora no»."},
  {nivel: 3, pantalla: "comunidad", ninja: "juntos", ver: [tab("comunidad"), ".mu-caja"], titulo: "Comunidad: pregunta y comparte",
    texto: "Pregunta lo que no entiendas y cuenta cómo te fue, también cuando pierdes. Toca la foto de una persona para ver su perfil. <b>El equipo nunca te pide dinero ni claves.</b>"},
  {nivel: 3, pantalla: "inicio", ninja: "el-senala", ver: ["#btnAjustes", "#btnAyuda"], titulo: "Avisos y ayuda",
    texto: "En la <b>campana</b> eliges qué avisos te llegan y encuentras tu cuenta. El botón <b>?</b> te explica la pantalla donde estés y repite este recorrido."},
  {nivel: 1, ninja: "ella-calma", titulo: "Antes de empezar, tres reglas",
    texto: `<ol><li><b>Empieza en demo</b>, con dinero de práctica.</li><li><b>Las señales también pierden.</b> Hasta las mejores fallan unas 4 de cada 10, y puede haber varias pérdidas seguidas.</li>
      <li><b>Siempre el mismo monto pequeño.</b> Nunca lo dobles para recuperar.</li></ol><p>Te dejé una lista corta de primeros pasos en Inicio.</p>`},
];
const NIVEL = {1: "Lo más importante", 2: "Después", 3: "Más adelante"};
// el "?" explica la pantalla actual con el mismo texto del recorrido
const SUELTAS = {
  bonos: {titulo: "Bonos: pagas menos si traes amigos", texto: "Cada amigo que pague su suscripción baja la tuya. Con 3, la app te sale gratis. Empieza cuando abramos los pagos, y no necesitas invitar a nadie para usar la app."},
  perfil: {titulo: "Tu perfil, tu nivel y tu rango", texto: "Subes por <b>estudiar, practicar en demo, ser constante y ayudar</b>. Nunca por ganar dinero ni por operar más."},
  practica: {titulo: "Anota lo que practicas", texto: "Escribe qué pasó y por qué entraste. Anota también las que pierdes y las veces que decidiste esperar. Los demás miembros no lo ven."}};
const AYUDA = {inicio: 2, mercados: 2, cripto: 4, proximas: 3, senal: 3, trades: 5, resultados: 6, eficiencia: 6, estrategias: 6, estrategia: 6, analisis: 7, aprender: 0, comunidad: 8, ajustes: 9};

// ---------- memoria (por persona, en este teléfono) ----------
let quien = "";
const clave = () => "guia:" + quien;
const leer = () => { try { return JSON.parse(localStorage.getItem(clave())) || {}; } catch (x) { return {}; } };
const guardar = d => { try { localStorage.setItem(clave(), JSON.stringify({...leer(), ...d})); } catch (x) {} };
const anotar = t => { try { window.Cuenta.evento("seccion", "guia: " + t); } catch (x) {} };   // para saber dónde la gente lo deja
const seccion = () => (location.hash.replace(/^#\/?/, "") || "inicio").split("/")[0];

// ---------- capa ----------
let capa = null, pasos = [], i = 0, vigila = null, foco = null, antes = "", movida = null;
const activa = () => !!capa;
function abrirCapa() {
  if (capa) return;
  foco = document.activeElement; antes = location.hash;
  capa = document.createElement("div"); capa.className = "guia"; capa.id = "guia";
  capa.setAttribute("role", "dialog"); capa.setAttribute("aria-modal", "true"); capa.setAttribute("aria-labelledby", "guiaTit");
  capa.innerHTML = '<svg class="guia-sombra" aria-hidden="true"><path fill-rule="evenodd"/></svg><div class="guia-aros"></div><div class="guia-caja"></div>';
  document.body.appendChild(capa); document.body.classList.add("con-guia");
  [...document.body.children].forEach(h => { if (h !== capa && !h.classList.contains("cta-fondo") && h.id !== "alarma") h.inert = true; });
  vigila = setInterval(iluminar, 200);                 // los datos cambian solos y mueven la pantalla
  addEventListener("resize", iluminar); addEventListener("keydown", tecla);
}
function cerrarCapa(destino) {
  if (!capa) return;
  clearInterval(vigila); removeEventListener("resize", iluminar); removeEventListener("keydown", tecla);
  capa.remove(); capa = null; document.body.classList.remove("con-guia");
  [...document.body.children].forEach(h => { h.inert = false; });
  irA(destino);
  if (foco && foco.isConnected && foco !== document.body) foco.focus({preventScroll: true});
}
function irA(h) {       // cambia de pantalla sin llenar el botón atrás ni contar como visita de la persona
  h = h || "#inicio";
  if ((location.hash || "#inicio") === h) return;
  history.replaceState(null, "", h); window.Lector.mostrar();
}
function tecla(e) { if (e.key === "Escape") { const b = capa.querySelector("[data-salir]"); if (b) b.click(); } }

// dibuja la sombra con huecos sobre lo que se explica
function iluminar() {
  if (!capa) return;
  const p = pasos[i] || {}, W = innerWidth, H = innerHeight, caja = capa.querySelector(".guia-caja").getBoundingClientRect();
  const els = (p.ver || []).map(s => document.querySelector(s)).filter(e => e && e.offsetParent !== null || e && e.closest(".tabbar"));
  const cont = els.find(e => !e.closest(".tabbar, .app-top"));
  if (cont && movida !== p) { movida = p; window.scrollTo(0, cont.getBoundingClientRect().top + scrollY - document.querySelector(".app-top").offsetHeight - 16); }
  let d = `M0 0H${W}V${H}H0Z`, aros = "";
  for (const e of els) {
    const r = e.getBoundingClientRect(), m = e.closest(".tabbar") ? 0 : 5;
    const x = Math.max(3, r.left - m), y = Math.max(3, r.top - m), x2 = Math.min(W - 3, r.right + m);
    let y2 = Math.min(H - 3, r.bottom + m);
    if (y < caja.top) y2 = Math.min(y2, caja.top - 10);             // nunca debajo de la explicación
    const w = x2 - x, h = y2 - y, k = Math.min(14, w / 2, h / 2);
    if (w < 8 || h < 8) continue;
    d += `M${x + k} ${y}H${x2 - k}Q${x2} ${y} ${x2} ${y + k}V${y2 - k}Q${x2} ${y2} ${x2 - k} ${y2}H${x + k}Q${x} ${y2} ${x} ${y2 - k}V${y + k}Q${x} ${y} ${x + k} ${y}Z`;
    aros += `<i style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${k}px"></i>`;
  }
  const ruta = capa.querySelector("path"), cajaAros = capa.querySelector(".guia-aros");
  if (ruta.getAttribute("d") !== d) { ruta.setAttribute("d", d); cajaAros.innerHTML = aros; }
}
function caja(html, centro) {
  const c = capa.querySelector(".guia-caja");
  c.className = "guia-caja" + (centro ? " centro" : ""); void c.offsetWidth; c.classList.add("entra");
  c.innerHTML = html; c.scrollTop = 0;
  const t = c.querySelector("h2"); t.id = "guiaTit"; t.tabIndex = -1; t.focus({preventScroll: true});
  iluminar();
  return s => c.querySelector(s);
}

// ---------- recorrido ----------
function bienvenida() {
  abrirCapa(); pasos = []; i = 0;
  const el = caja(`<img class="guia-dos" src="ninja-pose-saludo.webp" alt=""><div class="guia-etq">BIENVENIDA</div><h2>Te mostramos la app en 2 minutos</h2>
    <p>Somos <b>Tora</b> y <b>Shizu</b>. Él vigila el mercado; ella te ayuda a esperar y a aprender.</p>
    <p>Hay bastante información. Vamos por orden: primero lo más importante y al final lo que puede esperar.</p>
    <p><b>¿Cuánto sabes de trading?</b></p>
    <button class="btn-oro" data-cero type="button">Empiezo desde cero</button>
    <button class="btn-linea" data-base type="button">Ya sé lo básico</button>
    <button class="guia-saltar" data-salir type="button">Saltar el recorrido</button>
    <small>Solo educativo. No es consejo financiero.</small>`, true);
  el("[data-cero]").onclick = () => empezar(true);
  el("[data-base]").onclick = () => empezar(false);
  el("[data-salir]").onclick = () => terminar("saltado al inicio");
}
function empezar(cero) {
  guardar({cero}); pasos = PASOS.filter(p => cero || !p.desdeCero); anotar("empezó"); paso(0);
}
function paso(n) {
  i = n; movida = null;
  const p = pasos[i], ultimo = i === pasos.length - 1;
  if (p.pantalla) irA("#" + p.pantalla);
  const el = caja(`<div class="guia-cab"><span class="guia-nivel n${p.nivel}">${NIVEL[p.nivel]}</span><span>${i + 1} de ${pasos.length}</span></div>
    <div class="guia-avance" aria-hidden="true"><i style="width:${100 * (i + 1) / pasos.length}%"></i></div>
    <div class="guia-tit"><h2>${p.titulo}</h2>${Mentor.img(p.ninja || "ella-ensena")}</div><div class="guia-txt">${p.texto}</div>
    <div class="guia-bot">${i ? '<button class="btn-linea" data-antes type="button">Atrás</button>' : ""}<button class="btn-oro" data-sigue type="button">${ultimo ? "Empezar" : "Siguiente"}</button></div>
    ${ultimo ? "" : '<button class="guia-saltar" data-salir type="button">Saltar</button>'}`, !p.ver);
  el("[data-sigue]").onclick = () => ultimo ? terminar("terminó") : paso(i + 1);
  if (i) el("[data-antes]").onclick = () => paso(i - 1);
  if (!ultimo) el("[data-salir]").onclick = () => terminar("saltado en " + p.titulo);
}
function terminar(como) {
  guardar({visto: 1}); anotar(como); cerrarCapa("#inicio"); pintarLista(); window.scrollTo(0, 0);
}

// ---------- botón ? ----------
function ayuda() {
  if (capa) return;
  const p = SUELTAS[seccion()] || PASOS[AYUDA[seccion()]];
  abrirCapa(); pasos = []; i = 0;
  const salir = () => cerrarCapa(antes);
  const el = caja(`<div class="guia-etq">AYUDA</div><h2>${p ? p.titulo : "¿Qué necesitas?"}</h2>${p ? `<div class="guia-txt">${p.texto}</div>` : ""}
    <button class="btn-oro" data-salir type="button">Entendido</button>
    <button class="btn-linea" data-todo type="button">Ver el recorrido completo</button>
    ${window.Cuenta && Cuenta.yo ? '<button class="guia-saltar" data-duda type="button">Sigo con dudas: escribir</button>' : ""}`, true);
  el("[data-salir]").onclick = salir;
  el("[data-todo]").onclick = bienvenida;
  const d = el("[data-duda]"); if (d) d.onclick = () => { salir(); Cuenta.comentar(); };
}

// ---------- primeros pasos ----------
const avisosOk = () => "Notification" in window && Notification.permission === "granted";
const LISTA = [
  {id: "velitas", cero: true, t: "Empieza la Lección 1 en Velitas", s: "Aprende qué es una vela", url: VELITAS},
  {id: "avisos", t: "Activa los avisos", s: "Para no tener que mirar la app todo el día", ir: "ajustes"},
  {id: "senal", t: "Abre una señal y lee su porqué", s: "Solo para leer, sin operar", ir: "proximas"},
  {id: "trades", t: "Mira cómo terminó una operación", s: "Ganada o perdida, las dos enseñan", ir: "trades"},
  {id: "estrategias", t: "Mira el % de cada estrategia", s: "Cuánto gana y cuánto pierde", ir: "estrategias"},
  {id: "demo", t: "Practica 10 señales en demo", s: "Mismo monto en todas. Márcalo tú al terminar", mano: true},
];
function marcar(id) {
  const g = leer(); if (!g.visto || g.oculta || (g.hechos || []).includes(id)) return;
  guardar({hechos: [...(g.hechos || []), id]}); pintarLista();
}
function pintarLista() {
  const el = q("primerosPasos"), g = leer(); if (!el) return;
  el.hidden = !g.visto || !!g.oculta; if (el.hidden) return;
  const L = LISTA.filter(x => !x.cero || g.cero !== false), hechos = new Set(g.hechos || []);
  if (avisosOk()) hechos.add("avisos");
  const n = L.filter(x => hechos.has(x.id)).length, sig = L.find(x => !hechos.has(x.id));
  el.innerHTML = `<div class="pp-cab"><b>${sig ? "Tus primeros pasos" : "🎉 ¡Completaste tus primeros pasos!"}</b><span>${n} de ${L.length}</span></div>
    <div class="guia-avance" aria-hidden="true"><i style="width:${100 * n / L.length}%"></i></div>
    ${sig ? L.map(x => {
      const ok = hechos.has(x.id), dentro = `<i class="pp-ok" aria-hidden="true">${ok ? "✓" : ""}</i><span><b>${x.t}</b>${x === sig ? `<small>${x.s}</small>` : ""}</span>`;
      const at = `class="pp-fila${ok ? " ok" : x === sig ? " sig" : ""}" data-pp="${x.id}" aria-label="${x.t}${ok ? ", hecho" : ""}"`;
      return x.url ? `<a ${at} href="${x.url}" target="_blank" rel="noopener">${dentro}</a>` : `<button ${at} type="button"${x.ir ? ` data-ir="${x.ir}"` : ""}>${dentro}</button>`;
    }).join("") : "<p>Sigue en demo hasta que tus propios números te den confianza.</p>"}
    <button class="guia-saltar" type="button" data-pp-ocultar>${sig ? "Ocultar esta lista" : "Cerrar"}</button>`;
  el.querySelector("[data-pp-ocultar]").onclick = () => { guardar({oculta: 1}); pintarLista(); };
  el.querySelector('[data-pp="velitas"]')?.addEventListener("click", () => marcar("velitas"));
  el.querySelector('[data-pp="demo"]').addEventListener("click", () => marcar("demo"));
}
function alCambiar() {
  const s = seccion();
  if (s === "senal" || s === "trades") marcar(s);
  if (s === "estrategias" || s === "estrategia") marcar("estrategias");
  if (s === "inicio") { pintarLista(); if (!capa && !leer().visto) bienvenida(); }
}

// ---------- arranque ----------
window.Guia = {activa, abrir: bienvenida};
document.querySelectorAll("[data-guia]").forEach(b => { b.onclick = bienvenida; });
q("btnAyuda").onclick = ayuda;
Promise.resolve(window.Cuenta && window.Cuenta.lista).then(yo => {
  quien = (yo && yo.usuario) || "";
  addEventListener("hashchange", alCambiar);
  alCambiar();                       // si entró por un aviso (#senal/…), el recorrido espera a que llegue a Inicio
});
})();

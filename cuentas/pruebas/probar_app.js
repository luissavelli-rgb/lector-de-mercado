// Prueba la app real en un navegador con un Supabase simulado. Uso: node cuentas/pruebas/probar_app.js [carpeta de capturas]
const {chromium} = require("playwright"), http = require("http"), fs = require("fs"), path = require("path"), assert = require("assert");
const DOCS = path.join(__dirname, "../../docs"), SALIDA = process.argv[2];
const CONFIG = `window.CUENTA_CONFIG={url:"https://prueba.supabase.co",llave:"sb_publishable_x",responsable:{nombre:"Nombre de prueba",direccion:"Calle 1",correo:"hola@x.co",telefono:"300"}}`;
const TIPOS = {".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".png": "image/png"};
const srv = http.createServer((q, r) => {
  const f = path.join(DOCS, q.url.split("?")[0].replace(/\/$/, "/index.html"));
  if (!f.startsWith(DOCS) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, {"content-type": TIPOS[path.extname(f)] || "application/octet-stream"}); r.end(fs.readFileSync(f));
});
const b64 = o => Buffer.from(JSON.stringify(o)).toString("base64url");
(async () => {
  await new Promise(r => srv.listen(0, r)); const base = `http://localhost:${srv.address().port}/`;
  const nav = await chromium.launch(), usuario = {id: "00000000-0000-0000-0000-000000000002", email: "ana@x.co", aud: "authenticated", app_metadata: {}, user_metadata: {}};
  const abrir = async (yo, {config = CONFIG, sesion = true, hash = "", datos = n => n === "prueba.json" ? {hola: 1} : null} = {}) => {
    const ctx = await nav.newContext({viewport: {width: 390, height: 844}, serviceWorkers: "block"}), p = await ctx.newPage(); p.setDefaultTimeout(6000);
    p.llamadas = []; p.errores = []; p.publicas = []; p.yo = yo; p.on("pageerror", e => p.errores.push(e.message));
    await p.route(u => !u.href.startsWith(base), r => { const u = r.request().url(); if (/\/estado\/(estado|cripto|descubrimientos)\.json/.test(u)) p.publicas.push(u); return r.abort(); });
    await p.route(/cuenta-config\.js/, r => r.fulfill({contentType: "text/javascript", body: config}));
    const cors = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"};
    await p.route("https://prueba.supabase.co/**", r => {
      const u = new URL(r.request().url()), n = u.pathname.split("/").pop();
      if (r.request().method() === "OPTIONS") return r.fulfill({status: 200, headers: cors});
      if (u.pathname.includes("/authorize")) { p.llamadas.push(["authorize", u.searchParams.get("provider")]); return r.fulfill({body: "google"}); }
      const cuerpo = r.request().postDataJSON() || {}; p.llamadas.push([n, cuerpo]);
      const resp = {mi_cuenta: () => p.yo, registrarme: () => { p.yo = {...p.yo, pendiente: !p.yo.invitado, acepto: true, usuario: cuerpo.usuario_nuevo}; return null; },
        puedo_registrarme: () => cuerpo.codigo === "bueno", enlace: () => ({codigo: cuerpo.accion === "cambiar" ? "nuevo2" : "bueno", activo: cuerpo.accion !== "apagar"}),
        borrar_mi_cuenta: () => { p.yo = {invitado: false}; return null; },
        leer_datos: () => { const d = datos(cuerpo.nombre_archivo); return d && {actualizado: "t1", contenido: cuerpo.ya_tengo ? null : d}; },
        resumen_uso: () => ({activos: 1, vuelven: 1, visitas: 14, secciones: [{nombre: "inicio", personas: 1, veces: 20}, {nombre: "trades", personas: 1, veces: 4}],
          salidas: [{nombre: "inicio", veces: 9}, {nombre: "trades", veces: 5}],
          comentarios: [{nombre: "Ana", cuando: "2026-12-24T15:00:00Z", pantalla: "inicio", texto: "No entendí el 54% <b>x</b>"}],
          personas: [{correo: "admin@x.co", nombre: "Admin", activo: true, es_admin: true, entro: true}, {correo: "ana@x.co", nombre: "Ana", activo: true, entro: true, ultima: "2026-12-24T15:00:00Z", dias: 3, visitas: 5, senales: 1, trades: 2},
            {correo: "dani@x.co", nombre: "Dani Gómez", usuario: "dani.g", activo: false, pendiente: true, pidio: "2026-12-27T15:00:00Z", entro: true}, {correo: "beto@x.co", nombre: "Beto", activo: true, entro: false}, {correo: "caro@x.co", nombre: "Caro", activo: false, entro: true}]})}[n];
      return r.fulfill({status: 200, headers: cors, contentType: "application/json", body: JSON.stringify(resp ? resp() ?? null : null)});
    });
    if (sesion) await ctx.addInitScript(([k, v]) => { if (!sessionStorage.getItem("_p")) { sessionStorage.setItem("_p", 1); localStorage.setItem(k, v); } }, ["sb-prueba-auth-token",
      JSON.stringify({access_token: `${b64({alg: "HS256"})}.${b64({sub: usuario.id, exp: 4e9})}.x`, refresh_token: "r", token_type: "bearer", expires_in: 3600, expires_at: 4e9, user: usuario})]);
    await p.goto(base + hash); return p;
  };
  const foto = async (p, n) => { if (SALIDA) await p.screenshot({path: `${SALIDA}/${n}.png`, fullPage: n === "uso"}); };
  const nombres = p => p.llamadas.map(x => x[0]), ok = t => console.log("ok:", t);
  const ANA = {invitado: true, acepto: false, version: "2026-12-27", usuario: null, nombre: "Ana", es_admin: false};

  let p = await abrir(null, {config: "window.CUENTA_CONFIG={}"});
  await p.waitForTimeout(500); assert.equal(await p.locator(".cta-fondo").count(), 0); assert.equal(p.llamadas.length, 0);
  assert.equal(await p.evaluate(() => Cuenta.lista), null); ok("sin configurar, la app sigue igual y no se guarda nada");

  p = await abrir(null, {sesion: false, hash: "#trades"}); await p.waitForSelector(".google"); await foto(p, "entrada");
  assert.deepEqual(p.llamadas, []); await p.click(".google"); await p.waitForTimeout(500);
  assert.deepEqual(p.llamadas[0], ["authorize", "google"]); ok("sin sesión pide Google y no registra nada antes");

  p = await abrir({invitado: false, acepto: false}); await p.waitForSelector("text=Te falta el enlace de invitación"); await foto(p, "sin-invitacion");
  assert.deepEqual([...new Set(nombres(p))], ["mi_cuenta"]); ok("sin invitación no entra");

  p = await abrir(ANA); await p.waitForSelector(".aceptar"); await foto(p, "permiso");
  await p.waitForTimeout(300); assert(!nombres(p).includes("registrar_uso")); assert(await p.isDisabled(".aceptar"));
  await p.check("#ctaDatos"); assert(await p.isDisabled(".aceptar")); await p.check("#ctaEdad"); assert(await p.isDisabled(".aceptar")); await p.fill("#ctaUsuario", "Ana.R"); await p.click(".aceptar");
  await p.waitForFunction(() => window.Cuenta && Cuenta.yo); assert.equal(await p.locator(".cta-fondo").count(), 0);
  assert.deepEqual(p.llamadas.find(x => x[0] === "registrarme")[1], {codigo: "", usuario_nuevo: "ana.r", version_leida: "2026-12-27", mayor_de_edad: true}); ok("solo entra con usuario y las dos casillas");

  // enlace para registrarse
  const nadie = {invitado: false, acepto: false, usuario: null, version: "2026-12-27"}, previa = p;
  p = await abrir(null, {sesion: false, hash: "?i=bueno#trades"}); await p.waitForSelector("text=Crea tu cuenta"); await foto(p, "enlace-entrada");
  assert.equal(p.url(), base + "#trades");
  p = await abrir(nadie, {hash: "?i=bueno"}); await p.waitForSelector("#ctaUsuario"); await p.fill("#ctaUsuario", "caro"); await p.check("#ctaDatos"); await p.check("#ctaEdad"); await foto(p, "enlace-registro");
  await p.click(".aceptar"); await p.waitForSelector("text=24 horas >> visible=true"); await p.waitForSelector(".revisar"); await foto(p, "enlace-espera");
  assert(!nombres(p).includes("leer_datos") && !nombres(p).includes("registrar_uso"));
  assert.equal(p.llamadas.find(x => x[0] === "registrarme")[1].codigo, "bueno"); assert.equal(await p.evaluate(() => localStorage.getItem("cta_codigo")), null); assert.deepEqual(p.errores, []);
  p.yo = {...p.yo, pendiente: false, invitado: true}; await p.click(".revisar"); await p.waitForFunction(() => window.Cuenta && Cuenta.yo);
  p = await abrir(nadie, {hash: "?i=viejo"}); await p.waitForSelector("text=Este enlace ya no sirve"); await foto(p, "enlace-viejo"); await p.fill("#ctaEnlace", "hola que tal"); await p.click(".seguir"); await p.waitForSelector("text=Ese no parece el enlace");
  await p.fill("#ctaEnlace", "Entra aquí: https://luissavelli-rgb.github.io/lector-de-mercado/?i=bueno"); await p.click(".seguir"); await p.waitForSelector("#ctaUsuario");
  ok("con el enlace pide su cuenta, espera y entra al ser aprobada; con uno viejo no");
  p = previa;

  await p.evaluate(() => { location.hash = "#trades"; }); await p.waitForTimeout(100);
  await p.evaluate(() => { location.hash = "#senal/" + encodeURIComponent("hor|EUR/USD|123"); }); await p.waitForTimeout(100);
  assert.deepEqual(await p.evaluate(async () => [await Cuenta.leer("prueba.json"), await Cuenta.leer("prueba.json")]), [{hola: 1}, {hola: 1}]); ok("lee datos y reutiliza lo que no cambió");
  await p.evaluate(() => Cuenta.comentar()); await p.fill("textarea", "Me perdí"); await p.click(".enviar"); await p.waitForSelector("text=Gracias"); await p.click(".volver");
  assert.deepEqual(p.llamadas.find(x => x[0] === "enviar_comentario")[1], {texto_comentario: "Me perdí", en_pantalla: "senal"}); ok("comentario enviado");
  await p.evaluate(() => Cuenta.abrir()); await p.waitForSelector(".fuera"); assert.equal(await p.locator(".uso").count(), 0); await foto(p, "cuenta");
  await p.click(".fuera"); await p.waitForSelector(".google");
  const ev = p.llamadas.filter(x => x[0] === "registrar_uso").flatMap(x => x[1].lista).map(e => e.tipo + ":" + e.detalle);
  assert(["entrada:", "seccion:inicio", "seccion:trades", "senal:hor"].every(x => ev.includes(x)), ev.join()); assert(!ev.join().includes("EUR")); ok("uso anotado: " + ev.join("  "));
  assert.deepEqual(p.errores, []);

  // la app pinta con la copia privada, sin pedir la pública; si el bot aún no la subió, usa la pública de respaldo
  const vacio = {mercados: [], proximas: [], alertas: [], trades: [], recientes: [], estrategias: [], sesiones: []};
  const deBot = process.env.DATOS ? n => JSON.parse(fs.readFileSync(path.join(process.env.DATOS, n))) : n => n === "estado.json" ? {generado: new Date().toISOString(), ...vacio} : null;
  p = await abrir({...ANA, acepto: true, usuario: "ana.r"}, {datos: deBot}); await p.waitForFunction(() => localStorage.getItem("estado")); await p.waitForTimeout(500);
  assert.equal(p.publicas.filter(u => u.includes("/estado.json")).length, 0); await p.click("#bvEntrar"); await p.evaluate(() => document.getElementById("alarma").classList.remove("on")); await foto(p, "app-con-cuenta");
  await p.evaluate(() => { location.hash = "#ajustes"; }); assert(await p.isVisible("[data-cuenta=abrir]")); await foto(p, "ajustes");
  await p.click("[data-cuenta=abrir]"); await p.waitForSelector(".fuera"); assert.deepEqual(p.errores, []); ok("la app lee la copia privada y Mi cuenta abre desde Ajustes");
  p = await abrir({...ANA, acepto: true, usuario: "ana.r"}, {datos: () => null}); await p.waitForFunction(() => Cuenta.yo); await p.waitForTimeout(500);
  assert(p.publicas.some(u => u.includes("/estado.json"))); ok("sin copia privada todavía, usa la pública");

  p = await abrir({...ANA, acepto: true, usuario: "ana.r"}); await p.waitForFunction(() => Cuenta.yo); await p.evaluate(() => { localStorage.setItem("codigo", "x"); Cuenta.abrir(); });
  await p.click(".borrar"); await p.click(".si"); await p.waitForSelector(".google"); assert(nombres(p).includes("borrar_mi_cuenta"));
  assert.equal(await p.evaluate(() => localStorage.getItem("codigo")), null); ok("borrar la cuenta la cierra y limpia el teléfono");

  p = await abrir({...ANA, acepto: true, usuario: "ana.r"}, {hash: "uso.html"}); await p.waitForURL(base); ok("quien no administra no ve la página de uso");
  p = await abrir({...ANA, acepto: true, usuario: "ana.r", es_admin: true}, {hash: "uso.html"}); await p.waitForSelector(".persona"); await foto(p, "uso");
  await p.click("#solicitudes .si"); await p.waitForSelector("text=dani@x.co ya puede entrar"); assert.equal(p.llamadas.filter(x => x[0] === "invitar").at(-1)[1].correo_nuevo, "dani@x.co");
  assert.equal(await p.inputValue("#enlaceUrl"), base + "?i=bueno"); await p.click("#cambiar"); await p.waitForFunction(() => document.getElementById("enlaceUrl").value.endsWith("nuevo2"));
  await p.click("#prender"); await p.waitForSelector("text=El enlace está apagado"); assert(!await p.isVisible("#enlaceUrl"));
  assert.equal(await p.locator("blockquote b").count(), 0); await p.fill("[name=correo]", "nueva@x.co"); await p.click("#invitar button");
  await p.waitForSelector("text=nueva@x.co ya puede entrar"); assert(nombres(p).includes("invitar") && !nombres(p).includes("registrar_uso"));
  await p.click("[data-correo='beto@x.co']"); await p.waitForSelector("text=beto@x.co ya no puede entrar"); assert.deepEqual(p.errores, []); ok("la administradora invita y quita");
  assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  await nav.close(); srv.close(); console.log("TODO BIEN");
})().catch(e => { console.error(e); process.exit(1); });

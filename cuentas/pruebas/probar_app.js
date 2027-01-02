// Prueba la app real en un navegador con un Supabase simulado. Uso: node cuentas/pruebas/probar_app.js [carpeta de capturas]
const {chromium} = require("playwright"), http = require("http"), fs = require("fs"), path = require("path"), assert = require("assert");
const DOCS = path.join(__dirname, "../../docs"), SALIDA = process.argv[2];
const CONFIG = `window.CUENTA_CONFIG={url:"https://prueba.supabase.co",llave:"sb_publishable_x",responsable:{nombre:"Nombre de prueba",direccion:"Calle 1",correo:"hola@x.co",telefono:"300"},prueba:{entrada:"enlaces",dias:7,precio:"$30.000"}}`;
const TIPOS = {".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".png": "image/png"};
const srv = http.createServer((q, r) => {
  const f = path.join(DOCS, q.url.split("?")[0].replace(/\/$/, "/index.html"));
  if (!f.startsWith(DOCS) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, {"content-type": TIPOS[path.extname(f)] || "application/octet-stream"}); r.end(fs.readFileSync(f));
});
const RANGOS = [[1, "🌱", "Semilla", {}, "Acceso a la comunidad"], [2, "🕯️", "Aprendiz", {lecciones: 3, dias_demo: 7}, "Insignia y reto semanal"], [3, "📖", "Constante", {dias_activos: 30, anotaciones: 20}, "Insignia de constancia en tu perfil"],
  [4, "🧭", "Guía", {dias_activos: 90, ayudas: 10}, "Clase en grupo pequeño cada mes"], [5, "🛡️", "Mentor", {elegido: 1}, "Ayudas a cuidar y moderar la comunidad"]].map(([orden, icono, nombre, pide, beneficio]) => ({orden, icono, nombre, pide, beneficio}));
// perfil de mentira, con la misma forma que mi_perfil() y ver_perfil() en esquema.sql
const perfil = (p, c) => {
  const m = p.mio ||= {usuario: "ana.r", codigo: "xyz9876", nivel: 2, puntos: 96, rango: RANGOS[0], frase: "", foto: null, color: 0, dias: 8, desde: "2026-12", rangos: RANGOS, por: {aprender: 40, demo: 40, constancia: 16}, aprendido: ["leccion-1", "leccion-2"], hoy: false,
    avance: {lecciones: 2, dias_demo: 4, dias_activos: 8, anotaciones: 3, ayudas: 0, elegido: 0}, cuenta: {gano: 5, perdio: 4, espere: 2},
    practicas: [{id: 2, cuando: "2026-12-31T15:00:00Z", mercado: "EUR/USD", resultado: "perdio", nota: "Entré tarde <b>x</b>"}, {id: 1, cuando: "2026-12-30T15:00:00Z", mercado: "Oro", resultado: "espere", nota: "No había señal"}]};
  return {mi_perfil: () => m, ver_perfil: () => c.de === "yumi" ? {usuario: "yumi", nivel: 6, puntos: 810, rango: RANGOS[p.mentor ? 4 : 3], frase: "Un día a la vez", foto: p.sinFoto ? null : m.foto || "data:image/jpeg;base64,/9j/4AAQ", color: 4, dias: 95, desde: "2026-12"} : null,
    guardar_perfil: () => { if (/300/.test(c.frase_nueva)) return {error: "frase_con_contacto"}; if (c.usuario_nuevo === "yumi") return {error: "usuario_ocupado"}; m.usuario = c.usuario_nuevo; m.color = c.color_nuevo; m.frase = c.frase_nueva; if (c.foto_nueva !== null) m.foto = c.foto_nueva || null; return null; },
    anotar_practica: () => { m.practicas.unshift({id: 3, cuando: new Date().toISOString(), mercado: c.mercado_de, resultado: c.resultado_de, nota: c.nota_de}); m.cuenta[c.resultado_de]++; m.hoy = true; return null; },
    borrar_practica: () => { m.practicas = m.practicas.filter(x => x.id !== c.cual); return null; }, anotar_aprendido: () => { m.aprendido.push(c.que); m.avance.lecciones++; return null; },
    quitar_foto: () => { p.sinFoto = true; return null; }, nombrar_mentor: () => { p.mentor = c.si; return null; }};
};
const b64 = o => Buffer.from(JSON.stringify(o)).toString("base64url");
(async () => {
  await new Promise(r => srv.listen(0, r)); const base = `http://localhost:${srv.address().port}/`;
  const nav = await chromium.launch(), usuario = {id: "00000000-0000-0000-0000-000000000002", email: "ana@x.co", aud: "authenticated", app_metadata: {}, user_metadata: {full_name: "Ana Niño Ruíz"}};
  const abrir = async (yo, {config = CONFIG, sesion = true, hash = "", ua, datos = n => n === "prueba.json" ? {hola: 1} : null} = {}) => {
    const ctx = await nav.newContext({viewport: {width: 390, height: 844}, deviceScaleFactor: SALIDA ? 2 : 1, serviceWorkers: "block", ...(ua ? {userAgent: ua} : {})}), p = await ctx.newPage(); p.setDefaultTimeout(6000);
    p.llamadas = []; p.errores = []; p.publicas = []; p.yo = yo; p.on("pageerror", e => p.errores.push(e.message));
    await p.route(u => !u.href.startsWith(base), r => { const u = r.request().url(); if (/\/estado\/(estado|cripto|descubrimientos)\.json/.test(u)) p.publicas.push(u); return r.abort(); });
    await p.route(/cuenta-config\.js/, r => r.fulfill({contentType: "text/javascript", body: config}));
    const cors = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"};
    await p.route("https://prueba.supabase.co/**", r => {
      const u = new URL(r.request().url()), n = u.pathname.split("/").pop();
      if (r.request().method() === "OPTIONS") return r.fulfill({status: 200, headers: cors});
      if (u.pathname.includes("/authorize")) { p.llamadas.push(["authorize", u.searchParams.get("provider")]); return r.fulfill({body: "google"}); }
      if (u.pathname.startsWith("/storage/")) { p.llamadas.push([r.request().method() === "POST" ? "sube" : "baja", u.pathname, (r.request().postDataBuffer() || "").length]); return r.request().method() === "POST" ? r.fulfill({status: p.fotoMala ? 400 : 200, headers: cors, contentType: "application/json", body: '{"Key":"x","Id":"x"}'}) : r.fulfill({headers: cors, contentType: "image/jpeg", body: fs.readFileSync(process.env.GRAFICA || path.join(DOCS, "equipo-512.png"))}); }
      const cuerpo = r.request().postDataJSON() || {}; p.llamadas.push([n, cuerpo]);
      if (n === "leer-foto") return r.fulfill({status: p.foto[0], headers: cors, contentType: "application/json", body: JSON.stringify(p.foto[1])});
      const resp = {mi_cuenta: () => p.yo, registrarme: () => { p.yo = {...p.yo, pendiente: !p.yo.invitado, acepto: true, usuario: cuerpo.usuario_nuevo}; return null; },
        solicitar: () => { if (cuerpo.usuario_nuevo === "ocupado") return {error: "usuario_ocupado"}; const ya = p.yo.prueba_entrada === "enlaces" && (cuerpo.codigo === "bueno" || cuerpo.referido); p.yo = {...p.yo, pendiente: !ya, invitado: !!ya, prueba_hasta: ya ? new Date(Date.now() + 7 * 864e5 - 5e3).toISOString() : null, acepto: true, usuario: cuerpo.usuario_nuevo, nombre: cuerpo.nombre_nuevo}; return null; },
        quien_invita: () => cuerpo.codigo_de === "abc1234" ? "yumi" : null, mis_referidos: () => ({codigo: "xyz9876", pidieron: 3, activas: 2, apagado: !!p.apagado, ...(p.pagan != null ? {pagan: p.pagan} : {})}), ...perfil(p, cuerpo), ...(p.muro ? p.muro(cuerpo) : {}), quiero_seguir: () => { p.yo = {...p.yo, sigue: true}; return null; },
        puedo_registrarme: () => cuerpo.codigo === "bueno", enlace: () => ({codigo: cuerpo.accion === "cambiar" ? "nuevo2" : "bueno", activo: cuerpo.accion !== "apagar"}),
        borrar_mi_cuenta: () => { p.yo = {invitado: false}; return null; },
        leer_datos: () => { const d = datos(cuerpo.nombre_archivo); return d && {actualizado: "t1", contenido: cuerpo.ya_tengo ? null : d}; },
        resumen_uso: () => ({activos: 1, vuelven: 1, visitas: 14, secciones: [{nombre: "inicio", personas: 1, veces: 20}, {nombre: "trades", personas: 1, veces: 4}],
          salidas: [{nombre: "inicio", veces: 9}, {nombre: "trades", veces: 5}],
          comentarios: [{nombre: "Ana", cuando: "2026-12-24T15:00:00Z", pantalla: "inicio", texto: "No entendí el 54% <b>x</b>"}],
          personas: [{correo: "admin@x.co", nombre: "Admin", activo: true, es_admin: true, entro: true}, {correo: "ana@x.co", nombre: "Ana", activo: true, entro: true, ultima: "2026-12-24T15:00:00Z", dias: 3, visitas: 5, senales: 1, trades: 2},
            {correo: "dani@x.co", nombre: "Dani Gómez", usuario: "dani.g", telefono: "3001234567", invito: "Yumi <b>x</b>", con_enlace: false, activo: false, pendiente: true, pidio: "2026-12-27T15:00:00Z", entro: true}, {correo: "beto@x.co", nombre: "Beto", activo: true, entro: false}, {correo: "eva@x.co", nombre: "Eva", usuario: "eva", telefono: "3009998877", activo: true, entro: true, prueba_hasta: new Date(Date.now() + 3 * 864e5 - 5e3).toISOString(), referido_por: "ana.r"}, {correo: "fer@x.co", nombre: "Fer", usuario: "fer", activo: true, entro: true, prueba_hasta: "2026-12-30T00:00:00Z", sigue: "2026-12-31T00:00:00Z", trajo: 4, trajo_activas: 3}, {correo: "caro@x.co", nombre: "Caro", activo: false, entro: true}]})}[n];
      const da = resp ? resp() ?? null : null;
      if (da && da.error) return r.fulfill({status: 400, headers: cors, contentType: "application/json", body: JSON.stringify({message: da.error, code: "P0001"})});
      return r.fulfill({status: 200, headers: cors, contentType: "application/json", body: JSON.stringify(da)});
    });
    if (sesion) await ctx.addInitScript(([k, v]) => { if (!sessionStorage.getItem("_p")) { sessionStorage.setItem("_p", 1); localStorage.setItem(k, v); } }, ["sb-prueba-auth-token",
      JSON.stringify({access_token: `${b64({alg: "HS256"})}.${b64({sub: usuario.id, exp: 4e9})}.x`, refresh_token: "r", token_type: "bearer", expires_in: 3600, expires_at: 4e9, user: usuario})]);
    await p.goto(base + hash); return p;
  };
  const foto = async (p, n) => { if (SALIDA) await p.screenshot({path: `${SALIDA}/${n}.png`, fullPage: n === "uso"}); };
  const nombres = p => p.llamadas.map(x => x[0]), ok = t => console.log("ok:", t);
  const ANA = {invitado: true, acepto: false, version: "2026-12-27", usuario: null, nombre: "Ana", es_admin: false};

  // el nombre vive en marca.js y en el manifest; los archivos de la marca existen
  const lee = f => fs.readFileSync(path.join(DOCS, f), "utf8"), nombre = lee("marca.js").match(/nombre: "([^"]+)"/)[1], mani = JSON.parse(lee("manifest.webmanifest"));
  assert.equal(mani.name, nombre); assert.equal(mani.short_name, lee("marca.js").match(/corto: "([^"]+)"/)[1]);
  for (const f of ["app.js", "cuenta.js", "muro.js", "perfil.js", "guia.js", "uso.html"]) assert(!/Lector de Mercado/.test(lee(f)) && !lee(f).replace(/<title>.*<\/title>/, "").includes(nombre), "nombre escrito a mano en " + f);
  for (const f of [...mani.icons.map(i => i.src), ...lee("sw.js").match(/ninja-[\w-]+\.\w+/g)]) assert(fs.existsSync(path.join(DOCS, f)), f);
  ok("marca: un solo nombre, íconos completos");
  let p = await abrir(null, {config: "window.CUENTA_CONFIG={}"});
  await p.waitForTimeout(500); assert.equal(await p.locator(".cta-fondo").count(), 0); assert.equal(p.llamadas.length, 0);
  assert.equal(await p.evaluate(() => Cuenta.lista), null); ok("sin configurar, la app sigue igual y no se guarda nada");

  p = await abrir(null, {sesion: false, hash: "#trades"}); await p.waitForSelector(".google"); await foto(p, "entrada");
  assert.deepEqual(p.llamadas, []); await p.click(".google"); await p.waitForTimeout(500);
  assert.deepEqual(p.llamadas[0], ["authorize", "google"]); ok("sin sesión pide Google y no registra nada antes");

  p = await abrir({invitado: false, acepto: false, abierto: false}); await p.waitForSelector("text=Ahora no recibimos"); await foto(p, "cerrado");
  assert.deepEqual([...new Set(nombres(p))], ["mi_cuenta"]); ok("con las solicitudes apagadas nadie nuevo entra");
  p = await abrir({invitado: false, acepto: false, abierto: true, fuera: true}); await p.waitForSelector("text=Esta cuenta no tiene acceso"); await foto(p, "sin-acceso"); ok("a quien se rechazó no se le pide otra vez");

  p = await abrir(ANA); await p.waitForSelector(".aceptar"); await foto(p, "permiso");
  await p.waitForTimeout(300); assert(!nombres(p).includes("registrar_uso")); assert.equal(await p.locator("#ctaNombre").count(), 0); assert.equal(await p.inputValue("#ctaUsuario"), "ana.nino.ruiz");
  await p.click(".aceptar"); await p.waitForSelector("text=Falta autorizar"); await p.check("#ctaDatos"); await p.click(".aceptar"); await p.waitForSelector("text=solo para mayores de 18"); await p.check("#ctaEdad");
  await p.fill("#ctaUsuario", "a"); await p.click(".aceptar"); assert(!nombres(p).includes("registrarme")); await p.fill("#ctaUsuario", "Ana.R"); await p.click(".aceptar");
  await p.waitForFunction(() => window.Cuenta && Cuenta.yo); assert.equal(await p.locator(".cta-fondo").count(), 0);
  assert.deepEqual(p.llamadas.find(x => x[0] === "registrarme")[1], {codigo: "", usuario_nuevo: "ana.r", version_leida: "2026-12-27", mayor_de_edad: true}); ok("solo entra con usuario y las dos casillas");

  // enlace: Google, tres datos, espera y entrada sola
  const nadie = {invitado: false, acepto: false, usuario: null, version: "2026-12-27", abierto: true}, previa = p;
  p = await abrir(null, {sesion: false, hash: "?i=bueno#trades"}); await p.waitForSelector("text=Te invitaron"); await foto(p, "enlace-entrada"); if (SALIDA) { await p.evaluate(() => { document.querySelector(".cta-fondo").scrollTop = 420; }); await foto(p, "enlace-entrada-2"); await p.evaluate(() => { document.querySelector(".cta-fondo").scrollTop = 9999; }); await foto(p, "enlace-entrada-3"); }
  assert(await p.isVisible("text=7 días gratis, sin tarjeta")); assert(await p.evaluate(() => { const c = document.querySelector(".cta-fondo"); return c.scrollWidth <= c.clientWidth; }));
  assert.equal(p.url(), base + "#trades");
  p = await abrir(nadie, {hash: "?i=bueno"}); await p.waitForSelector("#ctaNombre"); await foto(p, "enlace-registro"); assert.equal(await p.inputValue("#ctaNombre"), "Ana Niño Ruíz");
  await p.click(".aceptar"); await p.waitForSelector("text=Escribe quién te invitó,"); await p.fill("#ctaInvito", "Yumi"); await p.fill("#ctaTel", "300 12"); await p.check("#ctaDatos"); await p.check("#ctaEdad");
  await p.click(".aceptar"); await p.waitForSelector("text=Revisa tu WhatsApp"); await p.fill("#ctaTel", "300 123-4567"); await p.fill("#ctaUsuario", "ocupado"); await p.click(".aceptar");
  await p.waitForSelector("text=ya está en uso"); assert(/^ocupado\d\d$/.test(await p.inputValue("#ctaUsuario"))); await p.evaluate(() => { window.CUENTA_ESPERA = 300; }); await p.addInitScript(() => { window.CUENTA_ESPERA = 300; });
  await p.click(".aceptar"); await p.waitForSelector(".cta-espera"); await foto(p, "enlace-espera");
  const pidio = p.llamadas.filter(x => x[0] === "solicitar").at(-1)[1]; assert.deepEqual({...pidio, usuario_nuevo: "x"}, {codigo: "bueno", usuario_nuevo: "x", version_leida: "2026-12-27", mayor_de_edad: true, nombre_nuevo: "Ana Niño Ruíz", quien_invito: "Yumi", referido: null, telefono_nuevo: "3001234567"});
  await p.waitForTimeout(700); assert(!nombres(p).includes("leer_datos") && !nombres(p).includes("registrar_uso")); assert.equal(await p.evaluate(() => Cuenta.yo), null);
  p.yo = {...p.yo, pendiente: false, invitado: true}; await p.waitForFunction(() => window.Cuenta && Cuenta.yo); assert.deepEqual(p.errores, []);
  const quietas = nombres(p).filter(x => x === "mi_cuenta").length; await p.waitForTimeout(700); assert.equal(nombres(p).filter(x => x === "mi_cuenta").length, quietas);
  ok("con el enlace llena sus datos, espera, y la app se abre sola al aprobar");
  p = await abrir(nadie); await p.waitForSelector("#ctaNombre"); assert(!/enlace/i.test(await p.innerText(".cta-caja")));
  await p.fill("#ctaNombre", ""); await p.click(".aceptar"); await p.waitForSelector("text=Escribe tu nombre."); ok("sin el enlace también puede pedir acceso, sin pegar nada");
  p = await abrir(nadie, {hash: "?i=bueno"}); await p.waitForSelector("#ctaNombre"); await p.click(".no"); await p.waitForSelector("text=Te invitaron"); ok("usar otra cuenta no pierde la invitación");
  // prueba gratis: entra de una vez, con el enlace de un miembro
  const libre = {...nadie, prueba_entrada: "enlaces"};
  p = await abrir(libre, {hash: "?r=abc1234"}); await p.waitForSelector("text=Te invitó yumi"); await foto(p, "prueba-registro"); assert.equal(await p.locator("#ctaInvito").count(), 0); await p.check("#ctaDatos"); await p.check("#ctaEdad");
  await p.click("text=Empezar ahora"); await p.waitForFunction(() => window.Cuenta && Cuenta.yo); const sol = p.llamadas.find(x => x[0] === "solicitar")[1]; assert.equal(sol.referido, "abc1234"); assert.equal(sol.quien_invito, "yumi");
  assert.equal(await p.evaluate(() => localStorage.getItem("cta_ref")), null);
  await p.evaluate(() => Cuenta.abrir()); await p.waitForSelector("text=te quedan 7 días"); await p.click(".invitar"); await p.waitForSelector(".cta-codigo"); await foto(p, "invitar"); assert.equal(await p.inputValue("#ctaMio"), base + "?r=xyz9876"); assert.deepEqual(p.errores, []);
  p = await abrir(libre, {hash: "?r=malo"}); await p.waitForSelector("#ctaInvito"); await p.waitForSelector("text=Enviar solicitud"); ok("el enlace de un miembro empieza la prueba y queda anotado; un código malo no");
  await p.addInitScript(() => { window.CUENTA_ESPERA = 300; });
  p = await abrir({...nadie, acepto: true, usuario: "ana.r", terminada: true, prueba_hasta: "2026-12-30T00:00:00Z"}); await p.evaluate(() => { window.CUENTA_ESPERA = 300; }); await p.waitForSelector("text=Tu prueba gratis terminó"); await foto(p, "prueba-termino");
  assert(!nombres(p).includes("leer_datos")); await p.click(".sigo"); await p.waitForSelector("text=Gracias, ya lo sabemos"); p.yo = {...p.yo, terminada: false, invitado: true, prueba_hasta: null}; await p.waitForFunction(() => window.Cuenta && Cuenta.yo); ok("al terminar la prueba dice si quiere seguir, y vuelve sola al darle acceso");
  for (const [ua, dice, liga] of [["Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Instagram 350.0", "Abrir en Safari", "x-safari-https://"], ["Mozilla/5.0 (Linux; Android 14; wv) AppleWebKit/537.36 Chrome/130 Mobile Safari/537.36; wv)", "Abrir en Chrome", "intent://"]]) {
    p = await abrir(null, {sesion: false, hash: "?i=bueno", ua}); await p.waitForSelector(".afuera"); assert.equal((await p.innerText(".afuera")).trim(), dice);
    const h = await p.getAttribute(".afuera", "href"); assert(h.startsWith(liga) && h.includes("?i=bueno"), h); await foto(p, "otra-app-" + liga.slice(0, 6)); }
  ok("dentro de Instagram y similares lleva al navegador con la invitación");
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

  // la app pinta con la copia privada, y nunca pide una pública, tampoco si el bot aún no la subió
  const vacio = {mercados: [], proximas: [], alertas: [], trades: [], recientes: [], estrategias: [], sesiones: []};
  const deBot = process.env.DATOS ? n => JSON.parse(fs.readFileSync(path.join(process.env.DATOS, n))) : n => n === "estado.json" ? {generado: new Date().toISOString(), ...vacio} : null;
  p = await abrir({...ANA, acepto: true, usuario: "ana.r"}, {datos: deBot}); await p.waitForFunction(() => localStorage.getItem("estado")); await p.waitForTimeout(500);
  assert.equal(p.publicas.length, 0); await p.click("#guia [data-salir]"); await foto(p, "app-con-cuenta");
  await p.evaluate(() => { location.hash = "#ajustes"; }); assert(await p.isVisible("[data-cuenta=abrir]")); await foto(p, "ajustes");
  await p.click("[data-cuenta=abrir]"); await p.waitForSelector(".fuera"); assert.deepEqual(p.errores, []); ok("la app lee la copia privada y Mi cuenta abre desde Ajustes");
  p = await abrir({...ANA, acepto: true, usuario: "ana.r"}, {datos: () => null}); await p.waitForFunction(() => Cuenta.yo); await p.waitForTimeout(500);
  assert.equal(p.publicas.length, 0); assert.deepEqual(p.errores, []); ok("sin datos todavía, espera sin pedir una copia pública");

  // 📷 Análisis en vivo: la foto la lee la IA (simulada); el consejo y los % salen de nuestros datos
  const min = n => new Date(Date.now() + n * 60e3).toISOString();
  const fila = (m, que, sube) => ({min: m, que, lado: sube >= 50 ? "sube" : "baja", sube, baja: 99.6 - sube, margen: 1.2, n: 8123, abajo: -0.0004, arriba: 0.0005});
  const mercado = (nombre, mas) => ({nombre, dec: 5, precio: 1.08, piso: 1.07, techo: 1.09, atr: 0.0004, operable: true, se_mueve: true, sesiones: [], exnova: {abierto: true}, velas: [],
    pronostico: {vela: min(-6), situacion: ["sin tendencia clara", "fuerza equilibrada", "precio en medio del rango de 5 h"], filas: [fila(5, "moneda", 50.2), fila(10, "moneda", 49.6), fila(30, "leve", 52), {min: 60, que: "sin_datos"}, fila(240, "moneda", 50.4)]}, ...mas});
  const senal = {id: "gig|USD/JPY|x", estrategia: "gig", tipo: "senal", mercado: "USD/JPY", dir: "PUT", min: 30, pct: 56.6, n: 1263, precio: 1.08, vela: min(-6), hasta: min(5), texto: "x", por_que: "x"};
  const conAnalisis = {...vacio, generado: min(0), mercado_abierto: true, alertas: [senal],
    mercados: [mercado("EUR/USD"), mercado("USD/JPY"), mercado("GBP/USD", {operable: false, exnova: {abierto: false, abre: min(90)}})]};
  const moneda = (nombre, mas) => ({...mercado(nombre), dec: 1, precio: 87000, piso: 86000, techo: 88000, atr: 90, cerca: null, ...mas});
  const deCripto = {generado: min(0), estudio: {prueba: 58.2}, activas: [], registro: {n: 0, g: 0, ultimas: []}, monedas: [moneda("Bitcoin"), moneda("Ethereum", {precio: 87990, cerca: "techo"})]};
  const lectura = {es_grafico: true, mercado: "EUR/USD", mercado_escrito: "EUR/USD", otc: false, vela: "1 min", precio: 1.0801, se_ve: ["Viene bajando <b>x</b>.", "Las últimas velas son pequeñas."]};
  p = await abrir({...ANA, acepto: true, usuario: "ana.r"}, {hash: "#analisis", datos: n => ({"estado.json": conAnalisis, "cripto.json": deCripto})[n] || null}); await p.waitForFunction(() => localStorage.getItem("estado"));
  await p.addStyleTag({content: "#alarma{display:none!important}"});
  assert(await p.isVisible("#tabbar [data-tab=analisis].on")); await p.waitForSelector("text=para y mira"); await foto(p, "analisis-inicio");
  assert.equal(await p.getAttribute("#anCamara", "capture"), "environment"); assert.equal(await p.getAttribute("#anGaleria", "capture"), null);
  const imagen = process.env.FOTO || path.join(DOCS, "equipo-512.png"), dice = () => p.innerText("#anCuerpo");
  const analizar = async (cuerpo, estado = 200) => { p.foto = [estado, cuerpo]; await p.setInputFiles("#anCamara", imagen); await p.waitForFunction(() => !document.getElementById("anCamara").disabled); return dice(); };
  let t = await analizar({lectura, quedan: 9});
  assert(p.llamadas.find(x => x[0] === "leer-foto")[1].imagen.startsWith("/9j/"));
  assert(/Ahora no: no hay una ventaja clara/.test(t) && /en medio/.test(t) && /subió 50,2%/.test(t) && /Muy pocos casos/.test(t) && /misma cantidad pequeña/.test(t) && /quedan 9/.test(t), t); assert.equal(await p.locator("#anCuerpo li b").count(), 0);
  if (SALIDA) await p.screenshot({path: `${SALIDA}/analisis-resultado.png`, fullPage: true});
  await p.selectOption("#anCorregir", "USD/JPY"); assert(/Posible entrada: ⬇️ PUT 30 min/.test(await dice())); await p.waitForTimeout(700); await foto(p, "analisis-entrada");
  t = await analizar({lectura: {...lectura, otc: true}, quedan: 8}); assert(/es OTC/.test(t) && !/subió/.test(t)); await foto(p, "analisis-otc");
  t = await analizar({lectura: {...lectura, precio: 1.2}, quedan: 7}); assert(/no coincide con el precio real/.test(t));
  t = await analizar({lectura: {...lectura, mercado: "GBP/USD"}, quedan: 7}); assert(/mercado real está cerrado/.test(t) && /Abre/.test(t));
  t = await analizar({lectura: {...lectura, mercado: "otro", mercado_escrito: "EUR/GBP"}, quedan: 6}); assert(/EUR\/GBP/.test(t) && /no tengo datos/.test(t));
  t = await analizar({lectura: {...lectura, mercado: "no_se_ve"}, quedan: 5}); assert(/¿Cuál es\?/.test(t));
  t = await analizar({lectura: {...lectura, es_grafico: false}, quedan: 4}); assert(/No veo un gráfico/.test(t));
  t = await analizar({error: "limite_persona"}, 429); assert(/Ya usaste tus fotos de hoy/.test(t)); t = await analizar({}, 404); assert(/no está disponible/.test(t));
  await p.selectOption("#anMercado", "EUR/USD"); await p.waitForSelector("text=La paciencia también es operar"); assert.equal(p.llamadas.filter(x => x[0] === "leer-foto").length, 9);
  await p.selectOption("#anMercado", "Bitcoin"); await p.waitForSelector("text=Cuando una vela de 5 min cierre por encima de"); assert(/Ahora no/.test(await dice()));
  await p.selectOption("#anMercado", "Ethereum"); await p.waitForSelector("text=Espera: está cerca del techo");
  assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth)); assert.deepEqual(p.errores, []); ok("análisis: foto, corrección, OTC, precio distinto, cerrado, límite y sin foto");

  // recorrido de bienvenida, botón ? y primeros pasos
  const est = (id, icono, nombre, acierto) => ({id, icono, nombre, estado: "activa", que_es: "Qué es.", como: "Cómo.", estudio: {acierto, casos: 1263, periodo: "9 meses"}});
  const conGuia = {...conAnalisis, estrategias: [est("hor", "⏰", "Horarios", 64), est("gig", "⚡", "Vela gigante", 56.6)],
    proximas: [{id: "hor|EUR/USD|1", estrategia: "hor", mercado: "EUR/USD", dir: "CALL", min: 15, pct: 64, entrada: min(42), vence: min(57), por_que: "x"}]};
  const ANAR = {...ANA, acepto: true, usuario: "ana.r"}, datosGuia = n => ({"estado.json": conGuia, "cripto.json": deCripto})[n] || null;
  [, p] = await Promise.all([[390, 844], [360, 640]].map(async ([ancho, alto]) => {        // los dos tamaños a la vez
    const p = await abrir(ANAR, {datos: datosGuia}); await p.setViewportSize({width: ancho, height: alto}); const fo = n => foto(p, `guia-${ancho}-${n}`);
    await p.waitForSelector("text=¿Cuánto sabes de trading?"); await p.waitForFunction(() => localStorage.getItem("estado")); await p.waitForTimeout(400);
    assert(!await p.isVisible("#alarma")); await fo("0"); await p.click("[data-cero]");
    for (let n = 1; n <= 11; n++) {
      await p.waitForSelector(`text=${n} de 11`); await p.waitForTimeout(300); await fo(n);
      const r = await p.evaluate(() => { const c = document.querySelector(".guia-caja"), b = c.getBoundingClientRect(); return {arriba: b.top, abajo: b.bottom, aros: document.querySelectorAll(".guia-aros i").length, corta: c.scrollHeight - c.clientHeight, centro: c.classList.contains("centro")}; });
      assert(r.arriba >= 0 && r.abajo <= alto && r.corta <= 1, `paso ${n}: ${JSON.stringify(r)}`); assert(r.centro || r.aros === (n === 5 ? 1 : 2), `paso ${n}: aros ${r.aros}`);
      await p.click("[data-sigue]");
    }
    assert.equal(await p.locator("#guia").count(), 0); assert(await p.isVisible("text=0 de 6")); await fo("lista");
    assert(!p.llamadas.some(x => x[0] === "registrar_uso" && x[1].lista.some(e => e.detalle === "trades")));
    assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth)); assert.deepEqual(p.errores, []); return p;
  }));
  await p.click("[data-pp=trades]"); await p.waitForSelector("text=Terminadas"); await p.click("#btnAyuda"); await p.waitForSelector("#guia >> text=Trades: cómo van"); await p.waitForTimeout(300); await foto(p, "guia-ayuda");
  await p.keyboard.press("Escape"); assert(p.url().endsWith("#trades")); await p.evaluate(() => { location.hash = "#inicio"; }); await p.click("[data-pp=demo]"); assert(await p.isVisible("text=2 de 6"));
  await p.reload(); await p.waitForSelector("text=2 de 6"); assert.equal(await p.locator("#guia").count(), 0);
  await p.click("#tabbar [data-tab=aprender]"); await p.click("button[data-guia]"); await p.click("[data-base]"); await p.waitForSelector("text=1 de 10"); await p.click("[data-salir]");
  await p.click("[data-pp-ocultar]"); assert(!await p.isVisible("#primerosPasos")); assert.deepEqual(p.errores, []);
  p = await abrir(ANAR, {datos: datosGuia, hash: "#trades"}); await p.waitForFunction(() => Cuenta.yo); await p.waitForTimeout(300); assert.equal(await p.locator("#guia").count(), 0);
  await p.evaluate(() => { document.getElementById("alarma").className = "alarma"; location.hash = "#inicio"; }); await p.waitForSelector("text=¿Cuánto sabes de trading?"); ok("recorrido: una vez por persona, se salta y se repite, no tapa un aviso ni cuenta como uso");
  // los mentores salen según el momento, y la señal abierta no queda tapada por su propia guía (pasó en la v39)
  p = await abrir(ANAR, {datos: datosGuia, hash: "#aprender"}); await p.waitForFunction(() => Cuenta.yo); await p.waitForSelector("#aprMentor canvas[data-pose=ella-ensena]");
  await p.evaluate(() => { localStorage.setItem("guia:ana.r", '{"visto":1,"oculta":1}'); document.getElementById("alarma").className = "alarma"; location.hash = "#inicio"; }); await p.waitForSelector("#hero .hero-ninja"); await p.waitForTimeout(300);
  await p.evaluate(() => { const g = document.getElementById("guia"); if (g) g.remove(); document.getElementById("hero").click(); }); await p.waitForSelector("#p-senal .mentor canvas");
  assert.equal(await p.evaluate(() => getComputedStyle(document.querySelector("#p-senal .guia")).position), "static", "la guía de la señal tapa la pantalla");
  assert(await p.evaluate(() => Object.values(Mentor.FRASE).every(f => f.length === 2)) && Object.keys(await p.evaluate(() => Mentor.FRASE)).length > 10);
  // los ninjas se mueven de verdad, y se quedan quietos si el celular pide menos movimiento
  const pinta = () => p.evaluate(() => document.querySelector("#aprMentor canvas").toDataURL()); await p.evaluate(() => { location.hash = "#aprender"; }); await p.waitForSelector("#aprMentor canvas"); await p.locator("#aprMentor").scrollIntoViewIfNeeded();
  const uno = await pinta(); await p.waitForTimeout(900); assert.notEqual(await pinta(), uno); assert(await p.evaluate(() => Vida.vivos.size < 8));
  await p.emulateMedia({reducedMotion: "reduce"}); await p.evaluate(() => { document.getElementById("aprMentor").innerHTML = Mentor.tarjeta("aprende"); }); await p.waitForTimeout(200); assert(await p.isVisible("#aprMentor img")); await p.emulateMedia({reducedMotion: "no-preference"});
  ok("Tora y Shizu se mueven, y se quedan quietos si se pide menos movimiento");
  for (const [, pose] of lee("mentores.js").matchAll(/\["(el{1,2}a?-[a-z]+)"/g)) assert(fs.existsSync(path.join(DOCS, `ninja-pose-${pose}.webp`)), pose);
  assert.deepEqual(p.errores, []); ok("mentores: cada uno en su momento, y la señal se ve completa");

  // bonos, perfil y registro de práctica
  const enCalma = n => n === "estado.json" ? {generado: new Date().toISOString(), ...vacio} : null;
  const toma = async (p, n) => { if (SALIDA) { await p.setViewportSize({width: 390, height: Math.max(844, await p.evaluate(() => document.querySelector(".pantalla:not([hidden])").getBoundingClientRect().bottom + scrollY | 0))}); await p.waitForTimeout(350); await p.screenshot({path: `${SALIDA}/${n}.png`}); await p.setViewportSize({width: 390, height: 844}); } };
  const cabe = async p => { for (const w of [390, 360]) { await p.setViewportSize({width: w, height: 844}); assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll("#tabbar button")].every(b => b.scrollWidth <= b.clientWidth)), "no cabe en " + w); } await p.setViewportSize({width: 390, height: 844}); };
  p = await abrir(ANAR, {datos: enCalma, hash: "#bonos"}); await p.waitForSelector("text=Los bonos empiezan cuando abramos los pagos"); t = await p.innerText("#bonosCuerpo");
  assert(/App gratis\n\s*0 de 3/.test(t) && /Cada 3 más\s+\+ \$40\.000/.test(t) && /App gratis \+ \$115\.000/.test(t) && !/Hoy tienes/.test(t), t); assert(await p.isVisible("#tabbar [data-tab=bonos].on")); await cabe(p); await toma(p, "bonos");
  await p.evaluate(() => { navigator.canShare = () => true; navigator.share = async d => { window.compartido = [d.text, d.files[0].type, d.files[0].size]; }; }); await p.click("#bonoTabla"); await p.waitForFunction(() => window.compartido);
  const env = await p.evaluate(() => window.compartido); assert(env[0].includes("?r=xyz9876") && !/gana|dinero/i.test(env[0]) && env[1] === "image/png" && env[2] > 1e4);
  const miEnlace = async donde => { const u = base + "?r=xyz9876", w = new URL(await p.getAttribute(donde + " .mi-enlace a", "href")); assert.equal(w.host, "wa.me"); assert(w.searchParams.get("text").endsWith(u)); assert.equal(await p.inputValue(donde + " .mi-enlace input"), u);
    await p.evaluate(() => { window.copiado = ""; navigator.clipboard.writeText = async t => { window.copiado = t; }; }); await p.click(donde + " [data-copiar]"); await p.waitForSelector(donde + " >> text=✓ Enlace copiado"); assert.equal(await p.evaluate(() => window.copiado), u); };
  await miEnlace("#bonosCuerpo"); assert.deepEqual(p.errores, []);
  for (const [n, dice] of [[2, /App gratis\n\s*2 de 3[^]*Te falta 1 amigo que pague[^]*Hoy tienes: \$20\.000 menos/], [3, /App gratis \+ \$35\.000 al mes\n\s*3 de 6[^]*Hoy tienes: app gratis\./], [12, /App gratis \+ \$155\.000 al mes\n\s*12 de 15/]]) {
    p.pagan = n; await p.evaluate(() => { location.hash = "#aprender"; }); await p.waitForTimeout(50); await p.evaluate(() => { document.getElementById("bonosCuerpo").innerHTML = ""; location.hash = "#bonos"; }); await p.waitForSelector(".bono-meta"); t = await p.innerText("#bonosCuerpo"); assert(dice.test(t) && !/empiezan cuando/.test(t), t); }
  p.apagado = true; p.mio.codigo = null; await p.evaluate(() => { location.hash = "#aprender"; }); await p.waitForTimeout(50); await p.evaluate(() => { location.hash = "#bonos"; }); await p.waitForSelector("#bonosCuerpo >> text=Está apagado por ahora"); assert.equal(await p.locator("#bonoTabla, .mi-enlace").count(), 0);
  await p.click("#btnPerfil"); await p.click("text=Compartir enlace"); await p.waitForSelector("#perfilCuerpo >> text=Está apagado por ahora"); await p.click("[role=tab][data-hoja=avance]"); p.apagado = false; p.mio.codigo = "xyz9876"; await p.evaluate(() => { location.hash = "#bonos"; }); await p.waitForSelector("#bonosCuerpo .mi-enlace");
  ok("bonos: sin pagos no muestra nada ganado; con pagos calcula la próxima meta");
  await p.click("#btnPerfil"); await p.waitForSelector("text=Próximo rango: 🕯️ Aprendiz"); assert.equal(await p.locator("[data-hoja=muro]").count(), 1); assert.equal(await p.locator("#perfilMuro").count(), 0); await p.click("text=Compartir enlace"); await miEnlace("#perfilCuerpo"); await cabe(p); await toma(p, "perfil-invitar"); await p.click("[role=tab][data-hoja=avance]"); await cabe(p); await toma(p, "perfil");
  await p.evaluate(() => localStorage.setItem("escuela-l3-v1", '{"v":4}')); await p.evaluate(() => localStorage.setItem("guia:ana.r", "{\"visto\":1}")); await p.click(".pf-dos [data-editar]"); await p.setInputFiles("#pfFoto", process.env.CARA || path.join(DOCS, "equipo-512.png")); await p.waitForSelector("#pfVista img");
  await p.fill("#pfFrase", "Llámame 300"); await p.click("#p-perfil [type=submit]"); await p.waitForSelector("text=no puede llevar enlaces"); await p.fill("#pfFrase", "Aprendo <i>con</i> calma"); await p.fill("#pfUsuario", "a b"); await p.click("#p-perfil [type=submit]"); await p.waitForSelector("text=El usuario lleva de 3 a 20"); await p.fill("#pfUsuario", "yumi"); await p.click("#p-perfil [type=submit]"); await p.waitForSelector("text=no está disponible"); await p.fill("#pfUsuario", "Ana.Trader"); await p.check("[name=pfColor][value='2']"); await p.evaluate(() => { document.getElementById("pfError").textContent = ""; }); await cabe(p); await toma(p, "perfil-editar"); await p.click("#p-perfil [type=submit]");
  await p.waitForSelector("text=Aprendo <i>con</i> calma"); await p.waitForSelector("#toast.on >> text=Perfil guardado"); assert(await p.isVisible("#btnPerfil img")); assert.deepEqual(await p.evaluate(() => [Cuenta.yo.usuario, localStorage.getItem("guia:ana.trader"), localStorage.getItem("guia:ana.r")]), ["ana.trader", '{"visto":1}', null]); const gf = p.llamadas.filter(x => x[0] === "guardar_perfil").at(-1)[1]; assert(gf.usuario_nuevo === "ana.trader" && gf.color_nuevo === 2 && gf.foto_nueva.startsWith("data:image/jpeg;base64,") && gf.foto_nueva.length <= 60000); await toma(p, "perfil-con-foto");
  assert(!nombres(p).includes("anotar_aprendido")); await p.evaluate(() => { localStorage.setItem("escuela-l3-v1", '{"v":5}'); document.dispatchEvent(new Event("visibilitychange")); });
  await p.waitForFunction(() => document.querySelectorAll(".pf-lec .ok").length === 3); assert.deepEqual(p.llamadas.find(x => x[0] === "anotar_aprendido")[1], {que: "leccion-3"});
  await p.evaluate(() => { localStorage.setItem("velitas-app-v1", '{"fin":{"l12":1}}'); localStorage.setItem("escuela-l12-v1", '{"v":0}'); document.dispatchEvent(new Event("visibilitychange")); }); await p.waitForFunction(() => document.querySelectorAll(".pf-lec .ok").length === 4); assert.equal(await p.locator("[data-hecha]").count(), 8); assert.deepEqual(p.llamadas.filter(x => x[0] === "anotar_aprendido").at(-1)[1], {que: "leccion-12"}); assert(await p.isVisible("text=4 de 12 hechas")); ok("perfil: foto, frase, rango y lección de Velitas reconocida sola al terminarla");
  await p.click("text=Anotar mi práctica de hoy"); await p.waitForSelector("#prForm"); await toma(p, "practica"); await p.fill("#prMercado", "GBP/USD"); await p.check("[name=prQue][value=espere]"); await p.fill("#prNota", "Noticia en 5 min"); await p.click("#prForm [type=submit]");
  await p.waitForSelector("text=Noticia en 5 min"); assert.deepEqual(p.llamadas.find(x => x[0] === "anotar_practica")[1], {mercado_de: "GBP/USD", resultado_de: "espere", nota_de: "Noticia en 5 min"}); await p.waitForSelector(".cierre canvas[data-pose=saludo]"); assert.match(await p.textContent(".cierre"), /Práctica anotada/); assert.equal(await p.evaluate(() => getComputedStyle(document.querySelector(".cierre")).pointerEvents), "none"); assert.equal(await p.locator(".pr-fila p b").count(), 0); await cabe(p);
  await p.click("[data-borra='2']"); assert(!nombres(p).includes("borrar_practica")); await p.click("[data-borra='2']"); await p.waitForFunction(() => document.querySelectorAll(".pr-fila").length === 2); ok("registro de práctica: anota, no dibuja código ajeno y borra con confirmación");
  await p.evaluate(() => { location.hash = "#perfil/yumi"; }); await p.waitForSelector("text=Un día a la vez"); await cabe(p); assert.equal(await p.locator("[data-admin]").count(), 0); await p.evaluate(() => { location.hash = "#perfil/nadie"; }); await p.waitForSelector("text=Este perfil no existe"); assert.deepEqual(p.errores, []);
  p = await abrir({...ANAR, es_admin: true}, {datos: enCalma, hash: "#perfil/yumi"}); await p.click("text=Nombrar Mentor"); await p.waitForSelector("text=Ya no es Mentor"); await p.click("[data-admin=foto]"); await p.waitForFunction(() => !document.querySelector("[data-admin=foto]")); assert.deepEqual(p.errores, []); ok("perfil de otra persona; solo la administradora modera");

  // 👥 comunidad: base simulada con la misma forma que muro.sql
  const crear = (yoMuro = {}) => {
    const yo = {reglas: false, modera: false, admin: false, nuevas: 1, por_revisar: 0, ...yoMuro}, A = (usuario, o = 1, mas = {}) => ({usuario, rango: RANGOS[o - 1], cara: null, equipo: false, ...mas});
    const P = (id, autor, tipo, texto, mas = {}) => ({id, cuando: new Date(Date.now() - (90 - id) * 9e5).toISOString(), tipo, texto, cuenta: null, resultado: null, mercado: "", foto: null, estado: "visible", motivo: null, fijado: false, mio: autor.usuario === "ana.r", autor, utiles: 2, util: false, respuestas: 0, nuevas: 0, elegida: null, ...mas});
    const R = (id, autor, texto, utiles) => ({id, post: 40, cuando: new Date(Date.now() - (60 - id) * 6e4).toISOString(), texto, estado: "visible", motivo: null, mio: autor.usuario === "ana.r", autor, utiles, util: false});
    const posts = [P(41, A("yumi", 4, {cara: "h1"}), "operacion", "Entré tarde, cuando la vela ya iba muy arriba.\nLa próxima vez espero el cierre. <b>x</b>", {cuenta: "demo", resultado: "perdio", mercado: "EUR/USD", foto: "11111111-1111-1111-1111-111111111111.jpg", utiles: 9}),
      P(40, A("ana.r"), "pregunta", "¿Por qué la señal dice «prepárate» y después se cancela?", {respuestas: 2, nuevas: 1}), P(3900, {usuario: null, app: true, equipo: true}, "comentario", "Después de una mala racha, ¿cuánto te queda?", {cuando: new Date().toISOString(), enlace: "leccion-4"}), P(39, {usuario: null}, "comentario", "Hoy decidí esperar."), ...Array.from({length: 12}, (_, i) => P(38 - i, A("luz.marina", 3), "comentario", "Nota " + (38 - i)))];
    const fijo = P(5, A("jefa", 1, {equipo: true}), "comentario", "Aquí también se publican las pérdidas. De ellas aprendemos todos.", {fijado: true}), lista = [R(7, A("yumi", 4, {cara: "h1"}), "El precio no llegó al punto de entrada, así que no había operación.", 4), R(8, A("luz.marina", 3), "A mí también me confundía.", 1)];
    let cola = [{que: "post", item: P(50, A("trader.pro77"), "comentario", "Yo te manejo la cuenta y la duplicas.", {estado: "revision"}), porque: "reportes", reportes: {dinero: 2}}, {que: "post", item: P(51, A("diana.p"), "operacion", "Mi primera operación.", {estado: "revision", cuenta: "demo", resultado: "gano"}), porque: "primera", reportes: {}}];
    return c => ({muro_yo: () => ({...yo, por_revisar: yo.modera ? cola.length : 0}), muro_visto: () => { yo.nuevas = 0; return null; }, muro_reglas: () => { yo.reglas = true; return null; }, muro_caras: () => ({yumi: "data:image/jpeg;base64," + fs.readFileSync(path.join(DOCS, "equipo-192.png")).toString("base64")}),
      muro: () => { const l = posts.filter(x => c.de ? x.autor.usuario === c.de : c.filtro === "mias" ? x.mio : c.filtro === "todo" || x.tipo === c.filtro).filter(x => !c.antes || x.id < c.antes); return c.antes ? {posts: [P(4, A("luz.marina", 3), "comentario", "La más vieja")], mas: false} : {posts: [...(c.filtro === "todo" && !c.de ? [fijo] : []), ...l], mas: l.length >= 15}; },
      muro_post: () => { const x = [...posts, fijo].find(x => x.id === c.cual); return x ? {...x, lista: x.id === 40 ? lista : []} : null; }, muro_util: () => c.si ? 10 : 9, muro_elegir: () => { const r = lista.find(x => x.id === c.respuesta_de); posts.find(x => x.id === 40).elegida = {id: r.id, texto: r.texto}; return null; },
      muro_responder: () => { if (/300/.test(c.texto_de)) return {error: "con_contacto"}; lista.push(R(9, A("ana.r"), c.texto_de, 0)); return {id: 9, estado: "visible"}; },
      muro_publicar: () => { if (/300/.test(c.texto_de)) return {error: "con_contacto"}; posts.unshift(P(60, A("ana.r"), c.tipo_de, c.texto_de, {cuenta: c.cuenta_de, resultado: c.resultado_de, mercado: c.mercado_de, foto: c.foto_de, estado: "revision", motivo: "primera", utiles: 0})); return {id: 60, estado: "revision", motivo: "primera"}; },
      muro_borrar: () => { posts.splice(posts.findIndex(x => x.id === c.cual_es), 1); return null; }, muro_reportar: () => null, muro_bloquear: () => null, muro_bloqueados: () => ["pepe"], muro_revisar: () => cola, muro_decidir: () => { cola = cola.filter(x => x.item.id !== c.cual_es); return null; }, muro_fijar: () => null, muro_sacar: () => null});
  };
  const entrarMuro = async (yoM, hash, persona = ANAR) => { const p = await abrir(persona, {datos: enCalma, hash: "#aprender"}); p.muro = crear(yoM); await p.waitForFunction(() => Cuenta.yo); await p.reload(); await p.waitForFunction(() => Cuenta.yo); await p.evaluate(h => { localStorage.setItem("guia:ana.r", '{"visto":1}'); location.hash = h; }, hash); return p; };
  const post = k => `[data-tarjeta="post:${k}"]`, ultima = (p, n) => p.llamadas.filter(x => x[0] === n).at(-1)[1], arriba = p => p.evaluate(() => scrollY);
  p = await entrarMuro({}, "#inicio"); await p.waitForFunction(() => document.getElementById("tabMuro").textContent === "1"); await p.click("#tabbar [data-tab=comunidad]"); await p.waitForSelector(post(41)); await p.waitForSelector(post(41) + " .mu-foto img"); await p.waitForSelector(post(41) + " .mu-cara img"); await cabe(p); await p.waitForTimeout(400); await foto(p, "muro");
  assert.equal(await p.locator("#muroPosts .mu-post").first().getAttribute("data-tarjeta"), "post:5"); assert.equal(await p.locator("#muroPosts b >> text=/^x$/").count(), 0); assert(!await p.isVisible("#muroRevisar")); assert(await p.isVisible("text=Exmiembro"));
  assert.equal(await p.getAttribute(post(3900) + " .mu-leccion", "href"), "https://luissavelli-rgb.github.io/velitas/leccion-4.html"); assert(await p.isVisible(post(3900) + " >> text=Ninja Trading Community")); await p.locator(post(3900)).scrollIntoViewIfNeeded(); await p.waitForTimeout(200); await foto(p, "muro-app"); await p.click(post(3900) + " .mu-mas"); assert.equal(await p.locator("dialog [data-o]").count(), 1); await p.keyboard.press("Escape"); await p.evaluate(() => scrollTo(0, 0)); ok("la app publica con su nombre y abre la lección");
  await p.click(post(41) + " .mu-util"); await p.waitForSelector(post(41) + " >> text=Me sirvió · 10"); assert.deepEqual(ultima(p, "muro_util"), {que_es: "post", cual_es: 41, si: true}); assert(await p.isDisabled(post(40) + " .mu-util"));
  await p.click("text=Ver más"); await p.waitForSelector("text=La más vieja"); assert.equal(ultima(p, "muro").antes, 27); await p.locator(post(30) + " [data-ir]").last().scrollIntoViewIfNeeded(); const y = await arriba(p); assert(y > 500); await p.locator(post(30) + " [data-ir]").last().click(); await p.waitForSelector("text=Sin respuestas todavía"); await p.click("#atras"); await p.waitForSelector(post(30)); assert(Math.abs(await arriba(p) - y) < 250, "pierde el lugar"); ok("muro: fijada primero, fotos, Me sirvió, ver más y al volver sigue donde iba");
  await p.evaluate(() => { location.hash = "#comunidad/40"; }); await p.waitForSelector("text=2 respuestas"); await p.click('[data-de="respuesta:7"][data-m=elegir]'); await p.waitForSelector("text=La que más le sirvió"); await foto(p, "muro-pregunta");
  await p.fill("#muroTexto", "Llámame 300"); await p.click("#muroResponder [type=submit]"); await p.waitForSelector("dialog >> text=No prometas ganancias"); await p.waitForTimeout(300); await foto(p, "muro-reglas"); await p.click("dialog [data-cerrar]"); assert(!nombres(p).includes("muro_responder")); await p.click("#muroResponder [type=submit]"); await p.click("text=las acepto"); await p.waitForSelector("text=No se pueden poner teléfonos"); await p.fill("#muroTexto", "Gracias <i>a</i> los dos"); await p.click("#muroResponder [type=submit]"); await p.waitForSelector("text=3 respuestas"); await p.waitForSelector("text=Gracias <i>a</i> los dos"); assert.equal(await p.inputValue("#muroTexto"), ""); await cabe(p); ok("pregunta: elegir respuesta, reglas una vez, sin teléfonos ni código ajeno");
  await p.click("#tabbar [data-tab=comunidad]"); await p.click("[data-filtro=mias]"); await p.waitForFunction(() => document.getElementById("tabMuro").hidden && document.querySelectorAll("#muroPosts .mu-post").length === 1);
  await p.click(".mu-caja"); await p.click(".mu-nueva [type=submit]"); await p.waitForSelector("text=Di si fue en demo o real"); await p.check("[name=cuenta][value=demo]"); await p.check("[name=resultado][value=perdio]"); await p.fill("[name=mercado]", "EUR/USD"); await p.fill(".mu-nueva [name=texto]", "No respeté mi plan."); await p.setInputFiles(".mu-nueva [type=file]", process.env.GRAFICA || path.join(DOCS, "equipo-512.png")); await p.waitForSelector(".mu-tapar canvas");
  const lz = p.locator(".mu-tapar canvas"); await lz.scrollIntoViewIfNeeded(); const r0 = await lz.boundingBox(), px = () => lz.evaluate(c => [...c.getContext("2d").getImageData(c.width / 2, c.height / 2, 1, 1).data].slice(0, 3).join()); const antesPx = await px(); await p.mouse.move(r0.x + r0.width * .3, r0.y + r0.height / 2); await p.mouse.down(); await p.mouse.move(r0.x + r0.width * .7, r0.y + r0.height / 2, {steps: 4}); await p.mouse.up(); assert.equal(await px(), "0,0,0"); await cabe(p); await toma(p, "muro-publicar");
  await p.click("[data-tapa=deshacer]"); assert.equal(await px(), antesPx); await p.evaluate(() => { location.hash = "#comunidad"; }); await p.click(".mu-caja"); assert.equal(await p.inputValue(".mu-nueva [name=texto]"), "No respeté mi plan."); p.fotoMala = true; await p.click(".mu-nueva [type=submit]"); await p.waitForSelector("text=No se pudo subir la foto"); assert(!nombres(p).includes("muro_publicar")); p.fotoMala = false; await p.click(".mu-nueva [type=submit]"); await p.waitForSelector("#toast.on >> text=La primera publicación la revisa el equipo"); await p.waitForSelector(post(60) + " >> text=El equipo la está revisando");
  const pub = ultima(p, "muro_publicar"), sube = p.llamadas.filter(x => x[0] === "sube").at(-1); assert(pub.cuenta_de === "demo" && pub.resultado_de === "perdio" && /^[0-9a-f-]{36}\.jpg$/.test(pub.foto_de) && sube[1].endsWith("/muro/" + pub.foto_de) && sube[2] < 400000, JSON.stringify(pub)); assert(p.url().endsWith("#comunidad")); await p.waitForTimeout(400); await foto(p, "muro-en-revision");
  await p.click(post(60) + " .mu-mas"); await p.click("[data-o=borrar]"); assert(!nombres(p).includes("muro_borrar")); await p.click("[data-o=borrar]"); await p.waitForFunction(() => !document.querySelector('[data-tarjeta="post:60"]')); ok("publicar: demo o real, foto con partes tapadas, borrador que no se pierde y borrar");
  await p.click(post(41) + " .mu-mas"); assert.equal(await p.locator("dialog [data-o]").count(), 2); await p.waitForTimeout(200); await foto(p, "muro-opciones"); await p.click("[data-o=reportar]"); await p.click("text=Enviar reporte"); await p.waitForSelector("text=Elige qué pasa"); await p.check("[name=motivo][value=promete]"); await p.waitForTimeout(300); await foto(p, "muro-reportar"); await p.click("text=Enviar reporte"); await p.waitForFunction(() => !document.querySelector('[data-tarjeta="post:41"]')); assert.deepEqual(ultima(p, "muro_reportar"), {que_es: "post", cual_es: 41, motivo_de: "promete"});
  await p.click(post(5) + " .mu-mas"); assert.equal(await p.locator("dialog [data-o]").count(), 1); await p.keyboard.press("Escape"); await p.click("[data-m=comunidad]"); await p.click("[data-o=bloqueados]"); await p.click("[data-u=pepe]"); await p.waitForFunction(() => !document.querySelector("[data-u=pepe]")); assert.deepEqual(ultima(p, "muro_bloquear"), {de: "pepe", si: false}); await p.click("dialog [data-cerrar]");
  await p.evaluate(() => { location.hash = "#comunidad/999"; }); await p.waitForSelector("text=Esta publicación ya no está"); await p.evaluate(() => { location.hash = "#perfil/yumi"; }); await p.waitForSelector("#perfilMuro " + post(41)); await cabe(p); await p.waitForTimeout(400); await toma(p, "muro-perfil"); await p.click("text=No quiero ver a esta persona"); await p.click("dialog [data-si]"); await p.waitForFunction(() => document.getElementById("toast").textContent.startsWith("Listo")); assert.deepEqual(ultima(p, "muro_bloquear"), {de: "yumi", si: true});
  await p.click("#btnPerfil"); await p.waitForSelector("#perfilMuro " + post(40)); await toma(p, "muro-mi-perfil"); await p.click("#tabbar [data-tab=comunidad]"); await p.waitForSelector(post(5)); await p.click(post(5) + " .mu-quien"); await p.waitForFunction(() => location.hash === "#perfil/jefa"); assert.deepEqual(p.errores, []); ok("reportar, bloquear, y el perfil con sus publicaciones");
  p = await entrarMuro({modera: true, admin: true, reglas: true, nuevas: 0}, "#comunidad", {...ANAR, es_admin: true}); await p.waitForFunction(() => document.getElementById("tabMuro").textContent === "2"); await p.click("#muroRevisar"); await p.waitForSelector("text=Ofrece manejar dinero o vende algo: 2"); await cabe(p); await p.waitForTimeout(400); await foto(p, "muro-revisar");
  await p.click(post(50) + " [data-accion=ocultar]"); await p.waitForFunction(() => document.getElementById("tabMuro").textContent === "1"); assert.deepEqual(ultima(p, "muro_decidir"), {que_es: "post", cual_es: 50, accion: "ocultar"}); await p.click(post(51) + " [data-accion=mostrar]"); await p.waitForSelector("text=No hay nada pendiente"); await p.click("#tabbar [data-tab=comunidad]"); await p.click(post(41) + " .mu-mas"); assert.deepEqual(await p.locator("dialog [data-o]").evaluateAll(l => l.map(b => b.dataset.o)), ["reportar", "bloquear", "fijar", "ocultar", "borrar", "sacar"]); await p.click("[data-o=sacar]"); assert(!nombres(p).includes("muro_sacar")); await p.click("[data-o=sacar]"); await p.waitForFunction(() => !document.querySelector("dialog")); assert.deepEqual(ultima(p, "muro_sacar"), {de: "yumi"}); assert.deepEqual(p.errores, []); ok("el equipo revisa, oculta, publica y saca a alguien");

  p = await abrir({...ANA, acepto: true, usuario: "ana.r"}); await p.waitForFunction(() => Cuenta.yo); await p.evaluate(() => { localStorage.setItem("codigo", "x"); Cuenta.abrir(); });
  await p.click(".borrar"); await p.click(".si"); await p.waitForSelector(".google"); assert(nombres(p).includes("borrar_mi_cuenta"));
  assert.equal(await p.evaluate(() => localStorage.getItem("codigo")), null); ok("borrar la cuenta la cierra y limpia el teléfono");

  p = await abrir({...ANA, acepto: true, usuario: "ana.r"}, {hash: "uso.html"}); await p.waitForURL(base); ok("quien no administra no ve la página de uso");
  p = await abrir({...ANA, acepto: true, usuario: "ana.r", es_admin: true}, {hash: "uso.html"}); await p.waitForSelector(".persona"); await foto(p, "uso");
  await p.click("#solicitudes .si"); const pide = p.locator("#solicitudes"); await p.waitForSelector("text=Dani Gómez ya puede entrar por 7 días"); assert.deepEqual(p.llamadas.filter(x => x[0] === "dar_acceso").at(-1)[1], {correo_de: "dani@x.co", dias: 7}); assert(/Dice que le invitó: Yumi <b>x<\/b>/.test(await pide.innerText())); const lista = await p.innerText("#personas"); assert(/Quiere seguir/.test(lista) && /quedan 3 días/.test(lista) && /Le invitó: ana.r \(miembro\)/.test(lista), lista); assert(/fer/.test(await p.innerText("#referidos"))); assert(/Llegó sin tu enlace/.test(await pide.innerText()));
  assert((await p.getAttribute("#avisoSol a", "href")).startsWith("https://wa.me/573001234567?text=Hola%2C%20Dani")); await foto(p, "uso-aprobada");
  assert.equal(await p.inputValue("#enlaceUrl"), base + "?i=bueno"); await p.click("#cambiar"); await p.waitForFunction(() => document.getElementById("enlaceUrl").value.endsWith("nuevo2"));
  await p.click("#prender"); await p.waitForSelector("text=Está apagado"); assert(!await p.isVisible("#enlaceUrl"));
  assert.equal(await p.locator("blockquote b").count(), 0); await p.fill("[name=correo]", "nueva@x.co"); await p.click("#invitar button");
  await p.waitForSelector("text=nueva@x.co ya puede entrar"); assert(nombres(p).includes("invitar") && !nombres(p).includes("registrar_uso"));
  await p.click("[data-correo='beto@x.co']"); await p.waitForSelector("text=beto@x.co ya no puede entrar"); assert.deepEqual(p.errores, []); ok("la administradora invita y quita");
  await p.click("[data-correo='eva@x.co'][data-accion=sinlimite]"); await p.waitForSelector("text=eva@x.co tiene acceso sin límite"); await p.click("[data-correo='eva@x.co'][data-accion=apagarlo]"); await p.waitForSelector("text=Apagaste el enlace de eva@x.co"); assert.deepEqual(p.llamadas.filter(x => x[0] === "enlace_de").at(-1)[1], {correo_de: "eva@x.co", apagar: true}); assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  // sonidos al navegar: cada botón el suyo, se apagan aparte, y nunca tapan un aviso
  p = await abrir({...ANA, acepto: true, usuario: "ana.r"}); await p.waitForFunction(() => window.Cuenta && Cuenta.yo); await p.evaluate(() => window.Guia && Guia.activa() && document.querySelector("[data-salir]")?.click());
  const suena = async hacer => { await p.evaluate(() => { Toques.ultimo = ""; }); await hacer(); await p.waitForTimeout(150); return p.evaluate(() => Toques.ultimo); };
  assert.equal(await suena(() => p.click("#tabbar [data-tab=aprender]")), "pestana"); assert.equal(await suena(() => p.click("#p-aprender [data-ir=estrategias]")), "toque"); assert.equal(await suena(() => p.click("#atras")), "volver"); assert.equal(await suena(() => p.click("#p-aprender .tit")), "");
  await p.click("#btnAjustes"); const casilla = p.locator("#tiposAvisos label").first();
  assert.equal(await suena(() => casilla.click()), "apaga"); assert.equal(await suena(() => casilla.click()), "", "el aviso de ejemplo suena solo"); await foto(p, "sonidos");
  assert.equal(await suena(() => p.click("#tabbar [data-tab=inicio]")), "", "callado mientras suena un aviso"); await p.waitForTimeout(2600);
  await p.click("#btnAjustes"); await p.click("#btnToques"); assert(/apagado/.test(await p.innerText("#btnToques"))); assert.equal(await suena(() => p.click("#tabbar [data-tab=inicio]")), ""); await p.click("#btnAjustes"); assert(/encendido/.test(await p.innerText("#btnSonido")), "los avisos siguen");
  assert.equal(await suena(() => p.click("#btnToques")), "enciende"); await p.click("#btnSonido"); assert(await p.isDisabled("#btnToques")); assert.equal(await suena(() => p.click("#tabbar [data-tab=inicio]")), "");
  await p.click("#btnAjustes"); await p.click("#btnSonido"); await p.waitForTimeout(2600);
  assert.equal(await suena(() => p.evaluate(() => Cuenta.rpc("anotar_practica", {mercado_de: "Oro", resultado_de: "perdio", nota_de: ""}))), "hecho"); assert.equal(await suena(() => p.evaluate(() => Cuenta.rpc("mis_referidos"))), "");
  assert.deepEqual(p.errores, []); ok("sonidos al navegar: se apagan y no tapan los avisos");
  await nav.close(); srv.close(); console.log("TODO BIEN");
})().catch(e => { console.error(e); process.exit(1); });

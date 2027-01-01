// Vuelve a crear docs/bonos.png, la imagen que los miembros envían. Uso: node cuentas/tabla-bonos/hacer.js. Si cambian los montos, cambiar también BONOS en docs/perfil.js.
const {chromium} = require("playwright"), path = require("path");
(async () => {
  const n = await chromium.launch(), p = await n.newPage({viewport: {width: 1080, height: 1350}});
  await p.goto("file://" + path.join(__dirname, "tabla.html")); await p.screenshot({path: path.join(__dirname, "../../docs/bonos.png"), fullPage: true}); await n.close();
})();

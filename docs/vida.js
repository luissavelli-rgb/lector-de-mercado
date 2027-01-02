// Da vida a Tora y Shizu: respiran, parpadean y hacen el gesto de su pose. No hay videos: se mueve la misma imagen, doblándola un poco.
// Basta con poner <img src="ninja-pose-….webp"> (o ninja-escena.jpg): este archivo la cambia por un lienzo animado del mismo tamaño y la misma clase.
// Si el celular pide menos movimiento, o no puede dibujar así, se queda la imagen quieta. Medidas en píxeles de cada imagen. Ver "Mentores" en cuentas/LEEME.md.
window.Vida = (() => {
const PI = Math.PI, {sin, cos, min, max, hypot} = Math;
const suave = (a, b, x) => { x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const onda = (t, T, d = 0) => sin((t / T + d) * 2 * PI);                       // va y viene, de -1 a 1
const gesto = (t, cada, a, b, c, d) => { const x = t % cada; return suave(a, b, x) * (1 - suave(c, d, x)); };   // sube de a a b, se queda, y baja de c a d

// ---------- poses ----------
// ojos: [x, y, ancho, alto, giro]. cuerpo: [centro x, hombros y, cintura y, cuánto respira, segundos por respiración]
// partes: [desde x, y, hasta x, y, radio, t => [giro en grados, mover x, mover y]]: se mueve lo que esté a menos del radio de esa línea, girando alrededor de "desde".
// Al final puede ir qué parte del radio se mueve entera (.55): más alto, borde más corto, para no arrastrar el tigre del pecho
const cabeza = (x, y, r, f) => [x, y + 62, x, y - 20, r, f], cara = (x, y, r, f) => [x, y, x, y, r, f];
const POSES = {
  "el-vigila": {ojos: [[128.5, 59, 8, 4, 8], [155, 56, 8.5, 4.5, -8]], cuerpo: [160, 130, 290, 5, 4.6], partes: [
    cabeza(155, 62, 78, t => [-1 + 4.5 * mira(t), 0, 0]), cara(145, 60, 46, t => [0, 6 * mira(t), 0]), [60, 150, 80, 45, 46, t => [4 * mira(t) - 1, 0, 0]]]},
  "el-guardia": {ojos: [[104.5, 70.5, 8, 4, 10], [133, 68, 8.5, 4, -10]], cuerpo: [150, 140, 290, 6, 3.6], partes: [
    cabeza(120, 75, 76, t => [1.4 * onda(t, 7.2), 0, 1]), [40, 215, 62, 130, 50, t => [4 + 6 * onda(t, 3.6, .1) + 14 * baja(t), 2, 3 * onda(t, 3.6, .3) + 16 * baja(t)]], [255, 250, 142, 236, 31, t => [5 * onda(t, 3.6, .45) - 6 * baja(t), 0, 2 + 2 * onda(t, 3.6, .2) + 9 * baja(t)], .82]]},
  "el-paciente": {ojos: [[89.5, 60.5, 8, 4, 4], [118, 60.5, 8, 4, -4]], cuerpo: [104, 130, 285, 6, 5.2], partes: [
    cabeza(104, 62, 76, t => [1.2 * onda(t, 10.4), 0, 0]), cara(104, 62, 48, t => [0, 1.5 * onda(t, 10.4), 5 * (gesto(t, 9, 2, 2.5, 2.6, 3.2) + .7 * gesto(t, 9, 3.1, 3.5, 3.6, 4.2))])]},
  "el-senala": {ojos: [[106.5, 57, 8, 4, 8], [133, 60.5, 8, 4, 2]], cuerpo: [105, 130, 290, 5, 4.6], partes: [
    cabeza(112, 62, 76, t => [1.4 * onda(t, 9.2), 0, 0]), [95, 200, 222, 122, 50, t => { const g = gesto(t, 5, 1, 1.4, 1.5, 2) + gesto(t, 5, 2, 2.4, 2.5, 3.1); return [1.2 * onda(t, 4.6) + 3.5 * g, -3 + 2 * g, 0]; }]]},
  "ella-calma": {ojos: [], cuerpo: [110, 160, 310, 9, 6.5], partes: [cabeza(125, 75, 88, t => [1.6 * onda(t, 13), 0, 1.5 + 1.5 * onda(t, 6.5, -.3)])]},
  "ella-alto": {ojos: [[123, 65.5, 9, 4.8, 6], [157, 67, 9, 4.5, -6]], cuerpo: [135, 140, 260, 5, 4.8], partes: [
    cabeza(138, 68, 80, t => [1.2 * onda(t, 9.6) - 1.8 * alto(t), 0, 0]), [50, 215, 30, 100, 52, t => [-1 + 1.5 * onda(t, 4.8) + 7 * alto(t), 3, 14 - 16 * alto(t)]]]},
  "ella-ensena": {ojos: [[160, 65.5, 9, 4.6, 4], [192, 61, 9, 4.6, -8]], cuerpo: [180, 140, 262, 5, 4.8], partes: [
    cabeza(178, 66, 80, t => [1.8 * onda(t, 9.6), 0, 0]), [272, 245, 312, 108, 44, t => { const g = gesto(t, 6, 1, 1.4, 1.5, 1.9) + gesto(t, 6, 1.9, 2.3, 2.4, 3); return [-5 + 1.5 * onda(t, 4.8) + 9 * g, -3, 4 * (1 - g)]; }],
    [75, 225, 75, 225, 120, t => [0, 0, 2.5 * onda(t, 4.8, .2)]]]},
  "ella-guardia": {ojos: [[112.5, 77, 9, 4.6, 12], [146.5, 73, 9, 4.6, -12]], cuerpo: [150, 155, 310, 6, 3.6], partes: [
    cabeza(135, 80, 80, t => [1.4 * onda(t, 7.2), 0, 1]), [50, 240, 100, 180, 46, t => [6 * onda(t, 3.6, .1) + 12 * baja(t), 0, 3 * onda(t, 3.6, .3) + 14 * baja(t)]], [245, 285, 138, 266, 38, t => [5 * onda(t, 3.6, .45) - 6 * baja(t), 0, 2 + 2 * onda(t, 3.6, .2) + 9 * baja(t)], .7]]},
  "juntos": {ojos: [[85, 107, 8.5, 4.4, 10], [116, 103.5, 9, 4.4, -10], [268, 63, 8, 4, 8], [298, 65.5, 8, 4, 0]], cuerpo: [200, 175, 320, 5, 4.8], partes: [
    cabeza(102, 105, 74, t => [1.3 * onda(t, 9.6), 0, 0]), cabeza(278, 65, 74, t => [1.3 * onda(t, 9.6, .4), 0, 0])]},
  // saludo de artes marciales: los dos inclinan la cabeza y el pecho a la vez, y vuelven
  "saludo": {ojos: [[105, 102, 8.5, 4.4, 8], [136, 106.5, 8.5, 4.4, -4], [333.5, 68, 8, 4, 4], [365.5, 64, 8, 4, -6]], cierra: t => venia(t), cuerpo: [245, 185, 325, 4, 4.8], partes: [
    [110, 330, 112, 150, 130, t => [0, 0, 9 * venia(t)]], [365, 320, 365, 130, 135, t => [0, 0, 9 * venia(t)]],
    cabeza(118, 105, 78, t => [onda(t, 9.6), 0, 10 * venia(t)]), cabeza(352, 68, 78, t => [onda(t, 9.6, .4), 0, 10 * venia(t)]), cara(120, 112, 46, t => [0, 0, 6 * venia(t)]), cara(350, 75, 46, t => [0, 0, 6 * venia(t)])]},
  "escena": {ojos: [[271.5, 249.5, 15, 8, 12], [328, 244, 17, 8.5, -12], [638.6, 185, 15, 7.5, 6], [697, 190, 14.5, 7.5, 4]], cuerpo: [480, 400, 700, 8, 5], partes: [
    [310, 380, 310, 180, 175, t => [1.1 * onda(t, 10), 0, 0]], [660, 330, 660, 130, 185, t => [1.1 * onda(t, 10, .4), 0, 0]]]}
};
function mira(t) { return gesto(t, 9, .6, 1.3, 3, 3.9) - gesto(t, 9, 4.6, 5.5, 7.4, 8.4); }      // Tora: mira a un lado, vuelve, mira al otro
function alto(t) { return gesto(t, 6, .5, .85, 1.9, 2.8); }                                       // Shizu: adelanta la mano, "todavía no"
function baja(t) { return 1 - suave(.15, .95, t); }                                                // al aparecer, sube las manos y queda en guardia
function venia(t) { return gesto(t, 8, .5, 1.3, 1.9, 2.9); }

// ---------- dibujo: un solo lienzo oculto con WebGL, que se copia a cada sitio ----------
const COLS = 22, FILAS = 32, reducido = matchMedia("(prefers-reduced-motion: reduce)");
let gl, tela, prog, U, pa, ua, bufP, malo = false;
const PINTA = `precision highp float;varying vec2 v;uniform sampler2D f;uniform vec2 tam;uniform vec4 ojo[4];uniform vec4 piel[4];uniform float cierre;
void main(){vec4 c=texture2D(f,v);vec2 p=v*tam;
 for(int i=0;i<4;i++){vec4 o=ojo[i];if(o.z<1.||cierre<.02)continue;
  float a=piel[i].a,co=cos(a),si=sin(a);vec2 d=p-o.xy;d=vec2(d.x*co+d.y*si,d.y*co-d.x*si)/o.zw;
  float m=1.-d.x*d.x;if(m<=0.)continue;float s=sqrt(m),borde=mix(-1.,.85,cierre)*s;
  float dentro=smoothstep(-1.25*s,-.95*s,d.y)*(1.-smoothstep(borde-.12,borde+.12,d.y))*smoothstep(0.,.18,m);
  c.rgb=mix(c.rgb,piel[i].rgb*(.84+.1*d.y),dentro*c.a);
  float raya=(1.-smoothstep(.16,.42,abs(d.y-borde)))*smoothstep(0.,.1,m)*smoothstep(.1,.4,cierre);
  c.rgb=mix(c.rgb,vec3(.11,.07,.06),raya*.9*c.a);}
 gl_FragColor=c;}`;
function preparar() {
  if (gl || malo) return !malo;
  try {
    tela = document.createElement("canvas"); gl = tela.getContext("webgl", {alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: "low-power"});
    if (!gl) throw 0;
    const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(x); return x; };
    prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, "attribute vec2 p,u;uniform vec2 tam;varying vec2 v;void main(){v=u/tam;gl_Position=vec4(p.x/tam.x*2.-1.,1.-p.y/tam.y*2.,0.,1.);}"));
    gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, PINTA)); gl.linkProgram(prog); if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw 0; gl.useProgram(prog);
    U = Object.fromEntries(["tam", "ojo", "piel", "cierre"].map(n => [n, gl.getUniformLocation(prog, n)]));
    pa = gl.getAttribLocation(prog, "p"); ua = gl.getAttribLocation(prog, "u");
    const idx = []; for (let j = 0; j < FILAS; j++) for (let i = 0; i < COLS; i++) { const a = j * (COLS + 1) + i, b = a + COLS + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(idx), gl.STATIC_DRAW);
    bufP = gl.createBuffer(); gl.enableVertexAttribArray(pa); gl.enableVertexAttribArray(ua);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.clearColor(0, 0, 0, 0);
    tela.addEventListener("webglcontextlost", () => { malo = true; for (const c of [...vivos]) quieta(c); });      // el celular recuperó la memoria: vuelven las imágenes
  } catch (x) { malo = true; }
  return !malo;
}
const listas = {};         // pose -> malla, textura y colores, se preparan una vez
function alistar(k, img) {
  if (listas[k]) return listas[k];
  const P = POSES[k], W = img.naturalWidth, H = img.naturalHeight, n = (COLS + 1) * (FILAS + 1), base = new Float32Array(n * 2), pesos = P.partes.map(() => new Float32Array(n)), resp = new Float32Array(n * 2);
  const [cx, hom, cin, cuanto] = P.cuerpo;
  for (let j = 0, q = 0; j <= FILAS; j++) for (let i = 0; i <= COLS; i++, q++) {
    const x = W * i / COLS, y = H * j / FILAS; base[q * 2] = x; base[q * 2 + 1] = y;
    const borde = k === "escena" ? suave(0, 120, x) * suave(0, 120, W - x) * suave(0, 90, y) : 1;       // el marco de la foto no se mueve
    P.partes.forEach(([ax, ay, bx, by, r, , firme = .55], m) => {
      const L = (bx - ax) ** 2 + (by - ay) ** 2, t = L ? min(1, max(0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L)) : 1;
      pesos[m][q] = borde * (1 - suave(r * firme, r, hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))) * (L ? suave(0, .45, t) : 1);
    });
    resp[q * 2] = borde * cuanto * .45 * max(-1, min(1, (x - cx) / (W * .3))) * suave(hom - 40, hom + 30, y) * (1 - suave(cin - 50, cin, y)) * suave(0, W * .06, min(x, W - x));
    resp[q * 2 + 1] = borde * cuanto * (1 - suave(hom, cin, y));
  }
  const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
  for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
  const bufU = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, bufU); gl.bufferData(gl.ARRAY_BUFFER, base, gl.STATIC_DRAW);
  // color del párpado: el de la piel que rodea cada ojo
  const c = document.createElement("canvas"); c.width = W; c.height = H; const g = c.getContext("2d", {willReadFrequently: true}); g.drawImage(img, 0, 0);
  const ojos = new Float32Array(16), piel = new Float32Array(16);
  P.ojos.forEach(([x, y, w, h, giro], m) => {
    const d = g.getImageData(x - w * 1.3, y - h * 2, w * 2.6, h * 4.4).data, s = [];
    for (let z = 0; z < d.length; z += 4) if (d[z] > 130 && d[z] - d[z + 2] > 35) s.push([d[z], d[z + 1], d[z + 2]]);
    s.sort((a, b) => a[0] - b[0]); const z = s[Math.floor(s.length * .55)] || [205, 150, 115];
    ojos.set([x, y, w, h], m * 4); piel.set([z[0] / 255, z[1] / 255, z[2] / 255, giro * PI / 180], m * 4);
  });
  return listas[k] = {P, W, H, n, base, pesos, resp, tex, bufU, ojos, piel, pos: new Float32Array(n * 2)};
}
function parpadeo(t) {       // cada 3 a 6 segundos, a veces doble
  let c = 0; for (const a of [1.9, 6.1, 6.45, 10.2, 13.7]) { const x = (t % 16.3) - a; if (x > 0 && x < .26) c = max(c, x < .09 ? x / .09 : x < .14 ? 1 : 1 - (x - .14) / .12); }
  return c;
}
function dibujar(c, t) {
  const o = c._vida, {P, W, H, n, base, pesos, resp, pos} = o.L, aire = (1 - cos(t / P.cuerpo[4] * 2 * PI)) / 2;
  for (let q = 0; q < n * 2; q += 2) { pos[q] = base[q] + resp[q] * aire; pos[q + 1] = base[q + 1] + resp[q + 1] * (1 - aire); }
  P.partes.forEach(([ax, ay, , , , f], m) => {
    const [g, dx, dy] = f(t), co = cos(g * PI / 180) - 1, si = sin(g * PI / 180), w = pesos[m];
    for (let q = 0; q < n; q++) { const k = w[q]; if (!k) continue; const x = base[q * 2] - ax, y = base[q * 2 + 1] - ay; pos[q * 2] += k * (x * co - y * si + dx); pos[q * 2 + 1] += k * (x * si + y * co + dy); }
  });
  const ancho = c.width, alto = c.height;
  if (tela.width !== ancho || tela.height !== alto) { tela.width = ancho; tela.height = alto; }
  gl.viewport(0, 0, ancho, alto); gl.clear(gl.COLOR_BUFFER_BIT); gl.bindTexture(gl.TEXTURE_2D, o.L.tex);
  gl.bindBuffer(gl.ARRAY_BUFFER, bufP); gl.bufferData(gl.ARRAY_BUFFER, pos, gl.DYNAMIC_DRAW); gl.vertexAttribPointer(pa, 2, gl.FLOAT, false, 0, 0);
  gl.bindBuffer(gl.ARRAY_BUFFER, o.L.bufU); gl.vertexAttribPointer(ua, 2, gl.FLOAT, false, 0, 0);
  gl.uniform2f(U.tam, W, H); gl.uniform4fv(U.ojo, o.L.ojos); gl.uniform4fv(U.piel, o.L.piel); gl.uniform1f(U.cierre, max(parpadeo(t), P.cierra ? P.cierra(t) : 0));
  gl.drawElements(gl.TRIANGLES, COLS * FILAS * 6, gl.UNSIGNED_SHORT, 0);
  o.g.clearRect(0, 0, ancho, alto); o.g.drawImage(tela, 0, 0);
}

// ---------- quién se mueve: solo lo que está a la vista, a 24 cuadros por segundo ----------
const vivos = new Set(), imagenes = {}, empezo = {};
let bucle = 0, ultimo = 0;
const mirador = new IntersectionObserver(l => { for (const e of l) if (e.target._vida) e.target._vida.ve = e.isIntersecting; seguir(); });
function seguir() { if (!bucle && !document.hidden && [...vivos].some(c => c._vida.ve)) bucle = requestAnimationFrame(paso); }
function paso(ahora) {
  bucle = 0;
  if (ahora - ultimo >= 38) {
    ultimo = ahora;
    for (const c of vivos) {
      if (!c.isConnected) { vivos.delete(c); mirador.unobserve(c); continue; }
      if (c._vida.ve && !malo) dibujar(c, reloj(c._vida.k));
    }
  }
  seguir();
}
const reloj = k => (performance.now() - empezo[k]) / 1000;
function quieta(c) { vivos.delete(c); mirador.unobserve(c); const i = c._vida.img; if (c.isConnected) { i.dataset.quieta = 1; c.replaceWith(i); } }
function poner(img) {
  const k = (/ninja-(?:pose-)?([a-z-]+)\.(?:webp|jpg)/.exec(img.getAttribute("src")) || [])[1];
  if (!POSES[k] || img.dataset.quieta || reducido.matches || !preparar()) return;
  const lista = imagenes[k];
  if (!lista) { img.addEventListener("load", () => { imagenes[k] = img; if (img.isConnected) poner(img); }, {once: true}); if (img.complete && img.naturalWidth) imagenes[k] = img; else return; }
  try {
    const L = alistar(k, imagenes[k]), c = document.createElement("canvas"), esc = min(1, 1.25 * (window.devicePixelRatio || 1) * (k === "escena" ? 430 / L.W : 170 / L.H));
    c.width = Math.round(L.W * esc); c.height = Math.round(L.H * esc); c.className = img.className; c.setAttribute("aria-hidden", "true"); c.dataset.pose = k;
    c._vida = {k, L, img, g: c.getContext("2d"), ve: true};
    // el gesto empieza desde el principio cuando la pose aparece; si la pantalla solo se volvió a pintar, sigue donde iba
    if (![...vivos].some(v => v._vida.k === k && (v.isConnected || performance.now() - v._vida.visto < 400))) { empezo[k] = performance.now(); c.classList.add("llega"); }
    dibujar(c, reloj(k)); img.replaceWith(c); vivos.add(c); mirador.observe(c); seguir();
  } catch (x) { img.dataset.quieta = 1; }
}
const buscar = n => { if (n.nodeType !== 1) return; if (n.matches("img[src^='ninja-']")) poner(n); else n.querySelectorAll("img[src^='ninja-']").forEach(poner); };
new MutationObserver(l => {
  for (const m of l) for (const n of m.removedNodes) if (n.nodeType === 1) for (const c of n.matches("canvas[data-pose]") ? [n] : n.querySelectorAll("canvas[data-pose]")) if (c._vida) c._vida.visto = performance.now();
  for (const m of l) m.addedNodes.forEach(buscar);
}).observe(document.body, {childList: true, subtree: true});
document.addEventListener("visibilitychange", seguir);
buscar(document.body);
return {POSES, vivos};
})();

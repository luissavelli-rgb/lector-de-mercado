// Los dos ninjas que acompañan en la app. Tora vigila y entra en guardia con las señales de forex y oro; Shizu calma, enseña y cuida las de cripto.
// Los nombres y las frases se cambian aquí. Las poses son docs/ninja-pose-*.webp (ver "Marca" en cuentas/LEEME.md).
window.Mentor = (() => {
  const QUIEN = {el: {nombre: "Tora", papel: "el que vigila"}, ella: {nombre: "Shizu", papel: "la que calma"}};
  const SOLO = "Solo una entrada, con tu monto pequeño de siempre. Si dudas, déjala pasar.";
  const FRASE = {
    descanso: ["ella-calma", "Ahora no hay nada que hacer. Respira: esperar también es operar."],
    cerrado: ["ella-calma", "El mercado está cerrado. Descansa y repasa una lección."],
    pausa: ["ella-calma", "Hoy paramos aquí. Cuidar tu dinero también es ganar."],
    vigila: ["el-vigila", "Yo vigilo el mercado. Tú espera con calma."],
    alto: ["ella-alto", "Todavía no. Espera a que se confirme y no te adelantes."],
    casi: ["ella-alto", "Falta poco. No te adelantes: espera la hora exacta."],
    ahora: ["el-guardia", SOLO],
    ahoraCripto: ["ella-guardia", SOLO],
    tarde: ["el-paciente", "Esta ya pasó. No la persigas: vendrán otras."],
    foto: ["ella-ensena", "Antes de entrar, para y mira. Muéstrame tu gráfico y lo revisamos."],
    fotoNo: ["ella-alto", "Aquí no. Dejar pasar una mala entrada también es acertar."],
    fotoEspera: ["el-vigila", "Puede venir algo. Espera la condición; si no se cumple, no entres."],
    fotoSi: ["el-guardia", SOLO],
    aprende: ["ella-ensena", "Primero aprende, después practica en demo. Sin afán."],
    gano: ["el-paciente", "Salió bien. No subas el monto: la próxima puede perder."],
    perdio: ["ella-calma", "Perder también es parte. No la persigas ni dobles el monto."],
    enCurso: ["el-paciente", "Ya está corriendo. Ahora solo queda esperar."]
  };
  const img = (pose, clase = "") => `<img class="ninja ${clase}" src="ninja-pose-${pose}.webp" alt="" loading="lazy" decoding="async">`;
  const de = pose => QUIEN[pose.split("-")[0]];
  // al terminar una práctica o una lección los dos saludan, igual si la operación ganó o perdió: se agradece el trabajo, no la ganancia
  function cierre(titulo, texto) {
    document.querySelectorAll(".cierre").forEach(x => x.remove());
    const c = document.createElement("div"); c.className = "cierre"; c.setAttribute("role", "status");
    c.innerHTML = `<div>${img("saludo").replace(' loading="lazy"', "")}<b>${titulo}</b><p>${texto}</p></div>`;
    document.body.appendChild(c); setTimeout(() => c.remove(), 4600);
  }
  return {cierre, QUIEN, FRASE, img, pose: k => FRASE[k][0], nombre: k => de(FRASE[k][0]).nombre, frase: k => FRASE[k][1],
    tarjeta: k => `<div class="mentor">${img(FRASE[k][0])}<p><b>${de(FRASE[k][0]).nombre}</b>${FRASE[k][1]}</p></div>`};
})();
document.getElementById("aprMentor").innerHTML = Mentor.tarjeta("aprende");

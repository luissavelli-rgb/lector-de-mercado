// El nombre de la app está aquí y en manifest.webmanifest (el que sale debajo del ícono). Para cambiarlo, edita solo esos dos.
window.MARCA = {nombre: "Ninja Trading Community", corto: "Ninja TC"};
document.title = (document.title.includes("·") ? document.title.split("·")[0] + "· " : "") + MARCA.nombre;
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-marca]").forEach(e => { e.textContent = MARCA.nombre; });
  document.querySelectorAll("[data-marca-corta]").forEach(e => { e.textContent = MARCA.corto; });
});

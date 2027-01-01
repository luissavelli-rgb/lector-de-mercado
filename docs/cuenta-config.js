// Datos de las cuentas personales. Si falta alguno, las cuentas se apagan. Con todos, se encienden en cada página que cargue cuenta.js.
// La dirección y la llave "publishable" de Supabase son públicas por diseño; la llave secreta NUNCA va aquí.
window.CUENTA_CONFIG = {
  url: "https://ifmxoqcwektyyeimixgu.supabase.co",
  llave: "sb_publishable_m1F1d_YWulkmc9ty6wN8qA_AWJXvHR4",
  // Lo que dice la primera pantalla antes de entrar. Quién entra de verdad lo decide la base: ajustes.prueba_entrada y ajustes.prueba_dias.
  prueba: {entrada: "enlaces", dias: 7, precio: "$30.000"},
  responsable: {      // la ley colombiana pide estos datos en la política de privacidad
    nombre: "Luis Alejandro Savelli Rojas",
    direccion: "Finca El Amanecer, San Pedro de los Milagros, Antioquia, Colombia",
    correo: "luissavelli@gmail.com",
    telefono: "+57 311 491 5759",
  },
};

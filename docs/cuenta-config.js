// Datos de las cuentas personales. Mientras falte alguno, las cuentas están apagadas y la app funciona como siempre.
// La dirección y la llave "publishable" de Supabase son públicas por diseño; la llave secreta NUNCA va aquí.
window.CUENTA_CONFIG = {
  url: "",            // https://xxxx.supabase.co
  llave: "",          // sb_publishable_...
  responsable: {      // la ley colombiana pide estos datos en la política de privacidad
    nombre: "", direccion: "", correo: "", telefono: "",
  },
};

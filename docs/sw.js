// Notificaciones push (OneSignal). Si no carga, la app sigue funcionando igual.
try { importScripts("https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.sw.js"); } catch (e) {}
// Guarda la página para abrirla rápido; los datos del registro siempre se piden frescos.
const CACHE = "lector-v49";
const ARCHIVOS = ["./", "index.html", "app.css?v=49", "app.js?v=49", "toques.js?v=49", "cuenta.css?v=49", "guia.css?v=49", "guia.js?v=49", "muro.css?v=49", "muro.js?v=49", "perfil.css?v=49", "perfil.js?v=49", "marca.js?v=49", "mentores.js?v=49", "vida.js?v=49", "cuenta-config.js?v=49", "cuenta.js?v=49", "supabase-2.121.0.js", "manifest.webmanifest", "equipo-192.png", "ninja-insignia-96.png", "ninja-escena.jpg", "ninja-pose-el-guardia.webp", "ninja-pose-el-paciente.webp", "ninja-pose-el-senala.webp", "ninja-pose-el-vigila.webp", "ninja-pose-ella-alto.webp", "ninja-pose-ella-calma.webp", "ninja-pose-ella-ensena.webp", "ninja-pose-ella-guardia.webp", "ninja-pose-juntos.webp", "ninja-pose-saludo.webp"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(ARCHIVOS))); self.skipWaiting(); });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))));
  self.clients.claim();
});
// la página pregunta qué versión trae este service worker: solo se recarga si de verdad hay una versión nueva
self.addEventListener("message", e => { if (e.data === "version" && e.ports && e.ports[0]) e.ports[0].postMessage(CACHE); });
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (u.origin !== location.origin) return;            // el registro (GitHub) va directo a la red
  e.respondWith(fetch(e.request, {cache: "no-cache"}).then(r => {             // red primero, copia guardada si no hay señal
    const copia = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copia)); return r;
  }).catch(() => caches.match(e.request)));
});

// cada aviso que llega pone el número de avisos en el ícono de la app (Android/Chrome e iPhone con la app instalada)
self.addEventListener("push", e => {
  if (!self.navigator.setAppBadge) return;
  e.waitUntil(new Promise(r => setTimeout(r, 800)).then(() => self.registration.getNotifications())
    .then(ns => self.navigator.setAppBadge(Math.max(1, ns.length))).catch(() => {}));
});
self.addEventListener("notificationclose", () => {
  if (self.navigator.setAppBadge) self.registration.getNotifications().then(ns => ns.length ? self.navigator.setAppBadge(ns.length) : self.navigator.clearAppBadge()).catch(() => {});
});

// tocar una notificación abre (o enfoca) la app en esa pantalla
self.addEventListener("notificationclick", e => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || "./";
  e.waitUntil(self.clients.matchAll({type: "window", includeUncontrolled: true}).then(ws => {
    for (const w of ws) { if ("focus" in w) { w.navigate(url).catch(() => {}); return w.focus(); } }
    return self.clients.openWindow(url);
  }));
});

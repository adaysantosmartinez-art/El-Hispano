/* EL HISPANO - service worker.
   Estrategia: primero la red (para ver siempre las noticias más recientes) y,
   si no hay conexión o tarda demasiado, la última copia guardada. */
const CACHE = "hispano-202612131056";
const BASICOS = [
  "./",
  "estilo.css",
  "hispano.js",
  "manifest.webmanifest",
  "icons/icon-192.png",
  "icons/icon-512.png",
  "icons/apple-touch-icon.png",
  "icons/favicon-32.png",
  "img/logo-el-hispano-420.png",
  "img/logo-el-hispano-840.png"
];
const ESPERA_RED_MS = 8000;

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE)
      .then((cache) => Promise.all(BASICOS.map((url) => cache.add(url).catch(() => null))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((claves) => Promise.all(claves.filter((c) => c.startsWith("hispano-") && c !== CACHE).map((c) => caches.delete(c))))
      .then(() => self.clients.claim())
  );
});

function conTiempo(request) {
  const control = new AbortController();
  const reloj = setTimeout(() => control.abort(), ESPERA_RED_MS);
  return fetch(request, { signal: control.signal }).finally(() => clearTimeout(reloj));
}

self.addEventListener("fetch", (event) => {
  const request = event.request;
  const url = new URL(request.url);
  // Solo recursos propios; las fotos de los medios se piden directamente a su servidor.
  if (request.method !== "GET" || url.origin !== self.location.origin) return;

  event.respondWith(
    conTiempo(request)
      .then((respuesta) => {
        if (respuesta && respuesta.ok) {
          const copia = respuesta.clone();
          const clave = request.mode === "navigate" ? "./" : request;
          caches.open(CACHE).then((c) => c.put(clave, copia));
        }
        return respuesta;
      })
      .catch(() =>
        caches.match(request, { ignoreSearch: true })
          .then((r) => r || (request.mode === "navigate" ? caches.match("./") : undefined))
          .then((r) => r || new Response("Sin conexión", { status: 503, statusText: "Sin conexión" }))
      )
  );
});

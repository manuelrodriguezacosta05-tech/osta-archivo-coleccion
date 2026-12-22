// Con conexión manda siempre la red, así que nunca se ve una versión vieja; sin ella, lo último que se cargó.
const CAJA = 'osta-2', BASE = ['./', 'app.js', 'style.css', 'manifest.webmanifest', 'data.json', 'media/icono-192.png'];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(CAJA).then(c => c.addAll(BASE))); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CAJA).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url), own = u.origin === location.origin;
  if (e.request.method !== 'GET' || !own && !/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)) return;
  const key = own ? u.origin + u.pathname : e.request.url; // sin ?t= ni ?v=: una sola copia de cada archivo
  e.respondWith((async () => {
    const caja = await caches.open(CAJA);
    try {
      const r = await fetch(e.request);
      if (r.ok || r.type === 'opaque') e.waitUntil(caja.put(key, r.clone()));
      return r;
    } catch (err) {
      const old = await caja.match(key) || e.request.mode === 'navigate' && await caja.match(new URL('./', location).href);
      if (!old) throw err;
      if (!old.status) return old; // las letras de Google no dejan leer su respuesta
      const h = new Headers(old.headers); h.set('x-sin-conexion', '1');
      return new Response(old.body, {status: old.status, headers: h});
    }
  })());
});

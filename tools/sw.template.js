// Service Worker: speichert die App auf dem Gerät, damit sie auch ohne Internet startet.
// Er lädt nur die App-Dateien dieser Seite herunter und sendet nichts.
// Eine neue Version wird im Hintergrund geladen und wartet, bis die App sie mit „Aktualisieren“ aktiviert.
const VERSION = '__VERSION__';
const FILES = __FILES__;
self.addEventListener('install', e => {
  // cache: 'reload' umgeht den Browser-Zwischenspeicher, damit wirklich die neuen Dateien geladen werden
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, {cache: 'reload'})))));
});
self.addEventListener('message', e => { if (e.data === 'SKIP_WAITING') self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return; // fremde Seiten (z. B. Formular-Links) nicht anfassen
  if (u.pathname.endsWith('/sw.js')) return;
  if (r.mode === 'navigate') { // App-Seite immer in der Fassung dieser Version (offline-fähig)
    e.respondWith(caches.open(VERSION).then(async c => (await c.match('index.html')) || fetch(r).catch(() => new Response('Offline', {status: 503}))));
    return;
  }
  e.respondWith(caches.match(r, {ignoreSearch: true}).then(hit => hit || fetch(r)));
});

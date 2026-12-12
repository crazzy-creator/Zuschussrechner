// Service Worker: speichert die App auf dem Gerät, damit sie auch ohne Internet startet.
// Er lädt nur die App-Dateien dieser Seite herunter und sendet nichts.
const VERSION = '__VERSION__';
const FILES = __FILES__;
self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return; // fremde Seiten (z. B. Formular-Links) nicht anfassen
  if (r.mode === 'navigate') { // App-Seite: zuerst aus dem Speicher, im Hintergrund aktualisieren
    e.respondWith(caches.open(VERSION).then(async c => {
      const hit = await c.match('index.html');
      const net = fetch(r).then(res => { if (res.ok) c.put('index.html', res.clone()); return res; }).catch(() => null);
      return hit || (await net) || new Response('Offline', {status: 503});
    }));
    return;
  }
  e.respondWith(caches.match(r, {ignoreSearch: true}).then(hit => hit || fetch(r)));
});

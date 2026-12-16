// Service Worker: speichert die App auf dem Gerät, damit sie auch ohne Internet startet.
// Er lädt nur die App-Dateien dieser Seite herunter und sendet nichts.
// Eine neue Version wird im Hintergrund geladen und wartet, bis die App sie mit „Aktualisieren“ aktiviert.
const VERSION = 'zr-5f59b1b424';
const FILES = [
 "./",
 "index.html",
 "manifest.webmanifest",
 "lib/jspdf.umd.min.js",
 "lib/pdf-lib.min.js",
 "lib/pdf.min.js",
 "lib/pdf.worker.min.js",
 "fonts/inter-latin-400-normal.woff2",
 "fonts/inter-latin-500-normal.woff2",
 "fonts/inter-latin-600-normal.woff2",
 "fonts/source-serif-4-latin-600-normal.woff2",
 "icons/icon-180.png",
 "icons/icon-192.png",
 "icons/icon-512.png",
 "ocr/deu.js",
 "ocr/tesseract-core-lstm.wasm.js",
 "ocr/tesseract-core-simd-lstm.wasm.js",
 "ocr/tesseract.min.js",
 "ocr/worker.min.js"
];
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

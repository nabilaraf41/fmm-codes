// Always the newest page when online; the last saved copy when offline.
self.addEventListener('install', e => e.waitUntil(caches.open('fmm').then(c => c.addAll(['./', 'cards.html', 'cards.json', 'play.html', 'play.js', 'guide.html', 'style.css', 'site.js', 'logo.jpg', ...['draft','rankup','gems','tokens','pack','coins','player'].map(i => 'icons/' + i + '.webp')])).then(() => skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || !e.request.url.startsWith(self.registration.scope)) return;
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok) { const copy = r.clone(); e.waitUntil(caches.open('fmm').then(c => c.put(e.request, copy))); }
    return r;
  }).catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || Response.error())));
});

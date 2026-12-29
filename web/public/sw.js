// Opens the app without signal. The newest files come from the server; the kept ones are only used when it does not answer. Answers of /api are never kept here.
const KEEP = 'files-1', FILES = ['/', '/app.js', '/logic.js', '/style.css', '/grenze.woff2', '/icon.svg', '/manifest.webmanifest'];
addEventListener('install', e => { e.waitUntil(caches.open(KEEP).then(c => c.addAll(FILES))); skipWaiting(); });
addEventListener('activate', e => e.waitUntil(clients.claim()));
addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin || !FILES.includes(u.pathname)) return;
  const kept = () => caches.match(u.pathname), slow = new Promise(ok => setTimeout(async () => { const r = await kept(); if (r) ok(r); }, 3000)); // weak signal: after 3 seconds the kept file opens
  e.respondWith(Promise.race([slow, fetch(e.request).then(r => { if (r.ok) { const copy = r.clone(); e.waitUntil(caches.open(KEEP).then(c => c.put(u.pathname, copy))); } return r; }, kept)]));
});

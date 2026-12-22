"""Puts the puzzles into the page. Makes dist/ (folder to host) and preview.html (the same game without the hosting extras)."""
import json, re, pathlib
d = pathlib.Path(__file__).parent; (d/'dist').mkdir(exist_ok=True)
t = (d/'index.src.html').read_text().replace('/*LEVELS*/[]', json.dumps(json.load(open(d/'levels.json')), indent=0))
(d/'dist/index.html').write_text(re.sub(r'<!--/?HOSTED-->\n', '', t))
(d/'preview.html').write_text(re.sub(r'<!--HOSTED-->.*?<!--/HOSTED-->\n', '', t, flags=re.S))
(d/'dist/manifest.json').write_text(json.dumps({"name": "Quiet Words", "short_name": "Quiet Words", "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#7fb4c4", "theme_color": "#7fb4c4", "icons": [{"src": "icon.png", "sizes": "512x512", "type": "image/png"}]}, indent=1))
(d/'dist/sw.js').write_text("""// Keeps a copy of the game on the iPad so it opens without internet, and picks up new versions when online.
const NAME = 'quiet-words';
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(NAME).then(c => c.addAll(['./', 'icon.png', 'manifest.json']))); });
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(NAME).then(async c => {
    const old = await c.match(e.request, {ignoreSearch: true});
    const fresh = fetch(e.request).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; });
    if (old) { e.waitUntil(fresh.catch(() => {})); return old; }
    return fresh;
  }));
});
""")

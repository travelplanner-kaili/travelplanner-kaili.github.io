/* 羅馬語音導覽地圖 offline helper
   - the map page: try the network first (so updates show up), fall back to the saved copy when offline
   - map tiles and fonts: keep what has been viewed, reuse it offline (no bulk pre-download)
   - walking routes: network only (the map falls back to straight-line estimates) */
// 2026-12-28 存檔時拿掉網址後面的 ?v=…，每個檔案只留最新一份（以前舊版會留著，沒網路時可能拿到舊的）
const VERSION = "audiorome-v2";
const PAGE = VERSION + "-page", TILES = "rome-tiles", FONTS = "rome-fonts";
const SHELL = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./apple-touch-icon.png"];
const MAX_TILES = 4000;

self.addEventListener("install", e => { e.waitUntil(caches.open(PAGE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith("audiorome-") && k.endsWith("-page") && k !== PAGE).map(k => caches.delete(k)))).then(() => caches.open(TILES)).then(c => c.keys().then(ks => Promise.all(ks.filter(r => r.url.includes("cartocdn")).map(r => c.delete(r))))).then(() => self.clients.claim()));
});

async function trimTiles() {
  const c = await caches.open(TILES), keys = await c.keys();
  for (let i = 0; i < keys.length - MAX_TILES; i++) await c.delete(keys[i]);
}

self.addEventListener("fetch", e => {
  const req = e.request; if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.pathname.endsWith("/offline-map.json")) return;   // the street map for offline use: saved by the page itself (存起來離線用)
  if (url.origin === location.origin) {
    // own files: always ask the server for the newest copy (no-cache), saved copy when offline
    e.respondWith(fetch(req, { cache: "no-cache" }).then(res => { if (res.ok) { const cp = res.clone(); caches.open(PAGE).then(c => c.put(url.origin + url.pathname, cp)); } return res; })
      .catch(() => caches.match(req, { ignoreSearch: true }).then(r => r || caches.match("./index.html"))));
    return;
  }
  const isTile = /tile\.openstreetmap\.org|basemaps\.cartocdn\.com|arcgisonline\.com/.test(url.host);
  const isFont = /fonts\.(googleapis|gstatic)\.com/.test(url.host);
  if (isTile || isFont) {
    const name = isTile ? TILES : FONTS;
    e.respondWith(caches.open(name).then(c => c.match(req).then(hit => {
      const net = fetch(req).then(res => { if (res && (res.ok || res.type === "opaque")) { c.put(req, res.clone()); if (isTile) trimTiles(); } return res; }).catch(() => hit);
      return hit || net;
    })));
  }
  // everything else (walking routes, Google links): straight to the network
});

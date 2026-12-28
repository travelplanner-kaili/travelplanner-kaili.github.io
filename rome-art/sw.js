/* 羅馬藝術觀 offline helper（照梵蒂岡導覽那份）
   - 自己的檔案：有網路就拿最新的（no-cache），沒網路用存下來的那份
   - 整頁是單一檔案（天花板照片也在裡面），打開過一次就能離線看
   - 畫作解說的大圖來自 Wikimedia，打開西斯汀頁時會先下載存起來 */
// 2026-12-28 存檔時拿掉網址後面的 ?v=…，每個檔案只留最新一份（以前舊版會留著，沒網路時可能拿到舊的）
const VERSION = "romeart-v2";
const IMG = "romeart-img";
const PAGE = VERSION + "-page";
const SHELL = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./apple-touch-icon.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(PAGE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith("romeart-") && k !== PAGE && k !== IMG).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const req = e.request; if (req.method !== "GET") return;
  const url = new URL(req.url);
  // 畫作大圖（Wikimedia）：存起來，之後沒網路也能看
  if (/(^|\.)wikimedia\.org$/.test(url.hostname)) {
    e.respondWith(caches.open(IMG).then(c => c.match(req.url).then(hit => hit || fetch(req).then(res => { c.put(req.url, res.clone()); return res; }))));
    return;
  }
  if (url.origin !== location.origin || url.pathname.endsWith("/offline-map.json")) return;   // 街道圖由頁面自己存
  e.respondWith(fetch(req, { cache: "no-cache" }).then(res => { if (res.ok) { const cp = res.clone(); caches.open(PAGE).then(c => c.put(url.origin + url.pathname, cp)); } return res; })
    .catch(() => caches.match(req, { ignoreSearch: true }).then(r => r || caches.match("./index.html"))));
});

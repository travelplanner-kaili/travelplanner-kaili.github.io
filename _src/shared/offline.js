/* ==== 離線（2026-12-28 她定的規則：每張地圖都要有「存起來離線用」）====
   底圖的圖磚（Esri）規定不能整批預先下載，所以離線的街道圖是自己畫的：<城市>/offline-map.json（shared/make_offline.py 用開放圖資做的），
   鋪在圖磚下面一層，只有沒網路（或圖磚讀不到）時才看得到；看過的圖磚照樣會留著。
   offlineBase＝畫那張圖；offlineSave＝按鈕。rome／lucca／venice／rome-audio（engine.js）和 rome-art 共用。 */
function offlineBase(map, tiles, url) {
  const pane = map.createPane("offbase"); pane.style.zIndex = 190; pane.style.pointerEvents = "none";
  let layer = null, busy = false;   // layer: made once, taken off the map again when the network is back
  const RAD = Math.PI / 180, wx = lng => (lng + 180) / 360 * 256, wy = lat => (1 - Math.log(Math.tan(lat * RAD) + 1 / Math.cos(lat * RAD)) / Math.PI) / 2 * 256;
  function decode(a, from, o) {   // -> flat [x0,y0,x1,y1…] in world pixels at zoom 0, plus its box
    const n = a.length - from, p = new Float64Array(n); let x = 0, y = 0, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (let i = 0; i < n; i += 2) { x += a[from + i]; y += a[from + i + 1]; const X = wx(o[0] + x / 1e5), Y = wy(o[1] + y / 1e5); p[i] = X; p[i + 1] = Y; if (X < x0) x0 = X; if (X > x1) x1 = X; if (Y < y0) y0 = Y; if (Y > y1) y1 = Y; }
    p.box = [x0, y0, x1, y1]; return p;
  }
  function build(d) {
    const poly = list => list.map(rs => { const r = rs.map(a => decode(a, 0, d.o)); r.box = r[0].box; return r; });
    const W = poly(d.w), LAND = poly(d.l), G = poly(d.g), B = poly(d.b), R = d.r.map(a => { const p = decode(a, 2, d.o); p.k = a[0]; p.n = a[1]; return p; });
    const area = [wx(d.box[0]), wy(d.box[3]), wx(d.box[2]), wy(d.box[1])], labels = {};
    const FONT = px => "600 " + px + "px -apple-system, 'Segoe UI', Roboto, Arial, sans-serif", pen = document.createElement("canvas").getContext("2d");
    /* street names: placed once per zoom for the whole city, so that a name crossing two tiles is the same in both */
    function names(z) {
      if (labels[z]) return labels[z];
      const s = Math.pow(2, z), px = z >= 18 ? 12.5 : 11, out = [], grid = new Map(), cell = 60; pen.font = FONT(px);
      const w = d.n.map(t => pen.measureText(t).width);
      const lines = R.filter(p => p.n >= 0 && (p.k > 0 || z >= 17)).sort((a, b) => b.k - a.k || b.length - a.length);
      for (const p of lines) {
        const need = w[p.n], cum = [0]; for (let i = 2; i < p.length; i += 2) cum.push(cum[cum.length - 1] + Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]) * s);
        const total = cum[cum.length - 1]; if (total < need * .7) continue;
        const at = m => { let i = 1; while (i < cum.length - 1 && cum[i] < m) i++; const f = cum[i] === cum[i - 1] ? 0 : (m - cum[i - 1]) / (cum[i] - cum[i - 1]); return [(p[2 * i - 2] + (p[2 * i] - p[2 * i - 2]) * f) * s, (p[2 * i - 1] + (p[2 * i + 1] - p[2 * i - 1]) * f) * s]; };
        let next = 0;
        for (let m = Math.min(total / 2, need / 2 + 20); m <= total - need * .35; m += 30) {
          if (m < next) continue;
          const a = at(Math.max(0, m - need / 2)), b = at(Math.min(total, m + need / 2)), len = Math.min(total, need), ch = Math.hypot(b[0] - a[0], b[1] - a[1]); if (ch < len * .96) continue;
          let ang = Math.atan2(b[1] - a[1], b[0] - a[0]); if (ang > Math.PI / 2) ang -= Math.PI; if (ang < -Math.PI / 2) ang += Math.PI;
          const x = (a[0] + b[0]) / 2, y = (a[1] + b[1]) / 2, dots = []; for (let t = -need / 2; t <= need / 2; t += px) dots.push([x + t * Math.cos(ang), y + t * Math.sin(ang)]);
          const hit = dots.some(([u, v]) => { const gx = Math.floor(u / cell), gy = Math.floor(v / cell); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const q of grid.get((gx + i) + "," + (gy + j)) || []) if (Math.hypot(q[0] - u, q[1] - v) < px * 1.5) return true; return false; });
          if (hit) continue;
          dots.forEach(q => { const k = Math.floor(q[0] / cell) + "," + Math.floor(q[1] / cell); (grid.get(k) || grid.set(k, []).get(k)).push(q); });
          out.push({ t: d.n[p.n], x, y, ang, r: need / 2 + px }); next = m + need + 320;
        }
      }
      return labels[z] = { px, out };
    }
    const Layer = L.GridLayer.extend({ createTile(c) {
      const el = document.createElement("canvas"), dpr = Math.min(2, window.devicePixelRatio || 1); el.width = el.height = 256 * dpr;
      const g = el.getContext("2d"), z = c.z, s = Math.pow(2, z), ox = c.x * 256, oy = c.y * 256, pad = 16 / s, v = [ox / s - pad, oy / s - pad, (ox + 256) / s + pad, (oy + 256) / s + pad];
      const seen = b => b[0] < v[2] && b[2] > v[0] && b[1] < v[3] && b[3] > v[1];
      const trace = (p, close) => { g.moveTo(p[0] * s - ox, p[1] * s - oy); for (let i = 2; i < p.length; i += 2) g.lineTo(p[i] * s - ox, p[i + 1] * s - oy); if (close) g.closePath(); };
      const fill = (list, color, edge) => { g.beginPath(); for (const r of list) if (seen(r.box)) for (const p of r) trace(p, true); g.fillStyle = color; g.fill("evenodd"); if (edge) { g.strokeStyle = edge; g.lineWidth = .7; g.stroke(); } };
      g.scale(dpr, dpr); g.lineJoin = g.lineCap = "round";
      g.fillStyle = "#E3DFD6"; g.fillRect(0, 0, 256, 256);   // outside the saved area
      g.fillStyle = "#F4F1E8"; g.fillRect(area[0] * s - ox, area[1] * s - oy, (area[2] - area[0]) * s, (area[3] - area[1]) * s);
      fill(G, "#D6E5C3"); fill(W, "#B5D5E8"); fill(LAND, "#F4F1E8"); if (LAND.length) fill(G, "#D6E5C3");
      if (z >= 15) fill(B, "#E4DDCD", z >= 16 ? "#CFC6B2" : "");
      const wide = Math.pow(2, z - 17), WD = [Math.max(z >= 16 ? 1 : 0, 3 * wide), Math.max(.8, 6.5 * wide), Math.max(1.8, 10 * wide)].map(x => Math.min(x, 26));
      const road = R.filter(p => (p.k > 0 || z >= 15) && seen(p.box));
      for (const cas of [1, 0]) for (const k of [0, 1, 2]) { if (!WD[k]) continue; g.beginPath(); for (const p of road) if (p.k === k) trace(p); g.strokeStyle = cas ? "#CDC5B4" : k === 2 ? "#FCE9B5" : "#FFFFFF"; g.lineWidth = WD[k] + (cas ? 1.4 : 0); g.stroke(); }
      if (z >= 16) { const lb = names(z); g.font = FONT(lb.px); g.textAlign = "center"; g.textBaseline = "middle"; g.lineWidth = 3; g.strokeStyle = "rgba(255,255,255,.92)"; g.fillStyle = "#5A5347";
        for (const t of lb.out) { const x = t.x - ox, y = t.y - oy; if (x < -t.r || x > 256 + t.r || y < -t.r || y > 256 + t.r) continue; g.save(); g.translate(x, y); g.rotate(t.ang); g.strokeText(t.t, 0, 0); g.fillText(t.t, 0, 0); g.restore(); } }
      return el;
    } });
    return new Layer({ pane: "offbase", minZoom: 12, maxZoom: 20, attribution: '離線街道圖 &copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>、Overture Maps Foundation' });
  }
  async function show() {
    if (busy || (layer && map.hasLayer(layer)) || !("caches" in window)) return; busy = true;
    try { if (!layer) { const hit = await caches.match(url, { ignoreSearch: true }); if (hit) layer = build(await hit.json()); } if (layer) layer.addTo(map); } catch (e) {}
    busy = false;
  }
  tiles.on("tileerror", show);
  window.addEventListener("offline", show); if (navigator.onLine === false) show();
  window.addEventListener("online", () => { if (layer && map.hasLayer(layer)) { layer.remove(); tiles.redraw(); } });   // the network is back: ask for the missing tiles again
  return { show };
}
/* the button. o: { store: cache name, files: [must be saved], images: () => [urls], imageStore, more: text after 「已存好」 } */
function offlineSave(o) {
  const btns = [...document.querySelectorAll(".off-save")], says = [...document.querySelectorAll(".off-say")];
  const say = (t, ok) => says.forEach(s => { s.textContent = t; s.hidden = !t; s.classList.toggle("ok", !!ok); s.parentNode.classList.toggle("off-ok", !!ok); });
  const lock = v => btns.forEach(b => { b.disabled = v; });
  if (!btns.length) return;
  if (!("caches" in window) || !("serviceWorker" in navigator) || !window.isSecureContext) { lock(true); say("（這個網址不能離線存）"); return; }
  const DONE = "✓ 已存好，沒網路也能用" + (o.more ? "（" + o.more + "）" : ""), imgs = () => (o.images ? o.images() : []);
  const missing = async () => { const out = []; for (const u of o.files) if (!(await caches.match(u))) out.push(u); if (imgs().length) { const c = await caches.open(o.imageStore); for (const u of imgs()) if (!(await c.match(u))) out.push(u); } return out; };
  const total = o.files.length + imgs().length;
  Promise.all([missing(), navigator.serviceWorker.getRegistration()]).then(([m, reg]) => {
    if (!m.length && reg) say(DONE, true); else if (m.length < total && m.some(u => o.files.includes(u)) && !imgs().length) say("離線版有更新，請再按一次"); else say("建議出發前在 Wi-Fi 下按一次"); });
  btns.forEach(b => b.addEventListener("click", async () => {
    lock(true); says.forEach(x => x.parentNode.classList.add("off-on")); say("下載中…"); let fail = 0, n = 0;
    try {
      if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});   // ask the phone not to clear it
      const ready = await Promise.race([navigator.serviceWorker.ready, new Promise(r => setTimeout(r, 20000))]); if (!ready) throw 0;   // the page itself is saved by sw.js
      const mine = await caches.open(o.store);
      for (const k of await mine.keys()) if (!o.files.some(u => new URL(u, location.href).href === k.url)) await mine.delete(k);   // an older street map
      const pics = o.imageStore && await caches.open(o.imageStore), list = o.files.map(u => [u, 0]).concat(imgs().map(u => [u, 1]));
      const work = async () => { while (list.length) { const [u, pic] = list.shift();
        try { if (pic) { if (!(await pics.match(u))) { let r; try { r = await fetch(u); } catch (e) { r = await fetch(u, { mode: "no-cors" }); } if (!r.ok && r.type !== "opaque") throw 0; await pics.put(u, r); } } else { const r = await fetch(u, { cache: "no-cache" }); if (!r.ok) throw 0; await mine.put(u, r); } } catch (e) { fail++; }
        if (total > 3) say("下載中…" + (++n) + "／" + total); } };
      await Promise.all([work(), work(), work()]);
      if (o.fonts) { const c = await caches.open(o.fonts); await Promise.all(performance.getEntriesByType("resource").map(r => r.name).filter(u => /^https:\/\/fonts\.(googleapis|gstatic)\.com\//.test(u)).map(async u => { if (!(await c.match(u))) { const r = await fetch(u); if (r.ok) await c.put(u, r); } })).catch(() => {}); }
    } catch (e) { fail = Math.max(fail, 1); }
    say(fail ? (total > 3 ? "有 " + fail + " 個沒下載到，請再按一次" : "沒有下載成功，請確認網路後再按一次") : DONE, !fail); lock(false); setTimeout(() => says.forEach(x => x.parentNode.classList.remove("off-on")), 5000);   // rome-art on a phone: the message lies over the tabs, so take it away again
  }));
}

/* ==== Venice only (2026-11-27): water-bus stops, traghetto crossings, 購物 ==== */
/*CITYWALK*/   // 2026-12-06: Venice's City Walk (ROUTES + Rome's City Walk code, put in by build_venice.py)

/* traghetti (€2 gondola ferries across the Grand Canal): teal pin + a short crossing line, as on the hand-drawn map */
SPOTS.forEach(s => { if (s.id.startsWith("tr_") && s.g) { s.g.style.setProperty("--c", "var(--ferry)"); s.g.style.setProperty("--pc", "var(--ferry)"); } });
SPOTS.forEach(s => { if (s.id.startsWith("tr_") && s.g) s.g.classList.add("is-ferry"); });   // dashed teal-tinted boxes
const ferryLayer = L.layerGroup().addTo(map);

/* the Grand Canal bridges: a bridge drawn across the canal (angle from the canal line, length = canal width + a little) */
const BRIDGE_IDS = ["rialto", "pontacc", "scalzi", "costituzione"];
{
  const P = ll => map.project(L.latLng(ll), 0);
  BRIDGE_IDS.forEach(id => {
    const s = SPOTS.find(x => x.id === id); if (!s || !s.g) return;
    const p = P(LL[id]); let best = null;
    for (let i = 0; i + 1 < CITY.river.length; i++) {
      const a = P(CITY.river[i]), b = P(CITY.river[i + 1]), d = b.subtract(a), t = Math.max(0, Math.min(1, ((p.x - a.x) * d.x + (p.y - a.y) * d.y) / (d.x * d.x + d.y * d.y || 1)));
      const dist = p.distanceTo(L.point(a.x + t * d.x, a.y + t * d.y)); if (!best || dist < best.dist) best = { dist, ang: Math.atan2(d.y, d.x) };
    }
    const ba = best.ang * 180 / Math.PI + 90; s.g.classList.add("is-bridge", "nolab"); s.g.style.setProperty("--ba", ba + "deg");
    // 2026-11-27: the name is written along the bridge, like a street name, beside the deck (no box)
    let ta = ((ba % 180) + 180) % 180; if (ta > 90) ta -= 180;   // keep the text upright
    const nm = L.marker(LL[id], { icon: L.divIcon({ className: "bridge-name", html: `<span class="lbl-obst" style="--ta:${ta}deg">${esc(s.name)}</span>`, iconSize: [0, 0] }), keyboard: false, zIndexOffset: 300 }).addTo(map);
    nm.on("click", e => { L.DomEvent.stopPropagation(e); if (picking || distMode) return; openSpot(id); });
    s.nameMark = nm;
  });
  const bw = () => { const w = Math.max(6, 26 * unitPx()); mapEl.style.setProperty("--bw", Math.round(w * 1.25 + 12) + "px"); mapEl.style.setProperty("--bh", Math.round(Math.max(8, Math.min(14, w * .35))) + "px"); };
  map.on("zoomend", bw); bw();
}
FERRY_CROSS.forEach(c => L.polyline(c, { className: "ferry-line", interactive: false }).addTo(ferryLayer));

/* water-bus (vaporetto): lines 1 and 2 drawn as dotted lines (2026-11-27, she asked for the stops joined into lines):
   1 = round dots, 2 = dashes; tap a line = its card, tap a stop = the stop card */
const vapLayer = L.layerGroup();
map.createPane("vap").style.zIndex = 380;   // above the canal, under the place pins
/* 2026-11-27 (later): the two lines are pushed apart on screen (11 px each side, where they run together) so a tap hits the right one.
   Every stop is a numbered circle on its line(s) — "1" on line 1, "2" on line 2 — drawn above the lines so the number is never covered
   (she asked for this); a stop of both lines has both circles side by side. The name sits on the bank side, off the lines.
   Place boxes keep clear of the lines (extraObstacles), so the water routes stay whole. */
const VGAP0 = 11; let VGAP = VGAP0;   // the gap and the circles shrink with the map when zoomed out (2026-11-27)
const vapLines = {}, vapHits = {}, vapOffPts = {};
const vapHit = ref => e => { L.DomEvent.stopPropagation(e); if (picking || distMode) return; openSpot("vline" + ref); };
VAP_ROUTES.forEach(r => {
  vapLines[r.ref] = L.polyline(r.pts, { pane: "vap", className: "vap-route vap-r" + r.ref, interactive: false }).addTo(vapLayer);
  vapHits[r.ref] = L.polyline(r.pts, { pane: "vap", className: "vap-hit", weight: 2 * VGAP - 2, opacity: 0 }).on("click", vapHit(r.ref)).addTo(vapLayer);
});
const vapMarks = VAP.map(v => {
  const own = ["1", "2", "N"].filter(x => v.lines.includes(x));
  const circles = own.length ? own.map(x => `<span class="vc vc${x}">${x}</span>`).join("") : '<span class="vc vc0"></span>';
  const m = L.marker(v.ll, { icon: L.divIcon({ className: "vap-mark", html: `<span class="v" title="${esc(v.name)}（水上巴士站）">V</span>${circles}<span class="vl lbl-obst">${esc((SPOTS.find(x => x.id === v.id) || {}).name || v.name)} <i>${esc(v.name)}</i></span>`, iconSize: [0, 0] }), keyboard: false, zIndexOffset: 500 });   // above the place pins and the lines
  m.on("click", e => { L.DomEvent.stopPropagation(e); if (picking || distMode) return; openSpot(v.id); });
  m.addTo(vapLayer); return m;
});
const nearOn = (pts, p) => { let best = null; for (let i = 0; i + 1 < pts.length; i++) { const q = L.LineUtil.closestPointOnSegment(p, pts[i], pts[i + 1]), d = q.distanceTo(p); if (!best || d < best.d) best = { d, q, i }; } return best; };
function layoutVap() {
  const vs = Math.min(1, Math.max(.5, Math.pow(2, (map.getZoom() - 16) * .6))); VGAP = VGAP0 * vs; mapEl.style.setProperty("--vs", vs.toFixed(3));
  Object.values(vapHits).forEach(h => h.setStyle({ weight: Math.max(8, 1.6 * VGAP) }));
  VAP_ROUTES.forEach(r => {
    const P = r.pts.map(x => map.latLngToLayerPoint(x));
    const O = P.map((p, i) => { if (!r.off[i]) return p; const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], dx = b.x - a.x, dy = b.y - a.y, l = Math.hypot(dx, dy) || 1;
      return L.point(p.x - dy / l * VGAP * r.off[i], p.y + dx / l * VGAP * r.off[i]); });
    vapOffPts[r.ref] = O; const ll = O.map(p => map.layerPointToLatLng(p));
    vapLines[r.ref].setLatLngs(ll); vapHits[r.ref].setLatLngs(ll);
  });
  VAP.forEach((v, k) => {
    const el = vapMarks[k].getElement(), raw = map.latLngToLayerPoint(v.ll), own = ["1", "2", "N"].filter(x => v.lines.includes(x));
    if (!own.length) { vapMarks[k].setLatLng(v.ll); if (el) { el.style.setProperty("--lx", "12px"); el.style.setProperty("--ly", "0px"); el.dataset.al = "l"; } return; }
    const pa = nearOn(vapOffPts[own[0]], raw), a = pa.q, qs = [a].concat(own.slice(1).map(x => nearOn(vapOffPts[x], a).q));   // 2026-12-06: up to 3 lines (1, 2, N)
    const mid = L.point(qs.reduce((t, q) => t + q.x, 0) / qs.length, qs.reduce((t, q) => t + q.y, 0) / qs.length);
    vapMarks[k].setLatLng(map.layerPointToLatLng(mid));
    if (!el) return;
    const cs = el.querySelectorAll(".vc");
    qs.slice(0, cs.length).forEach((q, n) => { cs[n].style.left = (q.x - mid.x) + "px"; cs[n].style.top = (q.y - mid.y) + "px"; });
    // the name: across the line(s), on the bank side of the real stop, clear of the circles
    const O = vapOffPts[own[0]], s0 = O[pa.i], s1 = O[pa.i + 1], tl = Math.hypot(s1.x - s0.x, s1.y - s0.y) || 1;
    let nx = -(s1.y - s0.y) / tl, ny = (s1.x - s0.x) / tl;
    const side = (raw.x - mid.x) * nx + (raw.y - mid.y) * ny; if (side < 0) { nx = -nx; ny = -ny; }
    const far = Math.max(...qs.map(q => (q.x - mid.x) * nx + (q.y - mid.y) * ny)) + 16;
    el.style.setProperty("--lx", (nx * far).toFixed(1) + "px"); el.style.setProperty("--ly", (ny * far).toFixed(1) + "px");
    el.dataset.al = Math.abs(nx) < .4 ? (ny > 0 ? "b" : "t") : nx > 0 ? "l" : "r";
  });
}
/* obstacles for the place boxes: small squares along both lines (on screen), plus the ferry crossings */
window.extraObstacles = () => {
  if (!vapOn || !vapMain) return [];
  const out = [], W = mapEl.clientWidth, H = mapEl.clientHeight, add = (p, r) => { if (p.x > -20 && p.y > -20 && p.x < W + 20 && p.y < H + 20) out.push({ x: p.x - r, y: p.y - r, w: 2 * r, h: 2 * r }); };
  Object.values(vapLines).forEach(pl => {
    const pts = pl.getLatLngs().map(x => map.latLngToContainerPoint(x));
    for (let i = 0; i + 1 < pts.length; i++) { const a = pts[i], b = pts[i + 1], n = Math.max(1, Math.ceil(a.distanceTo(b) / 8));
      for (let t = 0; t < n; t++) add(L.point(a.x + (b.x - a.x) * t / n, a.y + (b.y - a.y) * t / n), 4); }
  });
  return out;
};
map.on("zoomend", layoutVap);
let vapOn = true; try { vapOn = localStorage.getItem("trip-vap-venice") !== "0"; } catch (e) {}
/* 2026-12-06: 水路交通 has two small buttons: 主要 (lines 1, 2, N; on by default) and 外島 (3, 4.1/4.2, 12; off by default).
   The 面具節 water-show stretch (4.1/4.2/5.1/5.2 to Bacini) shows only while 面具節 is on. All of it hides with 水路交通. */
let vapMain = true, isleOn = false;
try { vapMain = localStorage.getItem("trip-vapmain-venice") !== "0"; isleOn = localStorage.getItem("trip-isle-venice") === "1"; } catch (e) {}
const isleLayer = L.layerGroup(), carnVapLayer = L.layerGroup(), isleBounds = L.latLngBounds([]);
VAP_ISLE.lines.forEach(r => { const g = r.carn ? carnVapLayer : isleLayer; if (!r.carn) isleBounds.extend(r.pts);
  L.polyline(r.pts, { pane: "vap", className: "vap-route vap-r" + r.cls, interactive: false }).addTo(g);
  L.polyline(r.pts, { pane: "vap", className: "vap-hit", weight: 16, opacity: 0 }).on("click", vapHit(r.card)).addTo(g); });
VAP_ISLE.stops.forEach(v => L.marker(v.ll, { icon: L.divIcon({ className: "isle-mark" + (v.carn ? " carn" : ""), html: `<span class="d"></span><span class="n">${esc(v.name)}</span>`, iconSize: [0, 0] }), keyboard: false, zIndexOffset: 400 })
  .on("click", vapHit(v.card)).addTo(v.carn ? carnVapLayer : isleLayer));
function applyVap() {   // 【水路交通】: the water-bus lines and stops, and the traghetti (pins, boxes, crossing lines)
  if (vapOn && vapMain) vapLayer.addTo(map); else vapLayer.remove();
  if (vapOn) ferryLayer.addTo(map); else ferryLayer.remove();
  if (vapOn && isleOn) isleLayer.addTo(map); else isleLayer.remove();
  if (vapOn && window.CARN_ON) carnVapLayer.addTo(map); else carnVapLayer.remove();
  document.querySelectorAll(".vsub").forEach(b => b.setAttribute("aria-pressed", b.dataset.vs === "main" ? vapMain : isleOn));
  document.querySelectorAll(".vap-sub").forEach(x => x.classList.toggle("off", !vapOn));
  if (vapOn && vapMain) layoutVap();
  layoutLabels();
  document.querySelectorAll(".vap-chip").forEach(b => b.setAttribute("aria-pressed", vapOn));
  const sm = map.getZoom() < 16; if (mapEl.classList.contains("vap-small") !== sm) { mapEl.classList.toggle("vap-small", sm); layoutLabels(); }   // names only when zoomed in: place labels would cover them
}
document.querySelectorAll(".vsub").forEach(b => b.addEventListener("click", e => {
  e.stopPropagation();
  if (b.dataset.vs === "main") vapMain = !vapMain; else isleOn = !isleOn;
  if (!vapOn) { vapOn = true; try { localStorage.setItem("trip-vap-venice", "1"); } catch (er) {} }
  try { localStorage.setItem("trip-vapmain-venice", vapMain ? "1" : "0"); localStorage.setItem("trip-isle-venice", isleOn ? "1" : "0"); } catch (er) {}
  applyVap(); applySup();
  if (b.dataset.vs === "isle" && isleOn) map.flyToBounds(isleBounds.extend(map.getCenter()), { padding: [40, 40], duration: .8 });   // the islands are off-screen: show them
}));
window.applyVap = applyVap;
document.querySelectorAll(".vap-chip").forEach(b => b.addEventListener("click", () => { vapOn = !vapOn; try { localStorage.setItem("trip-vap-venice", vapOn ? "1" : "0"); } catch (e) {} applyVap(); applySup(); }));
map.on("zoomend", applyVap);

/* ---- 購物: pink shopping streets are always on the map; the button adds the shops (solid boxes), like Rome ---- */
let shopOn = false;
{
  const _applySup = applySup;
  applySup = function () {
    _applySup();
    SPOTS.forEach(s => {
      if (s.shopStreet || s.cat === "vap" || s.isLine) { s.g.classList.add("gone"); return; }   // streets are the pink lines, stops are the yellow V
      if (s.id.startsWith("tr_")) { s.g.classList.toggle("gone", !vapOn); s.g.classList.remove("dim"); return; }   // ferries follow 水路交通 only, not 推薦／需購票
      if (s.tier === "購物") { s.g.classList.toggle("gone", !shopOn || !(window.shopKindOk ? shopKindOk(s) : true)); s.g.classList.toggle("shopbox", shopOn); s.g.classList.remove("dim"); }
      else if (shopOn && s.cat !== "base") { if (s.sup) s.g.classList.add("gone"); s.g.classList.remove("dim"); }
    });
    SPOTS.forEach(s => { if (s.g.classList.contains("on-route") && !s.shopStreet && s.cat !== "vap" && !s.isLine) s.g.classList.remove("gone"); });   // a City Walk shows its stops (shops too)
    document.querySelectorAll("#f-sup, .chip[data-cat], #f-cold").forEach(c => c.classList.toggle("muted", shopOn));
    layoutLabels();
  };
}
document.querySelectorAll(".shop-btn").forEach(b => b.addEventListener("click", () => {
  shopOn = !shopOn; window.SHOP_ON = shopOn; document.querySelectorAll(".shop-btn").forEach(x => x.setAttribute("aria-pressed", shopOn)); applySup();
}));
applyDays(); applySup(); applyVap();

/* ---- 2026-12-06 she: long how-to info as one fold-out block (s.fold: intro, table, terms, steps), at the end of 實用資訊 ---- */
{
  const _openF = openSpot;
  openSpot = function (id) {
    _openF.apply(this, arguments);
    const s = byId(id), dr = document.getElementById("drawer"); if (!s || !s.fold || !dr || dr.querySelector(".fold-blk")) return;
    const f = s.fold, d = document.createElement("details"); d.className = "fold-blk";
    const cell = c => c === "—" ? '<td class="none">—</td>' : `<td>${esc(c)}</td>`;
    d.innerHTML = `<summary>${esc(f.title)}</summary><div class="fb-in">
      ${f.intro ? `<p>${esc(f.intro)}</p>` : ""}
      ${f.img ? `<figure class="fb-fig"><img src="${f.img}" alt="${esc(f.img_alt || "")}" loading="lazy"><figcaption>${esc(f.img_cap || "")}</figcaption></figure>` : ""}
      ${f.rows ? `<h5>${esc(f.table_title || "時間表")}</h5><table><thead><tr>${f.head.map(h => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${f.rows.map(r => `<tr>${r.map(cell).join("")}</tr>`).join("")}</tbody></table>${f.note ? `<small>${esc(f.note)}</small>` : ""}` : ""}
      ${f.cards ? `<h5>${esc(f.cards_title || "")}</h5>${f.cards.map(([t, rs]) => `<div class="fb-card"><b>${esc(t)}</b>${rs.map(([k, v]) => `<div class="fb-row"><span>${esc(k)}</span><span>${esc(v)}</span></div>`).join("")}</div>`).join("")}${f.note && !f.rows ? `<small>${esc(f.note)}</small>` : ""}` : ""}
      ${f.defs ? `<h5>各種儀式的差別</h5><dl>${f.defs.map(([t, x]) => `<dt>${esc(t)}</dt><dd>${esc(x)}</dd>`).join("")}</dl>` : ""}
      ${(f.more || []).map(([t, xs]) => `<h5>${esc(t)}</h5><ul class="fb-ul">${xs.map(x => `<li>${esc(x)}</li>`).join("")}</ul>`).join("")}
      ${f.steps ? `<h5>怎麼參加</h5><ol>${f.steps.map(x => `<li>${esc(x)}</li>`).join("")}</ol>` : ""}</div>`;
    d.addEventListener("click", e => e.stopPropagation());   // phone: a tap inside does not close the card
    const host = dr.querySelector('.rt-panel[data-panel="tips"]') || dr; host.append(d);
  };
}

/* ---- 2026-12-06 she: the six sestieri (districts) named on the map, faint, only when zoomed out (zoom < 16).
   Positions: the OSM place=neighbourhood points (Nominatim, fetched through her desktop browser). No borders drawn. ---- */
{
  const SEST = [["聖馬可區", "San Marco", 45.43483, 12.33402], ["城堡區", "Castello", 45.4347, 12.35091], ["卡納雷吉歐區", "Cannaregio", 45.44383, 12.32704],
    ["聖保羅區", "San Polo", 45.43795, 12.32933], ["聖十字區", "Santa Croce", 45.43857, 12.31934], ["多爾索杜羅區", "Dorsoduro", 45.43313, 12.31903]];
  map.createPane("sestiere"); const pn = map.getPane("sestiere"); pn.style.zIndex = 390; pn.style.pointerEvents = "none";
  const sl = L.layerGroup(SEST.map(([zh, it, la, lo]) => L.marker([la, lo], { pane: "sestiere", interactive: false, keyboard: false,
    icon: L.divIcon({ className: "sestiere", html: `<span>${zh}<i>${it}</i></span>`, iconSize: [0, 0] }) })));
  const showS = () => { if (map.getZoom() < 16) sl.addTo(map); else sl.remove(); };
  map.on("zoomend", showS); showS();
  const st = document.createElement("style");
  st.textContent = `.sestiere span { position: absolute; transform: translate(-50%, -50%); white-space: nowrap; text-align: center; font: 800 15px/1.15 var(--f-body); letter-spacing: .12em; color: var(--ink); opacity: .38; text-shadow: 0 0 3px var(--paper), 0 0 3px var(--paper); }
.sestiere i { display: block; font: italic 600 11px var(--f-body); letter-spacing: .08em; }
@media (max-width: 640px) { .sestiere span { font-size: 13px; } .sestiere i { font-size: 10px; } }`;
  document.head.append(st);
}

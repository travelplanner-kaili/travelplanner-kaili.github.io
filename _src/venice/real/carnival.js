
/* ---- 2026-12-05 she: 2027 面具節 (Carnevale di Venezia, 1/23–2/9). A 面具節 button like City Walk: the carnival places,
   a time bar (default 現在, Venice time) that lights up what is on where, the day's schedule, and 加入行程 for each place.
   It is only for that one week: from 2027-02-10 00:00 Venice time the button and the carnival-only places disappear by
   themselves (she stops updating the maps after February). CARN comes from build_venice.py. ---- */
(function () {
  const C = window.CARN; if (!C) return;
  const END = Date.parse(C.end), qs = new URLSearchParams(location.search);
  const fake = qs.get("carnnow");   // test / demo: ?carnnow=2027-02-06T15:00 (Venice time)
  const carnSpots = SPOTS.filter(s => s.carn);
  if (Date.now() >= END && !fake) {   // over: take everything away, the map is back to normal
    document.querySelectorAll(".carn-btn").forEach(b => b.remove());
    carnSpots.forEach(s => s.g.classList.add("gone", "carn-over"));
    const _a = applySup; applySup = function () { _a(); carnSpots.forEach(s => s.g.classList.add("gone")); };
    applySup(); return;
  }
  const WDS = "日一二三四五六";
  const pad = n => String(n).padStart(2, "0");
  const toMin = t => { const [h, m] = t.split(":").map(Number); return h * 60 + m; };
  const fmt = m => pad(Math.floor(m / 60) % 24) + ":" + pad(m % 60);
  /* the festival days as "YYYY-MM-DD" */
  const DAYS = []; for (let d = new Date(C.start + "T12:00:00Z"); d <= new Date(C.last + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + 1)) DAYS.push(d.toISOString().slice(0, 10));
  const dLabel = k => { const d = new Date(k + "T12:00:00Z"); return (d.getUTCMonth() + 1) + "/" + d.getUTCDate() + "（" + WDS[d.getUTCDay()] + "）"; };
  /* now, in Venice */
  function veniceNow() {
    if (fake) { const [d, t] = fake.split("T"); return { day: d, min: toMin(t || "12:00") }; }
    const p = Object.fromEntries(new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Rome", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).formatToParts(new Date()).map(x => [x.type, x.value]));
    return { day: `${p.year}-${p.month}-${p.day}`, min: +p.hour * 60 + +p.minute };
  }
  const inFest = n => DAYS.includes(n.day);
  /* which plan day is this festival day (her 我的行程 dates are like 2/5) */
  const planDayOf = k => { const d = new Date(k + "T12:00:00Z"), md = (d.getUTCMonth() + 1) + "/" + d.getUTCDate(); return PDAYS.find(p => p.date === md); };
  const onDay = (e, k) => !e.days || e.days.includes(k);
  const timed = C.events.filter(e => !e.tba);
  /* 2027-01-01 the official programme: a slot is [start, end] or [start, null, minutes]: no official end, lit on the map for that long */
  const endMin = sl => sl[1] ? toMin(sl[1]) : toMin(sl[0]) + (sl[2] || 60);
  const slotTxt = sl => sl[1] ? sl[0] + "–" + sl[1] : sl[0] + " 開始";
  const slotsTxt = ss => ss.every(x => !x[1]) ? ss.map(x => x[0]).join("、") + " 開始" : ss.map(slotTxt).join("、");
  const isStreet = e => e.title.startsWith("街頭表演");
  const order = (a, b) => (a.every ? 1 : 0) - (b.every ? 1 : 0) || (b.star ? 1 : 0) - (a.star ? 1 : 0) || isStreet(a) - isStreet(b) || toMin(a.slots[0][0]) - toMin(b.slots[0][0]);
  const tags = e => (e.star ? '<i class="cp-star" title="重點節目">★</i>' : "") + (e.fee ? '<i class="cp-fee">收費</i>' : e.free ? '<i class="cp-free">免費</i>' : "");
  const live = (e, k, m) => onDay(e, k) && e.slots.some(sl => m >= toMin(sl[0]) && m < endMin(sl));
  const soon = (e, k, m) => onDay(e, k) && !live(e, k, m) && e.slots.some(([a]) => toMin(a) > m && toMin(a) - m <= 60);
  const phaseOf = m => C.phases.find(p => m >= toMin(p.from) && m < toMin(p.to)) || C.phases[C.phases.length - 1];

  map.createPane("carnArea").style.zIndex = 395;   // above the water-bus lines, under the place pins
  const areaLayer = L.layerGroup().addTo(map);
  let on = false, sel = null, followNow = true;
  /* ---- panel on the map ---- */
  const mapbox = document.querySelector(".mapbox") || document.getElementById("map").parentElement;
  const pane = document.createElement("div"); pane.className = "carn-pane"; pane.id = "carn-pane"; pane.hidden = true;
  pane.innerHTML = `<div class="cp-head"><b>2027 面具節</b><span class="cp-range">${dLabel(DAYS[0])}～${dLabel(DAYS[DAYS.length - 1])}</span>
      <button type="button" class="cp-table">活動表</button><button type="button" class="cp-fold" aria-label="收起" aria-expanded="true">▾</button></div>
    <div class="cp-body">
      <div class="cp-row"><select class="cp-day" aria-label="哪一天"></select><button type="button" class="cp-now" aria-pressed="true">現在</button></div>
      <div class="cp-row cp-trow"><input type="range" class="cp-time" min="${6 * 60}" max="${24 * 60 - 15}" step="15" aria-label="時間"><output class="cp-tlab"></output></div>
      <p class="cp-note" hidden></p>
      <p class="cp-key"><i></i>免費活動進行中<i class="o"></i>要買票，或官網沒寫是否免費</p>
      <div class="cp-phase"></div>
      <div class="cp-list"></div>
      <p class="cp-src">${C.srcNote}</p>
    </div>`;
  mapbox.appendChild(pane);
  L.DomEvent.disableClickPropagation(pane); L.DomEvent.disableScrollPropagation(pane);
  const daySel = pane.querySelector(".cp-day"), tIn = pane.querySelector(".cp-time"), tLab = pane.querySelector(".cp-tlab"), nowBtn = pane.querySelector(".cp-now");
  daySel.innerHTML = DAYS.map(k => `<option value="${k}">${dLabel(k)}${planDayOf(k) ? "・我的行程" : ""}</option>`).join("");
  const foldBtn = pane.querySelector(".cp-fold");
  foldBtn.addEventListener("click", () => setMode(mode === 2 ? 1 : 2));

  function pickDefault() {
    const n = veniceNow();
    if (inFest(n)) return { day: n.day, min: Math.max(6 * 60, Math.min(n.min, 24 * 60 - 15)), live: true };
    const pd = DAYS.find(k => planDayOf(k)) || DAYS[0];   // before / outside the festival: start on the first day that is in 我的行程
    return { day: pd, min: 15 * 60, live: false };
  }
  function setSel(day, min) { const nd = !sel || sel.day !== day; sel = { day, min }; daySel.value = day; tIn.value = min; render(); if (nd && on) applySup(); }
  daySel.addEventListener("change", () => { followNow = false; setSel(daySel.value, +tIn.value); });
  tIn.addEventListener("input", () => { followNow = false; setSel(daySel.value, +tIn.value); });
  nowBtn.addEventListener("click", () => { followNow = true; const d = pickDefault(); setSel(d.day, d.min); });
  setInterval(() => { if (on && followNow) { const d = pickDefault(); if (d.live) setSel(d.day, d.min); } }, 60000);

  const placeBtn = id => { const s = byId(id); return `<button type="button" class="cp-place" data-id="${id}">${(C.label || {})[id] || (s ? s.name : id)}</button>`; };
  const placesHtml = e => e.where.map(placeBtn).join("") + (e.at ? `<span class="cp-at">${e.at}</span>` : "");
  function addBtn(id, k) {
    const pd = planDayOf(k); if (!pd) return "";
    const inIt = (plan.days[pd.k] || []).some(x => x.id === id);
    return `<button type="button" class="cp-add${inIt ? " on" : ""}" data-id="${id}" data-k="${pd.k}">${inIt ? "✓ 已在 " : "＋ 加入 "}${pd.date}</button>`;
  }
  function render() {
    const { day, min } = sel, n = veniceNow(), isNow = followNow && inFest(n);
    nowBtn.setAttribute("aria-pressed", isNow);
    tLab.textContent = fmt(min);
    const note = pane.querySelector(".cp-note");
    note.hidden = inFest(n);
    if (!inFest(n)) note.textContent = Date.now() < Date.parse(C.start + "T00:00:00+01:00") || fake ? `面具節還沒開始（${dLabel(DAYS[0])} 開始）。先拖時間軸，看看每個時段哪裡有活動。` : "";
    const ph = phaseOf(min);
    pane.querySelector(".cp-phase").innerHTML = `<b>${ph.from}～${ph.to === "24:00" ? "深夜" : ph.to}｜${ph.title}</b><span>${ph.short}</span>`;
    const A1 = timed.filter(e => live(e, day, min)).sort(order), A2 = timed.filter(e => soon(e, day, min)).sort(order);
    const L1 = A1.filter(e => !e.off), L2 = A2.filter(e => !e.off), O = A1.concat(A2).filter(e => e.off);
    const item = (e, tag) => `<li class="${tag}"><span class="cp-when">${slotsTxt(e.slots)}</span><b>${tags(e)}${e.title}</b>${e.note ? `<small class="cp-enote">${e.note}</small>` : ""}<span class="cp-where">${placesHtml(e)}</span></li>`;
    pane.querySelector(".cp-list").innerHTML =
      (L1.length ? `<h5>${isNow ? "現在" : fmt(min)} 正在進行</h5><ul>${L1.map(e => item(e, "is-live")).join("")}</ul>` : `<h5>${isNow ? "現在" : fmt(min)} 沒有排定的活動</h5>`) +
      (L2.length ? `<h5>一小時內開始</h5><ul>${L2.map(e => item(e, "is-soon")).join("")}</ul>` : "") +
      (O.length ? `<details class="cp-off"><summary>不在本島的活動（${O.length}）</summary><ul>${O.map(e => item(e, "")).join("")}</ul></details>` : "");
    paint(day, min);
  }
  /* map: the carnival places show; the ones on now glow, the ones starting soon get a ring; everything else steps back */
  function paint(day, min) {
    /* 2027-01-01 she: purple = a free event is on here right now (the whole square / street / canal stretch); paid or unknown = a grey ring */
    const freeIds = new Set(), otherIds = new Set(), soonIds = new Set(), all = new Set(), canal = new Set();
    C.events.filter(e => onDay(e, day)).forEach(e => e.where.forEach(id => all.add(id)));
    timed.forEach(e => {
      if (live(e, day, min)) { e.where.forEach(id => (e.free ? freeIds : otherIds).add(id)); if (e.canal) canal.add(e.canal.join()); }
      else if (e.free && soon(e, day, min)) e.where.forEach(id => soonIds.add(id));
    });
    freeIds.forEach(id => { soonIds.delete(id); otherIds.delete(id); });
    SPOTS.forEach(s => {
      s.g.classList.toggle("carn-live", on && freeIds.has(s.id));
      s.g.classList.toggle("carn-other", on && otherIds.has(s.id));
      s.g.classList.toggle("carn-soon", on && soonIds.has(s.id));
      s.g.classList.toggle("carn-dim", on && !all.has(s.id) && s.cat !== "base");
      s.g.classList.toggle("carn-nolab", on && s.cat !== "base"); if (on && s.cat !== "base") s.g.classList.add("nolab"); else if (s.carnNolab) s.g.classList.remove("nolab"); s.carnNolab = on && s.cat !== "base" && !NOLAB0.has(s.id);
      if (s.carn) { const c = freeIds.has(s.id) ? "var(--carn)" : "var(--carn-other)"; s.g.style.setProperty("--c", c); s.g.style.setProperty("--pc", c); }
    });
    areaLayer.clearLayers();
    if (on) {
      canal.forEach(k => { const [a, b] = k.split(",").map(Number); L.polyline(C.canal.slice(a, b + 1), { pane: "carnArea", className: "carn-canal", interactive: false }).addTo(areaLayer); });
      freeIds.forEach(id => { const a = C.areas[id]; if (!a) return;
        const o = { pane: "carnArea", className: "carn-area" };
        (a.c ? L.circle(a.c, { ...o, radius: a.r }) : L.polygon(a, o)).on("click", () => openSpot(id)).addTo(areaLayer); });
    }
    /* what the map's own labels say: free places first (★ before the rest), then the paid ones */
    tagList = [];
    timed.filter(e => on && !e.off && live(e, day, min)).sort(order).forEach(e => e.where.forEach(id => {
      if (freeIds.has(id) && !e.free) return;
      let t = tagList.find(x => x.id === id); if (!t) tagList.push(t = { id, free: freeIds.has(id), star: false, ev: [], rank: 0 });
      if (e.star) t.star = true; t.ev.push([e, e.slots.find(sl => min >= toMin(sl[0]) && min < endMin(sl))]);
    }));
    tagList.forEach(t => { t.rank = (t.free ? 0 : 10) + (t.star ? 0 : 2) + (t.id === "piazza" ? -1 : 0) + (t.ev.every(x => x[0].every) ? 5 : 0); });
    tagList.sort((a, b) => a.rank - b.rank);
    placeTags(); layoutLabels();
  }
  /* 2027-01-01 she: on the phone she could not match the list with the map, so the purple places carry their own label: place + what is on.
     These labels replace the normal name boxes while 面具節 is on; no room = first the short form, then just the purple area. */
  const NOLAB0 = new Set(SPOTS.filter(s => s.g.classList.contains("nolab")).map(s => s.id));
  const tagLayer = L.layerGroup().addTo(map); let tagList = [];
  map.createPane("carnTag").style.zIndex = 665;
  const SHORT = { "聖馬可廣場舞台": "舞台表演", "最美面具比賽": "面具比賽", "最美面具決賽": "面具決賽", "最美面具遊行（不計分）": "面具遊行", "威尼斯節：水上遊行": "水上遊行", "瑪麗亞節：水上遊行": "水上遊行",
    "尼科洛蒂的瑪麗亞：水上遊行": "水上遊行", "尼科洛蒂的瑪麗亞：12 位瑪麗亞登台": "瑪麗亞登台", "華服面具玩家拍照": "華服面具拍照", "卡薩諾瓦：時光嘉年華（互動演出）": "卡薩諾瓦演出", "官方晚宴秀 Carnevalarium": "官方晚宴秀" };
  const shortT = e => SHORT[e.title] || e.title.replace(/（.*?）/g, "").replace(/^(大殿主題導覽|音樂會 Incroci|Cefala Cefania 的冒險)：.*/, "$1").trim();
  const nameOf = id => (C.label || {})[id] || (byId(id) || {}).name || id;
  function placeTags() {
    tagLayer.clearLayers(); if (!on || !tagList.length) return;
    const mr = mapEl.getBoundingClientRect(), mw = mapEl.clientWidth, mh = mapEl.clientHeight;
    const pr = pane.getBoundingClientRect(), boxes = coverBoxes(mr).slice(); boxes.push({ x: pr.left - mr.left, y: pr.top - mr.top, w: pr.width, h: pr.height });
    const P = tagList.map(t => ({ t, s: byId(t.id) })).filter(o => o.s).map(o => ({ ...o, p: map.latLngToContainerPoint(o.s.ll) })).filter(o => o.p.x > 0 && o.p.y > 0 && o.p.x < mw && o.p.y < mh);
    P.forEach(o => boxes.push({ x: o.p.x - 11, y: o.p.y - 11, w: 22, h: 22, pin: o.s.id }));
    const hit = (r, id) => r.x < 3 || r.y < 3 || r.x + r.w > mw - 3 || r.y + r.h > mh - 3 || boxes.some(b => b.pin !== id && r.x < b.x + b.w && r.x + r.w > b.x && r.y < b.y + b.h && r.y + r.h > b.y);
    P.forEach(({ t, s, p }) => {
      const line = ([e, sl]) => `<span>${e.star ? "★" : ""}${shortT(e)} <em>${sl[1] ? "到 " + (sl[1] === "24:00" ? "深夜" : sl[1]) : sl[0] + " 開始"}</em></span>`;
      const forms = [`<b>${nameOf(t.id)}</b>${t.ev.slice(0, 2).map(line).join("")}`, `<b>${nameOf(t.id)}</b><span>${t.ev[0][0].star ? "★" : ""}${shortT(t.ev[0][0])}</span>`, `<span>${t.ev[0][0].star ? "★" : ""}${shortT(t.ev[0][0])}</span>`];
      for (const html of forms) {
        const el = document.createElement("div"); el.className = "carn-tag lbl-obst" + (t.free ? "" : " other"); el.innerHTML = html; el.style.visibility = "hidden"; mapEl.appendChild(el);
        const W = el.offsetWidth, H = el.offsetHeight; el.remove(); el.style.visibility = "";
        let at = null;
        for (const d of [13, 22, 34]) { for (const [dx, dy] of [[d, -H / 2], [-d - W, -H / 2], [-W / 2, -d - H], [-W / 2, d], [d - 3, -d - H + 6], [d - 3, d - 6], [-d - W + 3, -d - H + 6], [-d - W + 3, d - 6]]) { const r = { x: p.x + dx, y: p.y + dy, w: W, h: H }; if (!hit(r, t.id)) { at = [dx, dy, r]; break; } } if (at) break; }
        if (!at) continue;
        boxes.push(at[2]);
        L.marker(s.ll, { pane: "carnTag", keyboard: false, icon: L.divIcon({ className: "carn-tagwrap", html: el.outerHTML, iconSize: [W, H], iconAnchor: [-at[0], -at[1]] }) }).on("click", () => openSpot(t.id)).addTo(tagLayer);
        break;
      }
    });
  }
  let tagT = 0; map.on("zoomend moveend resize", () => { if (!on) return; clearTimeout(tagT); tagT = setTimeout(() => { placeTags(); layoutLabels(); }, 60); });
  pane.addEventListener("click", e => {
    const p = e.target.closest(".cp-place"); if (p) { const s = byId(p.dataset.id); if (s) { map.panTo(s.ll); openSpot(s.id); } return; }
  });

  /* ---- 活動表 (the whole schedule) ---- */
  const tbl = document.createElement("div"); tbl.className = "carn-table"; tbl.id = "carn-table"; tbl.hidden = true;
  tbl.setAttribute("role", "dialog"); tbl.setAttribute("aria-label", "2027 面具節活動表");
  document.body.appendChild(tbl);
  function renderTable() {
    const day = sel ? sel.day : DAYS[0];
    const rows = timed.filter(e => onDay(e, day)).flatMap(e => e.slots.map(sl => ({ e, sl }))).sort((a, b) => toMin(a.sl[0]) - toMin(b.sl[0]) || (b.e.star ? 1 : 0) - (a.e.star ? 1 : 0));
    const tba = C.events.filter(e => e.tba && onDay(e, day));
    const tr = ({ e, sl }) => `<tr><td>${sl === "all" ? e.slots.map(x => `<span class="ct-sl">${slotTxt(x)}</span>`).join("") : sl ? slotTxt(sl) : "時間未公布"}</td><td><b>${tags(e)}${e.title}</b>${e.note ? `<small>${e.note}</small>` : ""}</td><td>${e.where.length > 3 ? placesHtml(e) : e.where.map(id => placeBtn(id) + addBtn(id, day)).join("") + (e.at ? `<span class="cp-at">${e.at}</span>` : "")}</td></tr>`;
    const table = rs => `<table><thead><tr><th>時間</th><th>活動</th><th>地點</th></tr></thead><tbody>${rs.map(tr).join("")}</tbody></table>`;
    const street = timed.filter(e => onDay(e, day) && !e.off && isStreet(e)).sort((a, b) => toMin(a.slots[0][0]) - toMin(b.slots[0][0])).map(e => ({ e, sl: "all" }));
    const daily = rows.filter(r => r.e.every).concat(tba.filter(e => e.every).map(e => ({ e })));   // 2027-01-01 she: morning things after the evening ones looked wrong, so what runs every day has its own heading
    const inIsle = rows.filter(r => !r.e.off && !isStreet(r.e) && !r.e.every).concat(tba.filter(e => !e.off && !e.every).map(e => ({ e }))), outIsle = rows.filter(r => r.e.off).concat(tba.filter(e => e.off).map(e => ({ e })));
    tbl.innerHTML = `<div class="ct-box"><button type="button" class="ct-x" aria-label="關閉">×</button>
      <h3>2027 威尼斯面具節　${dLabel(DAYS[0])}～${dLabel(DAYS[DAYS.length - 1])}</h3>
      <p class="ct-src">${C.srcNote}</p>
      <h4>每天的活動　<select class="ct-day" aria-label="哪一天">${DAYS.map(k => `<option value="${k}"${k === day ? " selected" : ""}>${dLabel(k)}${planDayOf(k) ? "・我的行程" : ""}</option>`).join("")}</select></h4>
      <p class="ct-src">★ 重點節目。點地點可以看介紹。</p>
      ${inIsle.length ? table(inIsle) : `<p class="ct-src">這天沒有當日節目，只有下面每天都有的活動。</p>`}
      ${street.length ? `<h5 class="ct-h5">街頭表演</h5>${table(street)}` : ""}
      ${daily.length ? `<h5 class="ct-h5">每天都有的活動</h5>${table(daily)}` : ""}
      ${outIsle.length ? `<details class="cp-off"><summary>不在威尼斯本島的活動（${outIsle.length}）：梅斯特雷等陸地區、麗都和其他離島</summary>${table(outIsle)}</details>` : ""}
      <h4>一天大致怎麼過</h4>
      <div class="ct-phases">${C.phases.map(p => `<section><b>${p.from}～${p.to === "24:00" ? "深夜" : p.to}｜${p.title}</b><ul>${p.points.map(x => `<li>${x}</li>`).join("")}</ul></section>`).join("")}</div>
      <h4>實用小知識</h4><ul>${C.tips.map(x => `<li>${x}</li>`).join("")}</ul>
      <p class="ct-links">${C.links.map(([t, u]) => `<a href="${u}" target="_blank" rel="noopener">${t} ↗</a>`).join("　")}</p></div>`;
  }
  tbl.addEventListener("click", e => {
    if (e.target === tbl || e.target.closest(".ct-x")) { tbl.hidden = true; return; }
    const p = e.target.closest(".cp-place"); if (p) { tbl.hidden = true; const s = byId(p.dataset.id); if (s) { map.panTo(s.ll); openSpot(s.id); } return; }
    const a = e.target.closest(".cp-add"); if (a) { planToggle(a.dataset.k, a.dataset.id); renderTable(); }
  });
  tbl.addEventListener("change", e => { if (e.target.classList.contains("ct-day")) { setSel(e.target.value, sel.min); renderTable(); } });
  pane.querySelector(".cp-table").addEventListener("click", () => { renderTable(); tbl.hidden = false; tbl.querySelector(".ct-x").focus(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !tbl.hidden) tbl.hidden = true; });

  /* ---- the place's own card: what happens here during the festival ---- */
  const _open = openSpot;
  openSpot = function (id) {
    _open.apply(this, arguments);
    { const sp = byId(id), dr0 = document.getElementById("drawer"); if (sp && sp.carn && dr0) { dr0.querySelectorAll(".cat").forEach(c => c.remove()); } }   // no 「全天無時限」 on carnival-only places
    const ev = C.events.filter(e => e.where.includes(id)); if (!ev.length) return;
    const dr = document.getElementById("drawer"); if (!dr || dr.querySelector(".d-carn")) return;
    const host = dr.querySelector('.rt-panel[data-panel="info"]');
    const box = document.createElement("div"); box.className = "d-carn";
    const by = new Map();   // same title: one line, the days with the same times together
    ev.slice().sort((a, b) => (b.star ? 1 : 0) - (a.star ? 1 : 0)).forEach(e => { const k = e.title; if (!by.has(k)) by.set(k, []); by.get(k).push(e); });
    const md = k => +k.slice(5, 7) + "/" + +k.slice(8);
    const dayTxt = e => !e.days || e.days.length === DAYS.length ? "每天" : (() => { const ix = e.days.map(d => DAYS.indexOf(d)), runs = []; ix.forEach(i => { const q = runs[runs.length - 1]; if (q && q[1] === i - 1) q[1] = i; else runs.push([i, i]); });
      return runs.map(([a, b]) => b - a > 1 ? md(DAYS[a]) + "～" + md(DAYS[b]) : DAYS.slice(a, b + 1).map(md).join("、")).join("、"); })();
    box.innerHTML = `<h4>2027 面具節（${dLabel(DAYS[0])}～${dLabel(DAYS[DAYS.length - 1])}）在這裡</h4><ul>${[...by.values()].map(es => { const e0 = es[0], same = es.every(x => x.note === e0.note);
      return `<li><b>${tags(e0)}${e0.title}</b>${es.map(e => `<span class="d-when">${dayTxt(e)}：${e.tba ? "時間未公布" : slotsTxt(e.slots)}</span>`).join("")}${same && e0.note ? `<small>${e0.note}</small>` : ""}</li>`; }).join("")}</ul><p class="cp-src">${C.srcNote}</p>`;
    if (host) host.prepend(box); else { const t = dr.querySelector(".rt-tabs"); t ? t.after(box) : dr.append(box); }
  };

  /* ---- on / off ---- */
  const _apply = applySup;
  applySup = function () {
    _apply();
    carnSpots.forEach(s => { s.g.classList.add("gone"); s.g.classList.remove("dim"); });   // only the places with something on the chosen day
    if (on && sel) C.events.filter(e => onDay(e, sel.day)).forEach(e => e.where.forEach(id => { const s = byId(id); if (s) { s.g.classList.remove("gone"); s.g.classList.remove("dim"); } }));
    layoutLabels();
  };
  let setOn = function (v) {
    on = v; window.CARN_ON = on; if (!v && mode) { mode = 0; syncMode(); }
    document.querySelectorAll(".carn-btn").forEach(b => b.setAttribute("aria-pressed", on));
    pane.hidden = !on; mapEl.classList.toggle("carn-on", on);
    if (window.applyVap) window.applyVap();   // the water-show boat stretch shows only in 面具節
    if (on) { followNow = true; const d = pickDefault(); setSel(d.day, d.min); } else paint("", 0);
    applySup();
  };
  /* 2027-01-01 she: the mask button has three steps, mostly for her phone on site: 1 = map only (a slim date + time bar stays),
     2 = programme open, 0 = off. Phone: 1 → 2 → off. Computer: 2 → 1 → off. ▾ / ▸ switches between 1 and 2. */
  let mode = 0; const small = () => innerWidth <= 640;
  const nextMode = () => mode === 0 ? (small() ? 1 : 2) : small() ? (mode === 1 ? 2 : 0) : (mode === 2 ? 1 : 0);
  const TIP = ["關閉面具節", "面具節：只看地圖", "面具節：展開節目"];
  function syncMode() {
    pane.classList.toggle("folded", mode === 1); foldBtn.textContent = mode === 1 ? "▸" : "▾";
    foldBtn.setAttribute("aria-expanded", mode === 2); foldBtn.setAttribute("aria-label", mode === 1 ? "展開節目" : "收起，只看地圖");
    const tip = mode === 0 ? "面具節" : TIP[nextMode()];
    document.querySelectorAll(".carn-btn").forEach(b => { b.dataset.tip = tip; b.dataset.mode = mode; b.setAttribute("aria-label", mode === 0 ? "2027 面具節：活動時間軸和活動表" : tip); });
  }
  function setMode(m) { const was = on; mode = m; syncMode(); if (!!m !== was) setOn(!!m); else { placeTags(); layoutLabels(); } }
  document.querySelectorAll(".carn-btn").forEach(b => b.addEventListener("click", () => setMode(nextMode())));
  document.addEventListener("visibilitychange", () => { if (!document.hidden && on && followNow) { const d = pickDefault(); if (d.live) setSel(d.day, d.min); } });   // phone woken up: back to the present moment
  /* 面具節 and 購物 both put a row on the map's top-left: one at a time */
  const _setOn = setOn;
  setOn = function (v) { if (v && window.SHOP_ON) document.querySelector(".shop-btn").click(); _setOn(v); };
  document.querySelectorAll(".shop-btn").forEach(b => b.addEventListener("click", () => { if (window.SHOP_ON && on) _setOn(false); }));
  /* 2026-12-06: City Walk's route chips also sit at the top-left: 面具節 and City Walk one at a time */
  const _setOn2 = setOn;
  setOn = function (v) { if (v && window.ROUTE_ON) document.querySelector(".icon-btn.route").click(); _setOn2(v); };
  document.querySelectorAll(".icon-btn.route").forEach(b => b.addEventListener("click", () => { if (window.ROUTE_ON && on) _setOn2(false); }));
  window.carnSet = (day, min) => setSel(day, min);   // tests
  if (qs.has("carn")) setMode(nextMode());   // a shared link can open straight into 面具節
  applySup();
})();

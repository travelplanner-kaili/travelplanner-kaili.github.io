
/* 讀 rome_art.md：作者直接在 GitHub 改這份檔案，網頁就會更新 */
function parseMD(src) {
  const secs = []; let cur = null, q = null;
  for (const raw of src.split(/\r?\n/)) {
    const s = raw.replace(/\s+$/, ""), t = s.trim();
    if (s.startsWith("## ")) { const i = s.lastIndexOf("@"); cur = { title: (i > 0 ? s.slice(3, i) : s.slice(3)).trim(), era: i > 0 ? s.slice(i + 1).trim() : "", qs: [] }; secs.push(cur); q = null; }
    else if (s.startsWith("### ") && /^### Q[\d-]+\s*\|/.test(s)) { const m = s.match(/^### (Q[\d-]+)\s*\|\s*(.*)$/); q = { id: m[1], q: m[2].trim(), s: "", b: [] }; cur.qs.push(q); }
    else if (!t) continue;
    else if (!cur) continue;
    else if (!q) (cur.intro = cur.intro || []).push(t);
    else if (s.startsWith("> ")) q.s = (q.s ? q.s + "\n" : "") + s.slice(2).trim();
    else if (t === "=== 深究") q.b.push(["deep", ""]);
    else if (/^!\[[^\]]*\]\(\S+/.test(t)) { const m = t.match(/^!\[([^\]]*)\]\((\S+)(?:\s+"([^"]*)")?\)/); const it = [m[1], m[2], m[3] || ""]; const l = q.b[q.b.length - 1]; if (l && l[0] === "imgs") l[1].push(it); else q.b.push(["imgs", [it]]); } // 圖片：![說明](網址 "作者／授權")，連續幾行排成一排
    else if (s.startsWith("|")) { const cells = t.replace(/^\||\|$/g, "").split("|").map(c => c.trim()); if (cells.every(c => /^[-: ]*$/.test(c))) continue; const l = q.b[q.b.length - 1]; if (l && l[0] === "tbl") l[1].push(cells); else q.b.push(["tbl", [cells]]); }
    else if (t === "---") { q.end = true; continue; }   // 一行 --- 之後的一般段落放到框框外面的下方
    else if (s.startsWith("#### ")) q.b.push(["h", s.slice(5).trim()]);
    else if (s.startsWith("### ")) q.b.push(["h", s.slice(4).trim()]);
    else if (s.startsWith(":: ")) { const l = q.b[q.b.length - 1]; if (l && l[0] === "box") l[1].push(s.slice(3).trim()); else q.b.push(["box", [s.slice(3).trim()]]); }
    else if (s.startsWith("* ")) q.b.push(["sub", s.slice(2).trim()]);
    else if (s.startsWith("- ")) q.b.push(["li", s.slice(2).trim()]);
    else if (/^\d+\.\s/.test(s)) q.b.push(["ol", s.replace(/^\d+\.\s/, "")]);
    else if (q.end) (q.after = q.after || []).push(t);
    else q.b.push(["p", t]);
  }
  return secs;
}
(async () => {
let SECS_ALL = SECS_EMBED;
try { const r = await fetch("rome_art.md", { cache: "no-cache" }); if (r.ok) { const p = parseMD(await r.text()); if (p.some(x => x.qs.length)) SECS_ALL = p; const lm = r.headers.get("last-modified"); if (lm) { const d = new Date(lm); window.__upd = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")} ${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`; } } } catch (e) {}

const MAP_URL = "https://travelplanner-kaili.github.io/rome/";
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const ERA = Object.fromEntries(ERAS.map(e => [e.id, e]));
const cvar = e => e ? `var(--${e})` : "var(--ink2)";

/* ---------- questions ---------- */
const INTRO = SECS_ALL.find(x => x.era === "intro");
const PRE = SECS_ALL.find(x => x.era === "pre");
if (PRE) PRE.era = "";
const SECS = SECS_ALL.filter(x => x.era !== "intro" && x !== PRE);
const QA = (PRE ? [PRE] : []).concat(SECS).flatMap(s => s.qs.map(q => Object.assign(q, { era: s.era, sec: s })));
const Q = Object.fromEntries(QA.map(q => [q.id, q]));
const parentOf = id => { const p = id.replace(/-\d+$/, ""); return p !== id && Q[p] ? p : null; };
const kids = {}; QA.forEach(q => { const p = parentOf(q.id); if (p) (kids[p] = kids[p] || []).push(q.id); });

/* ---------- place names → links ---------- */
const AL = [...ALIASES].sort((a, b) => b[0].length - a[0].length);
const alRe = new RegExp(AL.map(a => a[0].replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|"), "g");
const alMap = Object.fromEntries(AL);
const mentions = {};
QA.forEach(q => { const all = q.q + q.s + q.b.map(x => [].concat(x[1]).join("")).join(""); all.replace(alRe, m => { const id = alMap[m]; if (id[0] !== "@") (mentions[id] = mentions[id] || new Set()).add(q.id); return m; }); });
const linkify = s => s.replace(alRe, m => { const id = alMap[m]; return id[0] === "@" ? `<button class="sp g" data-g="${esc(id.slice(1))}">${m}</button>` : `<button class="sp" data-s="${id}">${m}</button>`; });
const rich = s => linkify(esc(s)).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
  .replace(/《([^《》]{1,60})》/g, '<cite>《$1》</cite>')                       // 作品名：明體＋時代色
  .replace(/（([A-Za-z][A-Za-z0-9 .,'’&-]*[A-Za-z0-9.])/g, '（<i class="en">$1</i>');     // 括號裡的外文：西文斜體
const richLi = s => rich(s).replace(/^<b>(.+?)[：:]\s*<\/b>\s*/, '<b class="lab">$1</b>'); // 條列開頭的粗體小標獨立成一行
function body(b) {
  let h = "", list = null, deep = false;
  const close = () => { if (list) { h += `</${list}>`; list = null; } };
  b.forEach(([t, x]) => {
    if (t === "deep") { if (list) { h += `</${list}>`; list = null; } h += `<details class="deep"><summary>深究</summary>`; deep = true; return; }
    if (t === "sub") { if (list) { h = h.replace(/<\/li>$/, "") + `<div class="subli">${rich(x)}</div></li>`; } else h += `<div class="subli">${rich(x)}</div>`; return; }
    if (t === "li" || t === "ol") { const tag = t === "li" ? "ul" : "ol"; if (list !== tag) { close(); h += `<${tag}>`; list = tag; } h += `<li>${richLi(x)}</li>`; return; }
    close();
    close();
    if (t === "imgs") { h += `<div class="imgs">${x.map(([c, u, cr]) => `<figure><img loading="lazy" src="${esc(u)}" alt="${esc(c.replace(/\*/g, ""))}"><figcaption>${rich(c)}${cr ? `<small>${esc(cr)}</small>` : ""}</figcaption></figure>`).join("")}</div>`; return; }
    if (t === "box") { h += `<div class="flowbox">${x.map(l => `<div>${rich(l)}</div>`).join("")}</div>`; return; }
    if (t === "tbl") { const [hd, ...rows] = x; const ec = hd.map(c => { const e = ERAS.find(e => c.replace(/\*/g, "").startsWith(e.name)); return e ? ` class="era" style="--c:${cvar(e.id)}"` : ""; }); h += `<div class="tbl"><table><thead><tr>${hd.map((c, i) => `<th${ec[i]}>${rich(c)}</th>`).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((c, i) => `<td${ec[i]} data-h="${esc(hd[i] || "")}">${rich(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`; return; }
    h += t === "h" ? (x.startsWith("↳") ? `<h4 class="fq"><span>接著問</span>${rich(x.slice(1).trim())}</h4>` : `<h4>${rich(x)}</h4>`) : `<p>${rich(x)}</p>`;
  });
  close(); if (deep) h += "</details>"; return h;
}
const qChip = (id, withTitle) => Q[id] ? `<button class="qc" data-q="${id}" style="color:${cvar(Q[id].era)}">${id}${withTitle ? `<small>${esc(Q[id].q)}</small>` : ""}</button>` : "";
const spotEras = id => (SPOTINFO[id] || [""])[0].split(" ").filter(Boolean);
const spotChip = id => SPOTS[id] ? `<button class="chip" data-s="${id}" style="--c:${cvar(spotEras(id)[0])}"><span class="d"></span>${esc(SPOTS[id].n)}</button>` : "";

/* ---------- 問答：左邊目錄、右邊一次一段 ---------- */
const FROM = {};
const depth = id => id.split("-").length - 1;
let curSec = 0;
const SHORT = ["一 羅馬這座城市","二 古羅馬","三 中世紀","四 文藝復興起源","五 文藝復興在羅馬","六 轉向巴洛克","七 巴洛克在羅馬","八 巴洛克傳出","九 之後","十 總結"];
function card(id) {
  const q = Q[id], p = FROM[id] || parentOf(id);
  return `<article class="qi${p ? " sub" : ""}" id="qi-${id}" data-id="${id}" style="--c:${cvar(q.era)}">
    <div class="qt"><span class="id">${id}</span><h3>${esc(q.q)}</h3></div>
    <p class="sa">${rich(q.s).replace(/\n/g, "<br>")}</p><div class="qb">${body(q.b)}</div></article>${q.after ? `<div class="after">${q.after.map(x => `<p>${rich(x)}</p>`).join("")}</div>` : ""}`;
}
const secTitle = s => { const [a, b] = s.title.split("｜"); return b ? `<em>${esc(a)}</em>${esc(b)}` : esc(a); };
function buildOutline(el) {
  el.innerHTML = SECS.map((s, i) => `<div class="ol-grp" data-g="${i}" style="--c:${cvar(s.era)}"><button class="ol-sec" data-sec="${i}">${esc(s.title)}</button>${s.qs.map(q => `<button class="ol-q" data-oq="${q.id}" style="--dp:${depth(q.id)}"><i>${q.id}</i>${esc(q.q)}</button>`).join("")}</div>`).join("");
}
function showSec(i, qid) {
  curSec = i; const s = SECS[i];
  const prev = SECS[i - 1], next = SECS[i + 1];
  $("#pane").innerHTML = ""   // 前言框框 2026-12-10 她要求拿掉（文字還留在 rome_art.md 的 @intro）

    + `<h2 class="sech" style="--c:${cvar(s.era)}">${secTitle(s)}</h2><p class="secnote">共 ${s.qs.length} 題</p>`
    + s.qs.map(q => card(q.id)).join("")
    + `<div class="pn">${prev ? `<button data-sec="${i - 1}"><small>← 上一段</small>${esc(prev.title)}</button>` : "<span></span>"}${next ? `<button class="nx" data-sec="${i + 1}"><small>下一段 →</small>${esc(next.title)}</button>` : "<span></span>"}</div>`;
  $$(".ol-grp").forEach(g => g.classList.toggle("cur", +g.dataset.g === i));
  $$("#secs button").forEach(b => b.classList.toggle("on", +b.dataset.sec === i));
  const chip = $(`#secs button[data-sec="${i}"]`); if (chip) chip.scrollIntoView({ inline: "center", block: "nearest" });
  if (qid) { const el = $("#qi-" + qid); if (el) el.scrollIntoView({ block: "start" }); } else window.scrollTo(0, 0);
  watch();
  try { localStorage.setItem("art-rome-sec", i); } catch (e) {}
}
let io;
function watch() {
  if (io) io.disconnect();
  io = new IntersectionObserver(es => {
    const vis = $$("#pane .qi").filter(el => { const r = el.getBoundingClientRect(); return r.top < innerHeight * .45 && r.bottom > 130; });
    const el = vis[0]; if (!el) return;
    $$("#outline .ol-q").forEach(b => b.classList.toggle("on", b.dataset.oq === el.dataset.id));
    const ob = $(`#outline .ol-q[data-oq="${el.dataset.id}"]`); if (ob) { const sd = $("#side"), r = ob.getBoundingClientRect(), rs = sd.getBoundingClientRect(); if (r.top < rs.top + 40 || r.bottom > rs.bottom - 20) sd.scrollTop += r.top - rs.top - rs.height / 3; }
  }, { rootMargin: "-120px 0px -50% 0px", threshold: [0, .01] });
  $$("#pane .qi").forEach(el => io.observe(el));
}
function buildQA() {
  buildOutline($("#outline"));
  $("#secs").innerHTML = SECS.map((s, i) => `<button data-sec="${i}" style="--c:${cvar(s.era)}">${SHORT[i] || esc(s.title)}</button>`).join("");
  let i0 = 0; try { i0 = +(localStorage.getItem("art-rome-sec") || 0); } catch (e) {}
  showSec(Math.min(i0, SECS.length - 1));
}
function search(v) {
  v = v.trim(); if (!v) return showSec(curSec);
  const lv = v.toLowerCase();
  const hits = QA.filter(q => (q.id + q.q + q.s + q.b.map(x => [].concat(x[1]).join("")).join("")).toLowerCase().includes(lv));
  $("#pane").innerHTML = `<h2 class="sech" style="--c:var(--ink)">搜尋「${esc(v)}」</h2><p class="hitinfo">找到 ${hits.length} 題。清空搜尋框回到原本的段落。</p>` + hits.map(q => card(q.id)).join("");
  const re = new RegExp(v.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi");
  $$("#pane .qi :is(p,li,h4,h3)").forEach(p => {
    const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT); const ns = []; while (w.nextNode()) ns.push(w.currentNode);
    ns.forEach(n => { re.lastIndex = 0; if (!re.test(n.data)) return; re.lastIndex = 0; const s = document.createElement("span"); s.innerHTML = esc(n.data).replace(re, m => `<mark class="hit">${m}</mark>`); n.replaceWith(...s.childNodes); });
  });
  window.scrollTo(0, 0);
}

/* ---------- 脈絡圖 ---------- */
function buildFlow() {
  if (PRE && $("#pretitle")) $("#pretitle").textContent = PRE.title;
  if (PRE) $("#preqa").innerHTML = PRE.qs.map(q => card(q.id).replace('<div class="qb">', '<button class="fold" aria-expanded="false">看詳答 ▾</button><div class="qb">')).join("");
  const head = e => `<div class="eh" style="background:${cvar(e.id)}"><b>${e.n}. ${e.name}</b>${e.sub ? `<small>（${e.sub}）</small>` : ""}<small>${e.yr}</small></div>`;
  const sp = ([id, lab]) => id[0] === "@" ? `<button class="chip" data-g="${esc(id.slice(1))}" style="--c:${cvar("aft")}"><span class="d"></span>${esc(lab || id.slice(1))}</button>`
    : SPOTS[id] ? `<button class="chip" data-s="${id}" style="--c:${cvar(spotEras(id)[0])}"><span class="d"></span>${esc(lab || SPOTS[id].n)}</button>` : "";
  const rows = [
    ["羅馬的城市身分", e => `<div class="role">${esc(e.role)}</div>`],
    ["怎麼變過來<small>政經轉折＋技術突破</small>", e => `<div class="hg" style="--c:${cvar(e.id)}"><div class="ht">【${e.hinge.title}】</div>${rich(e.hinge.text)}<div style="margin-top:6px">${e.hinge.q.map(x => `<button class="qc" data-q="${x}" style="color:${cvar(Q[x] ? Q[x].era : e.id)}">👉 詳見 ${x}</button>`).join("")}</div></div>`],
    ["誰出錢・為何而做", e => `<div class="pay"><b>${esc(e.pay)}</b>${esc(e.why)}</div>`],
    ["風格關鍵字", e => `<div class="tags" style="--c:${cvar(e.id)}">${e.look.map(x => `<span>${x}</span>`).join("")}</div>`],
    ["現場一眼辨識密碼", e => `<div class="cue">${rich(e.cue)}</div>`],
    ["代表藝術家", e => `<div>${rich(e.who)}</div>`],
    ["羅馬去哪看", e => `<div class="chips">${e.spots.map(sp).join("")}</div>`],
  ];
  let h = `<div class="rl corner">檢索維度</div>` + ERAS.map(head).join("");
  rows.forEach(([lab, f]) => { h += `<div class="rl">${lab}</div>` + ERAS.map(f).join(""); });
  if ($("#mx")) $("#mx").innerHTML = h;
  if ($("#stk")) $("#stk").innerHTML = ERAS.map((e, i) => (i ? `<div class="hinge" style="--c:${cvar(e.id)}">${rows[1][1](e).replace('class="hg"', 'class="hg0"')}</div><div class="gap"></div>` : "")
    + `<div class="ec">${head(e)}${rows.filter((r, k) => k !== 1 || i === 0).map(([lab, f]) => `<div class="row"><i>${lab.replace(/<small>.*<\/small>/, "")}</i>${f(e)}</div>`).join("")}</div><div class="gap"></div>`).join("");
}

/* ---------- 景點對照 ---------- */
let drawn = false, efOn = new Set(ERAS.map(e => e.id));
function buildSpots() {
  $("#efilt").innerHTML = ERAS.map(e => `<button data-e="${e.id}" aria-pressed="true" style="--c:${cvar(e.id)}">${e.name}</button>`).join("");
  $("#layers").innerHTML = ERAS.map(e => {
    const list = Object.keys(SPOTINFO).filter(id => spotEras(id).includes(e.id));
    return `<div class="layer" data-e="${e.id}" style="--c:${cvar(e.id)}"><h3>${e.name}<small>${e.yr}</small></h3>${list.map(id => `<div class="sc" data-s="${id}" style="--c:${cvar(spotEras(id)[0])}"><span class="d"></span><div><b>${esc(SPOTS[id].n)}</b><small>${linkify(esc(SPOTINFO[id][1]))}</small></div></div>`).join("")}</div>`;
  }).join("");
  $("#walks").innerHTML = WALKS.map(w => `<div class="walk" style="--c:${cvar(w.era)}"><b>${w.name}</b><ol>${w.stops.map(s => `<li><button class="sp" data-s="${s}">${esc(SPOTS[s].n)}</button></li>`).join("")}</ol></div>`).join("");
  $("#r52").innerHTML = ROUTE.map(s => `<li><button class="sp" data-s="${s}">${esc(SPOTS[s].n)}</button></li>`).join("");
  $$("#efilt button").forEach(b => b.addEventListener("click", () => {
    const e = b.dataset.e;
    if (efOn.size === ERAS.length) efOn = new Set([e]); else if (efOn.has(e) && efOn.size > 1) efOn.delete(e); else efOn.add(e);
    $$("#efilt button").forEach(x => x.setAttribute("aria-pressed", efOn.has(x.dataset.e)));
    $$("#layers .layer").forEach(l => l.hidden = !efOn.has(l.dataset.e));
    dimDots();
  }));
}
const dimDots = () => $$("#mini .dot").forEach(d => d.classList.toggle("dim", !d.dataset.e.split(" ").some(x => efOn.has(x))));
const TIBER = [[41.923, 12.466801], [41.918, 12.468999], [41.914, 12.470499], [41.910001, 12.4724], [41.906501, 12.4741], [41.904001, 12.472801], [41.9024, 12.470499], [41.901599, 12.466801], [41.900501, 12.464801], [41.8985, 12.463399], [41.8955, 12.465701], [41.8925, 12.470499], [41.8913, 12.473999], [41.890499, 12.476999], [41.8893, 12.479301], [41.8862, 12.4795], [41.883, 12.477801], [41.8805, 12.474201], [41.877999, 12.4718], [41.876, 12.47], [41.8735, 12.468999]]; // 台伯河：跟羅馬地圖用同一條線
function drawMini() {
  const all = [...new Set(Object.keys(SPOTINFO).concat(WALKS.flatMap(w => w.stops)))].filter(id => SPOTS[id]);
  const pts = all.concat("hotel").map(id => SPOTS[id]);
  const la0 = Math.min(...pts.map(p => p.lat)) - .0025, la1 = Math.max(...pts.map(p => p.lat)) + .0025;
  const lo0 = Math.min(...pts.map(p => p.lon)) - .006, lo1 = Math.max(...pts.map(p => p.lon)) + .006;
  // 2026-12-10 改用網路麥卡托投影，底下墊 OpenStreetMap 圖磚（跟羅馬地圖同一種底圖），再畫台伯河
  const z = Math.round(Math.log2(5.5 * 360 / (lo1 - lo0)));
  const mx = lon => (lon + 180) / 360 * 256 * 2 ** z, my = lat => { const r = lat * Math.PI / 180; return (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * 256 * 2 ** z; };
  const X0 = mx(lo0), Y0 = my(la1), W = 600, sx = W / (mx(lo1) - X0), H = (my(la0) - Y0) * sx;
  $("#mini").setAttribute("viewBox", `0 0 ${W} ${H.toFixed(0)}`);
  const P = s => [(mx(s.lon) - X0) * sx, (my(s.lat) - Y0) * sx];
  let g = `<g class="tiles">`;
  for (let tx = Math.floor(X0 / 256); tx * 256 < mx(lo1); tx++) for (let ty = Math.floor(Y0 / 256); ty * 256 < my(la0); ty++)
    g += `<image href="https://tile.openstreetmap.org/${z}/${tx}/${ty}.png" x="${((tx * 256 - X0) * sx).toFixed(2)}" y="${((ty * 256 - Y0) * sx).toFixed(2)}" width="${(256 * sx + .6).toFixed(2)}" height="${(256 * sx + .6).toFixed(2)}" preserveAspectRatio="none"/>`;
  g += `</g><path class="tiber" d="M${TIBER.map(([a, o]) => P({ lat: a, lon: o }).map(v => v.toFixed(1)).join(",")).join(" L")}"/>`;
  all.forEach(id => {
    const [x, y] = P(SPOTS[id]); const es = spotEras(id); const main = SPOTINFO[id];
    const ring = es.length > 1 ? `<circle r="10" fill="none" stroke="${cvar(es[1])}" stroke-width="2.5"/>` : "";
    g += `<g class="dot" data-s="${id}" data-e="${es.join(" ") || "x"}" transform="translate(${x.toFixed(1)},${y.toFixed(1)})">${ring}<circle r="${main ? 6.5 : 4.5}" fill="${main ? cvar(es[0]) : "var(--mute)"}" stroke="var(--card)" stroke-width="1.5"/>${main ? `<text>${esc(SPOTS[id].n)}</text>` : ""}<circle r="16" fill="transparent"/></g>`;
  });
  const [hx, hy] = P(SPOTS.hotel);
  g += `<g transform="translate(${hx},${hy})"><rect x="-6" y="-6" width="12" height="12" fill="var(--ink)" stroke="var(--card)" stroke-width="1.5"/></g>`;
  $("#mini").innerHTML = g;
  const vb = $("#mini").viewBox.baseVal, ob = [];
  $$("#mini g").forEach(gr => { if (!gr.transform.baseVal.length) return; const m = gr.transform.baseVal[0].matrix; ob.push([m.e - 7, m.f - 7, m.e + 7, m.f + 7]); });
  const hit = r => r[0] < 2 || r[2] > vb.width - 2 || r[1] < 2 || r[3] > vb.height - 2 || ob.some(o => r[0] < o[2] && r[2] > o[0] && r[1] < o[3] && r[3] > o[1]);
  $$("#mini .dot text").forEach(t => {
    const b = t.getBBox(), m = t.parentNode.transform.baseVal[0].matrix, w = b.width, h = b.height;
    const opts = [[10, 4, "start"], [-10, 4, "end"], [-w / 2, -10, "start"], [-w / 2, 17, "start"], [10, -8, "start"], [10, 16, "start"], [-10, -8, "end"], [-10, 16, "end"]];
    for (const [dx, dy, an] of opts) {
      const x0 = an === "end" ? m.e + dx - w : m.e + dx, r = [x0, m.f + dy - h * .78, x0 + w, m.f + dy + h * .22];
      if (!hit(r)) { t.setAttribute("x", dx); t.setAttribute("y", dy); t.setAttribute("text-anchor", an); ob.push(r); return; }
    }
    t.remove();
  });
  dimDots();
}

/* ---------- drawer ---------- */
const dr = $("#dr"), scrim = $("#scrim");
function openDrawer(html) { dr.innerHTML = `<button class="x" aria-label="關閉">×</button>` + html; dr.classList.add("on"); scrim.classList.add("on"); dr.scrollTop = 0; }
function closeDrawer() { dr.classList.remove("on"); scrim.classList.remove("on"); }
function showQ(id) {
  const q = Q[id]; if (!q) return;
  const p = parentOf(id), k = kids[id] || [];
  openDrawer(`<div style="--c:${cvar(q.era)}"><div class="eyebrow">${esc(q.sec.title)}　${id}</div><h2>${esc(q.q)}</h2><p class="sub">${rich(q.s).replace(/\n/g, "<br>")}</p><div class="qb">${body(q.b)}</div>
    ${p ? `<div class="more"><b>上一題</b>${qChip(p, true)}</div>` : ""}
    ${k.length ? `<div class="more"><b>接著問</b>${k.map(x => qChip(x, true)).join("")}</div>` : ""}
    <div class="btns" style="margin-top:16px"><button class="btn" data-goto="${id}">在問答裡看</button></div></div>`);
}
function showSpot(id) {
  const s = SPOTS[id]; if (!s) return; const info = SPOTINFO[id], es = spotEras(id);
  const qs = [...new Set([...(mentions[id] || []), ...(info ? info[2].split(" ").filter(Boolean) : [])])].filter(x => Q[x]).sort((a, b) => QA.indexOf(Q[a]) - QA.indexOf(Q[b]));
  const walks = WALKS.filter(w => w.stops.includes(id));
  openDrawer(`<div class="eyebrow" style="--c:${cvar(es[0])}">${es.map(e => ERA[e].name).join("・") || "羅馬地圖上的景點"}</div><h2>${esc(s.n)}</h2><div style="color:var(--mute);font-size:14px">${esc(s.l)}</div>
    ${info ? `<p class="sub" style="margin-top:10px">${linkify(esc(info[1]))}</p>` : ""}
    <div class="btns"><a class="btn pri" href="${MAP_URL}#spot=${id}" target="_blank" rel="noopener">在我的羅馬地圖打開 ↗</a><a class="btn" href="https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(s.l.includes("Roma") ? s.l : s.l + ", Roma")}" target="_blank" rel="noopener">Google 地圖 ↗</a></div>
    ${walks.length ? `<p style="font-size:15px"><b>地圖上的 City Walk：</b>${walks.map(w => w.name).join("、")}</p>` : ""}
    ${qs.length ? `<div class="more"><b>相關問答</b>${qs.map(x => qChip(x, true)).join("")}</div>` : ""}`);
}
const gUrl = q => `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(q)}`;
const spotG = id => { const s = SPOTS[id]; return s ? gUrl(s.l.includes("Roma") ? s.l : s.l + ", Roma") : ""; };
function showG(name) {
  openDrawer(`<div class="eyebrow">羅馬地圖上還沒有這個點</div><h2>${esc(name)}</h2><div class="btns"><a class="btn pri" href="https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(name + ", Roma")}" target="_blank" rel="noopener">Google 地圖 ↗</a></div>`);
}
function setView(v, keep) {
  $$("nav button").forEach(b => b.setAttribute("aria-selected", b.dataset.v === v));
  $$("section.view").forEach(s => s.classList.toggle("on", s.id === "v-" + v));
  if (!keep) window.scrollTo(0, 0);
  if (v === "spots" && !drawn) { drawMini(); drawn = true; }
  try { localStorage.setItem("art-rome-view2", v); } catch (e) {}
}
function gotoQ(id) {
  closeDrawer();
  if (Q[id].sec === PRE) { setView("flow", true); $("#qi-" + id).scrollIntoView({ block: "start" }); return; }
  setView("qa", true); $("#q").value = "";
  showSec(SECS.indexOf(Q[id].sec), id);
}
document.addEventListener("click", ev => {
  const f = ev.target.closest(".fold, #preqa .qt");
  if (f) { const qi = f.closest(".qi"), on = qi.classList.toggle("open"); const b = qi.querySelector(".fold"); b.setAttribute("aria-expanded", on); b.textContent = on ? "收起 ▴" : "看詳答 ▾"; return; }
  const t = ev.target.closest("[data-q],[data-s],[data-g],[data-goto],[data-sec],[data-oq],.x,#tocbtn");
  if (!t) return;
  if (t.classList.contains("x")) return closeDrawer();
  if (t.id === "tocbtn") { openDrawer(`<h2>目錄</h2><div id="outline2"></div>`); buildOutline($("#outline2")); return; }
  if (t.dataset.sec) { closeDrawer(); $("#q").value = ""; showSec(+t.dataset.sec); return; }
  if (t.dataset.oq) { closeDrawer(); $("#q").value = ""; const q = Q[t.dataset.oq]; showSec(SECS.indexOf(q.sec), q.id); return; }
  if (t.dataset.goto) return gotoQ(t.dataset.goto);
  ev.stopPropagation();
  if (t.dataset.q) showQ(t.dataset.q); else if (t.dataset.s) window.open(spotG(t.dataset.s), "_blank", "noopener"); else if (t.dataset.g) window.open(gUrl(t.dataset.g + ", Roma"), "_blank", "noopener"); // 2026-12-10 她要：景點一律直接開 Google 地圖，不跳選單
}, true);
scrim.addEventListener("click", closeDrawer);
document.addEventListener("keydown", e => { if (e.key === "Escape") closeDrawer(); });
$$("nav button").forEach(b => b.addEventListener("click", () => setView(b.dataset.v)));
let tm; $("#q").addEventListener("input", e => { clearTimeout(tm); tm = setTimeout(() => search(e.target.value), 200); });

buildQA(); buildFlow(); buildSpots();
const u = document.getElementById("upd"); if (u) u.textContent = window.__upd || BUILT;
try { const v = localStorage.getItem("art-rome-view2"); if (v && v !== "flow") setView(v); } catch (e) {}
})();

/* ---- 頁面有更新：跟地圖一樣，回到頁面時（或每 30 分鐘）檢查 rome_art.md 和 index.html 有沒有改過；有就提示一鍵更新 ---- */
(() => {
  if (location.protocol !== "https:") return;
  // GitHub Pages 每次部署都會換掉所有檔案的 ETag，所以比內容：rome_art.md 的文字＋ version.json 的建置時間
  const get = (f, j) => fetch(f + "?t=" + Date.now(), { cache: "no-store" }).then(r => r.ok ? (j ? r.json().then(v => v.built || "") : r.text()) : "").catch(() => "");
  const sig = () => Promise.all([get("rome_art.md"), get("version.json", 1)]).then(([m, v]) => m && v ? v + "|" + m : "");
  let base = null, shown = false;
  sig().then(s => { base = s; });
  const check = () => { if (shown || document.hidden || !base) return;
    sig().then(s => {
      if (!s || s === base || shown) return; shown = true;
      const bar = document.createElement("div"); bar.className = "upd-bar"; bar.setAttribute("role", "status");
      bar.innerHTML = '<span>內容有更新</span><button type="button" class="upd-go">更新</button><button type="button" class="upd-x" aria-label="先不要">×</button>';
      bar.querySelector(".upd-go").addEventListener("click", () => location.replace(location.pathname + "?v=" + Date.now() + location.hash));
      bar.querySelector(".upd-x").addEventListener("click", () => bar.remove());
      document.body.append(bar);
    }); };
  document.addEventListener("visibilitychange", check); setInterval(check, 30 * 60 * 1000); setTimeout(check, 60 * 1000);
})();

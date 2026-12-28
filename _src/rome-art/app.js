
/* 讀 rome_art.md：作者直接在 GitHub 改這份檔案，網頁就會更新 */
function parseMD(src) {
  src = src.replace(/<!--[\s\S]*?-->/g, "");  // 編輯註解不顯示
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
// 2026-12-10 她說頁面超慢：實測 GitHub 有時要 20 秒才回 rome_art.md，整頁就卡著不出來。最多等 2.5 秒，等不到就先用網頁裡內嵌的版本（建置時的內容），有新內容時右上角的「內容有更新」會提示。
try { const ac = new AbortController(), to = setTimeout(() => ac.abort(), 2500); const r = await fetch("rome_art.md", { cache: "no-cache", signal: ac.signal }); if (r.ok) { const tx = await r.text(); clearTimeout(to); const p = parseMD(tx); if (p.some(x => x.qs.length)) SECS_ALL = p; const lm = r.headers.get("last-modified"); if (lm) { const d = new Date(lm); window.__upd = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")} ${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`; } } } catch (e) {}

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
    if (t === "imgs") { h += `<div class="imgs${x.every(([, u]) => /\.svg/i.test(u)) ? "" : " art"}">${x.map(([c, u, cr]) => `<figure><img loading="lazy" src="${esc(u)}" alt="${esc(c.replace(/\*/g, ""))}"><figcaption>${rich(c)}${cr ? `<small>${esc(cr)}</small>` : ""}</figcaption></figure>`).join("")}</div>`; return; }
    if (t === "box") { h += `<div class="flowbox">${x.map(l => `<div>${rich(l)}</div>`).join("")}</div>`; return; }
    if (t === "tbl") { const [hd, ...rows] = x; const ec = hd.map(c => { const e = ERAS.find(e => c.replace(/\*/g, "").startsWith(e.name)); return e ? ` class="era" style="--c:${cvar(e.id)}"` : ""; }); h += `<div class="tbl${ec.slice(1).some(Boolean) && ec[1] ? " hasEt" : ""}">${ec[1] ? `<div class="etabs">${hd.slice(1).map((c, i) => `<button data-et="${i}"${ec[i + 1]}${i === 0 ? ' aria-pressed="true"' : ""}>${esc(c.replace(/\*/g, "").split("（")[0])}</button>`).join("")}</div>${hd.slice(1).map((c, i) => `<div class="epanel"${ec[i + 1]}${i ? " hidden" : ""}><div class="ehd">${rich(c)}</div>${rows.map(r => `<div class="erow"><h5>${rich(r[0])}</h5><p>${rich(r[i + 1] || "")}</p></div>`).join("")}</div>`).join("")}` : ""}<table><thead><tr>${hd.map((c, i) => `<th${ec[i]}>${rich(c)}</th>`).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((c, i) => `<td${ec[i]} data-h="${esc(hd[i] || "")}">${rich(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`; return; }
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
/* 2026-12-10 她說目錄一堆字看不到重點：題目不改字，只把「真正的問句」（最後一個逗號／句號之後）加粗，前面的鋪陳變淡 */
const olTitle = q => { const m = q.match(/^(.*[，。：])([^，。：]+[？?].*)$/); return m && m[1].length > 3 ? `<span class="ol-ctx">${esc(m[1])}</span><b>${esc(m[2])}</b>` : `<b>${esc(q)}</b>`; };
function buildOutline(el) {
  el.innerHTML = SECS.map((s, i) => `<div class="ol-grp" data-g="${i}" style="--c:${cvar(s.era)}"><button class="ol-sec" data-sec="${i}">${esc(s.title)}</button>${s.qs.map(q => { const d = depth(q.id), n = s.qs.filter(x => x.id.startsWith(q.id + "-") && depth(x.id) === d + 1).length;
    return `<button class="ol-q${d >= 2 ? " d2" : ""}" data-oq="${q.id}" style="--dp:${Math.min(d, 2)}"><i>${q.id}</i>${olTitle(q.q)}${d === 1 && n ? `<em class="ol-n">＋${n} 題延伸</em>` : ""}</button>`; }).join("")}</div>`).join("");
}
function showSec(i, qid) {
  curSec = i; const s = SECS[i];
  const prev = SECS[i - 1], next = SECS[i + 1];
  $("#pane").innerHTML = ""   // 舊前言框框已移除；2026-12-11 起前言改為 序 裡的「閱讀前言」

    + `<h2 class="sech" style="--c:${cvar(s.era)}">${secTitle(s)}</h2><p class="secnote">共 ${s.qs.length} 題</p>`
    + `<details class="secidx" style="--c:${cvar(s.era)}"><summary>本段 ${s.qs.length} 題<span>目錄</span></summary><div>${s.qs.map(q => `<button data-oq="${q.id}" style="--dp:${Math.min(depth(q.id), 2)}"><i>${q.id}</i><span>${olTitle(q.q)}</span></button>`).join("")}</div></details>`
    + s.qs.map(q => card(q.id)).join("")
    + `<div class="pn">${prev ? `<button data-sec="${i - 1}"><small>← 上一段</small>${esc(prev.title)}</button>` : "<span></span>"}${next ? `<button class="nx" data-sec="${i + 1}"><small>下一段 →</small>${esc(next.title)}</button>` : "<span></span>"}</div>`;
  $$(".ol-grp").forEach(g => g.classList.toggle("cur", +g.dataset.g === i));
  $$("#secs button").forEach(b => b.classList.toggle("on", +b.dataset.sec === i));
  if (s.era) document.body.style.setProperty("--ec", cvar(s.era)); else document.body.style.removeProperty("--ec");   // 2026-12-12 她要：手機上方選單底色跟著時代變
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
    const fam = el.dataset.id.split("-").slice(0, 2).join("-");   // 延伸題（Q1-2-x）平常收起，讀到那一組才打開
    $$("#outline .ol-q.d2").forEach(b => b.classList.toggle("open", b.dataset.oq.startsWith(fam + "-")));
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
  if (PRE && $("#preintro")) $("#preintro").innerHTML = (PRE.intro || []).map(t => t.startsWith("#### ") ? `<h3>${esc(t.slice(5))}</h3>` : `<p>${rich(t)}</p>`).join(""), $("#preintro").hidden = !(PRE.intro || []).length;  // 2026-12-11 她的「閱讀前言」，放在 Q0 前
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
/* 2026-12-10 她改：文字景點列表全刪，只留地圖。地圖改成 Leaflet（跟羅馬地圖同一種底圖），右下角放大／縮小／GPS；
   上面一排時代按鈕＋路線按鈕（大師 City Walk、Q10-1），按路線只顯示那條路上的景點。
   點地圖上的景點 → 打開抽屜，內容直接讀羅馬地圖（../rome/index.html 裡的 SPOTS），所以兩邊永遠同步。 */
let drawn = false, efOn = new Set(ERAS.map(e => e.id)), walkOn = null, LM = null, wLine = null, gpsL = null;
const mk = {};
const RTS = WALKS.concat([{ id: "q10-1", name: "四位大師一次看（Q10-1）", era: "ren", stops: ROUTE }]);
const rc = v => v.startsWith("var(") ? getComputedStyle($("#mini") || document.documentElement).getPropertyValue(v.slice(4, -1)).trim() : v;
function buildSpots() {
  $("#efilt").innerHTML = ERAS.map(e => `<button data-e="${e.id}" aria-pressed="true" style="--c:${cvar(e.id)}">${e.name}</button>`).join("")
    + `<span class="ef-sep">路線</span>` + RTS.map(w => `<button data-w="${w.id}" aria-pressed="false" style="--c:${cvar(w.era)}">${esc(w.name)}</button>`).join("");
  $$("#efilt button[data-e]").forEach(b => b.addEventListener("click", () => {
    const e = b.dataset.e; walkOn = null;
    if (efOn.size === ERAS.length) efOn = new Set([e]); else if (efOn.has(e) && efOn.size > 1) efOn.delete(e); else efOn.add(e);
    paintFilt(); dimDots(true);
  }));
  $$("#efilt button[data-w]").forEach(b => b.addEventListener("click", () => {
    const w = RTS.find(x => x.id === b.dataset.w); walkOn = walkOn === w ? null : w;
    paintFilt(); dimDots(true);
  }));
}
function paintFilt() {
  $$("#efilt button[data-e]").forEach(x => x.setAttribute("aria-pressed", !walkOn && efOn.has(x.dataset.e)));
  $$("#efilt button[data-w]").forEach(x => x.setAttribute("aria-pressed", !!walkOn && walkOn.id === x.dataset.w));
}
function dimDots(fit) {
  if (!LM) return;
  Object.entries(mk).forEach(([id, m]) => { const el = m.getElement(); if (!el) return;
    el.classList.toggle("off", !!walkOn && !walkOn.stops.includes(id));
    el.classList.toggle("inwalk", !!walkOn && walkOn.stops.includes(id)); if (walkOn) el.style.setProperty("--wc", cvar(walkOn.era));
    el.classList.toggle("dim", !walkOn && !m.es.some(x => efOn.has(x))); });
  if (wLine) { wLine.remove(); wLine = null; }
  if (walkOn) {
    const ll = walkOn.stops.filter(id => SPOTS[id]).map(id => [SPOTS[id].lat, SPOTS[id].lon]);
    // 2026-12-10 她說手機上路線看不到：底圖是淺色，加白色外框、線加粗、顏色用深色版
    wLine = L.featureGroup([L.polyline(ll, { color: "#fff", weight: 9, opacity: .9, interactive: false }), L.polyline(ll, { color: rc(cvar(walkOn.era)), weight: 5, opacity: 1, dashArray: "10 6", interactive: false })]).addTo(LM);
    if (fit) LM.fitBounds(wLine.getBounds(), { paddingTopLeft: [30, 30], paddingBottomRight: narrow() ? [64, 30] : [110, 60], animate: false });
  } else if (fit) LM.fitBounds(allB, { paddingTopLeft: [16, 16], paddingBottomRight: [90, 16], animate: false });
  setTimeout(declutter, 350);
}
let allB = null;
const OFFMAP = "../rome/offline-map.json?h=/*OFFVER*/";
const TIBER = [[[41.9347,12.48694],[41.93401,12.48661],[41.93341,12.48602],[41.93302,12.48532],[41.93283,12.48425],[41.93287,12.48369],[41.93302,12.48323]],[[41.93428,12.46413],[41.93295,12.46232],[41.93153,12.46094],[41.93031,12.46017],[41.92949,12.4598],[41.92829,12.45953],[41.92739,12.45952],[41.9266,12.45971],[41.92543,12.46024],[41.92434,12.46132],[41.92361,12.4623],[41.92306,12.46322],[41.92264,12.46448],[41.9218,12.46837],[41.92126,12.46934],[41.92081,12.4698],[41.92027,12.47018],[41.91977,12.47046],[41.91873,12.4708],[41.91817,12.47085],[41.91642,12.47059],[41.91597,12.47059],[41.91389,12.47087],[41.91015,12.47218],[41.90902,12.47278],[41.90794,12.47371],[41.90682,12.47433],[41.90538,12.47437],[41.90449,12.47396],[41.9034,12.47296],[41.90289,12.47206],[41.90232,12.47016],[41.90205,12.46822],[41.90179,12.46544],[41.90148,12.46478],[41.90108,12.46416],[41.90051,12.4637],[41.89985,12.46351],[41.89909,12.46362],[41.89648,12.46558],[41.8937,12.46903],[41.89159,12.47183],[41.89137,12.47245],[41.89074,12.47496],[41.88978,12.47796],[41.88946,12.47854],[41.88856,12.47963],[41.88785,12.47961],[41.88706,12.47935],[41.88591,12.47834],[41.88434,12.47662],[41.88076,12.47152],[41.87998,12.47077],[41.87869,12.47002],[41.87741,12.46986],[41.87595,12.47026],[41.87158,12.4721],[41.86869,12.47358],[41.86794,12.47404],[41.8672,12.47471],[41.8659,12.47634],[41.86537,12.47677],[41.86481,12.47704],[41.86378,12.47729],[41.86337,12.47723],[41.86296,12.47703],[41.86261,12.47673],[41.86201,12.476]],[[41.89124,12.47303],[41.89148,12.47637],[41.89141,12.47724],[41.89129,12.47759],[41.89053,12.47894],[41.88978,12.47957],[41.8892,12.47983],[41.88856,12.47963]]];  // 台伯河（OpenStreetMap 實際河道，2026-12-10 取自 Nominatim）
function drawMini() {
  const all = [...new Set(Object.keys(SPOTINFO).concat(RTS.flatMap(w => w.stops)))].filter(id => SPOTS[id]);
  LM = L.map("mini", { zoomControl: false, zoomSnap: .5 });
  // 2026-12-10 底圖改 CARTO（她說地圖載很久：OSM 官方圖磚伺服器有限流，一張要等 10～17 秒；CARTO 走 CDN，約 0.05～0.25 秒）
  const base = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}", { maxZoom: 20, maxNativeZoom: 19, attribution: 'Tiles &copy; Esri &mdash; Esri, HERE, Garmin, &copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors' }).addTo(LM);
  LM.attributionControl.setPrefix(false); offlineBase(LM, base, OFFMAP);   // 沒網路時的街道圖，跟羅馬地圖共用一份
  L.polyline(TIBER, { color: "#3F7FC0", weight: 4, opacity: .6, interactive: false }).addTo(LM);   // 台伯河
  all.forEach(id => {
    const s = SPOTS[id], es = spotEras(id), main = !!SPOTINFO[id], c = main ? cvar(es[0]) : "var(--mute)";
    const ring = es.length > 1 ? `box-shadow:0 0 0 2px #fff,0 0 0 4.5px ${cvar(es[1])};` : "";
    const icon = L.divIcon({ className: "mdot" + (main ? " main" : ""), iconSize: [0, 0], html: `<i style="background:${c};${ring}"></i><span>${esc(s.n)}</span>` });
    mk[id] = L.marker([s.lat, s.lon], { icon, keyboard: false, riseOnHover: true }).addTo(LM).on("click", () => mapSpot(id));
    mk[id].es = es; mk[id].main = main;
  });
  allB = L.latLngBounds(all.map(id => [SPOTS[id].lat, SPOTS[id].lon]));
  LM.fitBounds(allB, { paddingTopLeft: [16, 16], paddingBottomRight: [90, 16], animate: false });
  /* 我的位置：找、提示、再試一次都用 shared/gps.js；找到一次就停，不一直追蹤 */
  let halt = null; const gpsBtn = on => $(".mctl .gps").classList.toggle("wait", on), endGps = () => { if (halt) halt(); halt = null; gpsBtn(false); };
  const say = gpsBox(() => findIt(), endGps);
  function findIt() {
    endGps(); gpsBtn(true);
    halt = seekMe({ say, fail: endGps, ok(p) {
      endGps(); const ll = L.latLng(p.coords.latitude, p.coords.longitude), km = ll.distanceTo([41.8986, 12.4769]) / 1000;
      if (km > 25) { say(gpsAway(km, "羅馬"), true); return; }
      say(""); if (gpsL) gpsL.remove();
      gpsL = L.layerGroup([L.circle(ll, { radius: p.coords.accuracy, color: "#2F7DE1", weight: 1, fillOpacity: .12, interactive: false }), L.circleMarker(ll, { radius: 7, color: "#fff", weight: 2.5, fillColor: "#2F7DE1", fillOpacity: 1, interactive: false })]).addTo(LM);
      LM.setView(ll, 16);
    } });
  }
  const Ctl = L.Control.extend({ options: { position: "bottomright" }, onAdd() {
    const d = L.DomUtil.create("div", "mctl");
    d.innerHTML = `<button type="button" data-z="1" aria-label="放大" title="放大">＋</button><button type="button" data-z="-1" aria-label="縮小" title="縮小">－</button><button type="button" class="gps" aria-label="我的位置" title="我的位置"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4" fill="currentColor"/><circle cx="12" cy="12" r="7.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 1.5v3.5M12 19v3.5M1.5 12H5M19 12h3.5" stroke="currentColor" stroke-width="2"/></svg></button>`;
    L.DomEvent.disableClickPropagation(d);
    d.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.z) LM.setZoom(LM.getZoom() + +b.dataset.z); else findIt(); });
    return d; } });
  new Ctl().addTo(LM);
  LM.on("zoomend moveend", declutter);
  LM.on("click", () => spClose());   // 點地圖空白處關掉景點選單
  dimDots(false); romeData();
}
/* 標籤互相重疊時，後面的先藏起來（重要景點優先） */
function declutter() {
  const kept = [];
  Object.values(mk).sort((a, b) => (b.main + (b.getElement()?.classList.contains("inwalk") ? 2 : 0)) - (a.main + (a.getElement()?.classList.contains("inwalk") ? 2 : 0))).forEach(m => { const el = m.getElement(), sp = el && el.querySelector("span"); if (!sp) return;
    sp.style.visibility = "";
    if (el.classList.contains("off") || el.classList.contains("dim") || (!m.main && !el.classList.contains("inwalk") && LM.getZoom() < 15)) { sp.style.visibility = "hidden"; return; }
    const r = sp.getBoundingClientRect();
    if (kept.some(k => r.left < k.right && r.right > k.left && r.top < k.bottom && r.bottom > k.top)) sp.style.visibility = "hidden"; else kept.push(r); });
}
/* 羅馬地圖的景點資料：每次打開頁面直接讀 ../rome/index.html，羅馬地圖改了這裡就跟著變 */
let RMP = null;
const romeData = () => RMP || (RMP = fetch("../rome/index.html", { cache: "no-cache" }).then(r => r.text()).then(h => {
  const grab = k => { const i = h.indexOf(k); if (i < 0) return null; const j = i + k.length; let d = 0, q = false;
    for (let n = j; n < h.length; n++) { const ch = h[n];
      if (q) { if (ch === "\\") n++; else if (ch === '"') q = false; continue; }
      if (ch === '"') q = true; else if (ch === "[" || ch === "{") d++; else if (ch === "]" || ch === "}") { if (!--d) return JSON.parse(h.slice(j, n + 1)); } }
    return null; };
  const S = grab("const SPOTS = ") || [], GQ = grab("const GQ = ") || {}, CAT = {};
  ((h.match(/const CAT = \{[\s\S]*?\n\};/) || [""])[0]).replace(/(\w+): \{ label: "([^"]+)"/g, (_, k, l) => { CAT[k] = l; });
  return { S: Object.fromEntries(S.map(s => [s.id, s])), GQ, CAT };
}).catch(() => ({ S: {}, GQ: {}, CAT: {} })));
const GPIN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5a6.5 6.5 0 0 0-6.5 6.5c0 4.9 6.5 12.5 6.5 12.5s6.5-7.6 6.5-12.5A6.5 6.5 0 0 0 12 2.5zm0 9a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5z" fill="currentColor"/></svg>';
const SHARE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="18" cy="5.5" r="2.6" fill="currentColor"/><circle cx="6" cy="12" r="2.6" fill="currentColor"/><circle cx="18" cy="18.5" r="2.6" fill="currentColor"/><path d="M8.3 10.8 15.7 6.7M8.3 13.2l7.4 4.1" stroke="currentColor" stroke-width="2" fill="none"/></svg>';
/* 2026-12-10 她要：點地圖上的景點 → 圈圈同心圓往外擴散＋從左邊滑出景點選單（電腦）；手機從下面滑出，地圖留在上面看得到 */
const SP = document.createElement("aside"); SP.className = "sp-panel"; SP.setAttribute("aria-live", "polite"); document.body.appendChild(SP);
const narrow = () => innerWidth <= 640;
function spOpen(html) {
  SP.innerHTML = `<button class="x" type="button" aria-label="關閉">×</button>` + html; SP.scrollTop = 0;
  SP.querySelector(".x").addEventListener("click", spClose);
  SP.classList.add("on"); document.body.classList.add("sp-on");
}
function spClose() { SP.classList.remove("on"); document.body.classList.remove("sp-on"); Object.values(mk).forEach(m => m.getElement()?.classList.remove("sel")); }
document.addEventListener("keydown", e => { if (e.key === "Escape") spClose(); });
// 2026-12-10 她要：跟羅馬地圖一樣，點空白處就關掉
document.addEventListener("click", e => { if (SP.classList.contains("on") && !SP.contains(e.target) && !e.target.closest(".mdot, .mctl, [data-s], [data-g]")) spClose(); });
// 不在羅馬地圖資料裡的景點（@名稱）：選單只放名稱、Google 地圖、分享
function gSpot(name) { const g = gUrl(name + ", Roma"); spOpen(`<div class="rspot"><h2>${esc(name)}</h2><div class="d-icons"><a class="icon-act" href="${esc(g)}" target="_blank" rel="noopener" title="Google 地圖" aria-label="在 Google 地圖開啟">${GPIN}<span>Google 地圖</span></a><button class="icon-act" type="button" id="d-share" title="分享" aria-label="分享 Google 地圖連結">${SHARE}<span>分享</span></button><span class="share-note" role="status" aria-live="polite"></span></div></div>`); bindShare(g, name); }
function pulse(id) {
  const m = mk[id]; if (!m) return; const el = m.getElement();
  Object.values(mk).forEach(x => x.getElement()?.classList.remove("sel", "pulse"));
  el.style.setProperty("--pc", m.main ? cvar(m.es[0]) : walkOn ? cvar(walkOn.era) : "var(--ink2)");
  void el.offsetWidth; el.classList.add("sel", "pulse"); clearTimeout(el._pt); el._pt = setTimeout(() => el.classList.remove("pulse"), 2700);
  // 讓景點留在選單沒蓋到的地方
  const r = $("#mini").getBoundingClientRect();
  if (narrow()) { window.scrollTo({ top: scrollY + r.top - 96, behavior: "smooth" }); const vis = innerHeight * .48 - 96, cover = Math.max(0, r.height - vis); LM.panInside(m.getLatLng(), { paddingTopLeft: [30, 30], paddingBottomRight: [30, cover + 24] }); }
  else { const cover = Math.max(0, Math.min(440, innerWidth) - r.left); LM.panInside(m.getLatLng(), { paddingTopLeft: [cover + 40, 40], paddingBottomRight: [60, 40] }); }
}
let RMD = null;
async function mapSpot(id) {
  pulse(id);
  if (!RMD) { const a0 = SPOTS[id]; spOpen(`<div class="rspot"><h2>${esc(a0.n)}</h2><p class="latin">${esc(a0.l)}</p><p style="color:var(--mute)">介紹載入中…</p></div>`); RMD = await romeData(); if (!SP.classList.contains("on")) return; }
  const D = RMD, s = D.S[id], a = SPOTS[id], es = spotEras(id);
  const L2 = x => `<ul>${x.map(t => typeof t === "string" ? `<li>${esc(t)}</li>` : `<li>${esc(t.t)} ${(t.links || []).map(l => `<a class="site" href="https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(l[1])}" target="_blank" rel="noopener">📍 ${esc(l[0])} ↗</a>`).join(" ")}</li>`).join("")}</ul>`;
  const g = s ? "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent((D.GQ[id] || s.latin.split(/ \/ | – /)[0]) + " Roma") : spotG(id);
  const top = `<div class="eyebrow" style="--c:${cvar(es[0])}">${s && D.CAT[s.cat] ? esc(D.CAT[s.cat]) : es.map(e => ERA[e].name).join("・")}</div>
    <h2>${esc(s ? s.name : a.n)}</h2><p class="latin">${esc(s ? s.latin : a.l)}</p>
    <div class="d-icons"><a class="icon-act" href="${esc(g)}" target="_blank" rel="noopener" title="Google 地圖" aria-label="在 Google 地圖開啟">${GPIN}<span>Google 地圖</span></a><button class="icon-act" type="button" id="d-share" title="分享" aria-label="分享 Google 地圖連結">${SHARE}<span>分享</span></button><span class="share-note" role="status" aria-live="polite"></span></div>`;
  if (!s) { spOpen(`<div class="rspot">${top}</div>`); bindShare(g, a.n); return; }
  const hasPrac = false;   // 2026-12-10 她說：左側選單不要「實用資訊」，只留介紹
  spOpen(`<div class="rspot" style="--c:${cvar(es[0])}">${top}
    ${s.stars ? `<p class="stars"><span>必去指數</span>${"★".repeat(s.stars)}<i>${"★".repeat(5 - s.stars)}</i></p>` : ""}
    <div class="rt-tabs"><span class="rt-tab" aria-selected="true">介紹</span></div>
    ${hasPrac ? `<div class="rt-tabs" role="tablist"><button class="rt-tab" type="button" data-tab="info" aria-selected="true">介紹</button><button class="rt-tab" type="button" data-tab="tips" aria-selected="false">💡 實用資訊${s.warn ? '<span class="tab-alert">!</span>' : ""}</button></div>` : ""}
    <div class="rt-panel" data-panel="info">
      <dl><div><dt>特色</dt><dd>${esc(s.feature)}</dd></div>
      ${s.tips ? `<div><dt>看點</dt><dd>${L2(s.tips)}</dd></div>` : ""}
      ${s.howto ? `<div><dt>怎麼玩：一個下午到晚上</dt><dd><p>${esc(s.howto.intro)}</p><ol>${s.howto.items.map(([h, x]) => `<li><b>${esc(h)}</b><br>${esc(x)}</li>`).join("")}</ol></dd></div>` : ""}
      ${s.links ? `<div><dt>相關連結</dt><dd><ul>${s.links.map(l => `<li><a class="site" href="${esc(l[1])}" target="_blank" rel="noopener">${esc(l[0])} ↗</a></li>`).join("")}</ul></dd></div>` : ""}</dl></div>
    ${hasPrac ? `<div class="rt-panel" data-panel="tips" hidden>
      ${s.warn ? `<div class="warn">⚠ ${esc(s.warn)}</div>` : ""}<dl>
      ${s.hours ? `<div><dt>${s.cat === "base" ? "服務資訊" : "營業時間"}</dt><dd>${L2(s.hours)}</dd></div>` : ""}
      ${s.when ? `<div><dt>合適旅遊時段</dt><dd>${esc(s.when)}</dd></div>` : ""}
      ${s.stay ? `<div><dt>建議停留時間</dt><dd>${esc(s.stay)}</dd></div>` : ""}
      ${s.transport ? `<div><dt>交通方式</dt><dd>${s.transport.map(([h, items]) => `<h4>${esc(h)}</h4>${L2(items)}`).join("")}</dd></div>` : ""}
      ${s.price ? `<div><dt>票價</dt><dd>${esc(s.price)}</dd></div>` : ""}
      ${s.pass ? `<div><dt>聯票包含</dt><dd>${L2(s.pass)}</dd></div>` : ""}
      ${s.site ? `<div><dt>官方網站</dt><dd><a class="site" href="${esc(s.site[1])}" target="_blank" rel="noopener">${esc(s.site[0])} ↗</a></dd></div>` : ""}
      ${s.remind ? `<div><dt>小提醒</dt><dd>${L2(s.remind)}</dd></div>` : ""}</dl></div>` : ""}</div>`);
  const tab = t => { SP.querySelectorAll(".rt-tab").forEach(x => x.setAttribute("aria-selected", x.dataset.tab === t)); SP.querySelectorAll(".rt-panel").forEach(p => p.hidden = p.dataset.panel !== t); };
  SP.querySelectorAll(".rt-tab").forEach(b => b.addEventListener("click", () => tab(b.dataset.tab)));
  SP.querySelector(".warn-jump")?.addEventListener("click", () => tab("tips"));
  bindShare(g, s.name);
}
function bindShare(url, name) {
  SP.querySelector("#d-share").addEventListener("click", async () => { const n = SP.querySelector(".share-note");
    if (navigator.share) { try { await navigator.share({ title: name, url }); } catch (e) {} return; }
    try { await navigator.clipboard.writeText(url); n.textContent = "已複製 Google 地圖連結"; } catch (e) { n.textContent = url; }
    setTimeout(() => { n.textContent = ""; }, 3000); });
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
  document.body.dataset.v = v;
  $$("section.view").forEach(s => s.classList.toggle("on", s.id === "v-" + v));
  if (!keep) window.scrollTo(0, 0);
  if (v === "spots") { if (!drawn) { drawMini(); drawn = true; } else LM.invalidateSize(); }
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
  if (t.dataset.q) showQ(t.dataset.q); else if (t.dataset.s) mapSpot(t.dataset.s); else if (t.dataset.g) gSpot(t.dataset.g); // 2026-12-10 晚她改要：內文提到的景點也打開跟景點對照地圖一樣的摺疊選單
}, true);
scrim.addEventListener("click", closeDrawer);
document.addEventListener("keydown", e => { if (e.key === "Escape") closeDrawer(); });
$$("nav button").forEach(b => b.addEventListener("click", () => setView(b.dataset.v)));
let tm; $("#q").addEventListener("input", e => { clearTimeout(tm); tm = setTimeout(() => search(e.target.value), 200); });

buildQA(); buildFlow(); buildSpots();
const u = document.getElementById("upd"); if (u) u.textContent = window.__upd || BUILT;
try { const v = localStorage.getItem("art-rome-view2"); if (v && v !== "flow") setView(v); } catch (e) {}
/* 2026-12-12 她要：手機版左右滑就到下一個／上一個時代（只在「關於羅馬」的內文區；表格、圖片、時代鈕等本來就能橫向捲動的地方不算） */
(() => {
  const pane = $("#pane"); let x0 = 0, y0 = 0, t0 = 0, ok = false;
  pane.addEventListener("touchstart", e => {
    ok = innerWidth <= 980 && e.touches.length === 1 && !$("#q").value.trim() && !SP.classList.contains("on")
      && !e.target.closest(".tbl, .etabs, .imgs, img, input, textarea, pre, [data-noswipe]");
    if (!ok) return; x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; t0 = Date.now();
  }, { passive: true });
  pane.addEventListener("touchend", e => {
    if (!ok) return; ok = false;
    const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
    if (Date.now() - t0 > 700 || Math.abs(dx) < 70 || Math.abs(dy) > Math.abs(dx) * .5) return;
    if (getSelection && String(getSelection()).length) return;   // 正在選字就不要換頁
    const i = curSec + (dx < 0 ? 1 : -1); if (i < 0 || i >= SECS.length) return;
    showSec(i);
    pane.classList.remove("sw-l", "sw-r"); void pane.offsetWidth; pane.classList.add(dx < 0 ? "sw-l" : "sw-r");
  }, { passive: true });
})();
/* ---- 存起來離線用（2026-12-28）：文章裡的圖片、景點介紹、羅馬街道圖；文章本身打開過就存好了（sw.js） ---- */
offlineSave({ store: "romeoff-art", files: ["../rome/index.html", OFFMAP], imageStore: "romeart-img",
  images: () => [...new Set(JSON.stringify(SECS_ALL, (k, v) => k === "sec" ? undefined : v).match(/https:\/\/[a-z]+\.wikimedia\.org\/[^"\\\s]+/g) || [])] });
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
      bar.querySelector(".upd-go").addEventListener("click", () => { bar.remove(); location.replace(location.pathname + "?v=" + Date.now() + location.hash); });   // 2026-12-10 她說按了更新條不會馬上消失：新頁面下載要幾秒，先把提示拿掉
      bar.querySelector(".upd-x").addEventListener("click", () => bar.remove());
      document.body.append(bar);
    }); };
  document.addEventListener("visibilitychange", check); setInterval(check, 30 * 60 * 1000); setTimeout(check, 60 * 1000);

})();

/* 2026-12-10 作品配圖：點圖放大（換成 960px 版，失敗就用原本的小圖），附 Commons 原檔連結 */
document.addEventListener("click", e => {
  const im = e.target.closest(".imgs img"); if (!im) return;
  const fig = im.closest("figure"), src = im.getAttribute("src");
  const m = src.match(/\/commons\/thumb\/[0-9a-f]\/[0-9a-f]{2}\/([^/]+)\//), file = m ? m[1] : "";
  const big = src.replace(/\/\d+px-([^/]+)$/, "/960px-$1");
  const lb = document.createElement("div"); lb.className = "lbox";
  lb.innerHTML = `<figure><img alt=""><figcaption>${fig.querySelector("figcaption").innerHTML}${file ? `<a href="https://commons.wikimedia.org/wiki/File:${file}" target="_blank" rel="noopener">Wikimedia Commons 原始檔 ↗</a>` : ""}</figcaption></figure><button aria-label="關閉">✕</button>`;
  const bi = lb.querySelector("img"); bi.onerror = () => { bi.onerror = null; bi.src = src; }; bi.src = big;
  lb.addEventListener("click", ev => { if (!ev.target.closest("a")) lb.remove(); });
  document.body.appendChild(lb);
});
document.addEventListener("keydown", e => { if (e.key === "Escape") document.querySelectorAll(".lbox").forEach(x => x.remove()); });
// 手機版時代分頁（Q0-1 對照表）：點時代鈕切換該時代的四個線索
document.addEventListener("click", e => { const b = e.target.closest(".etabs button"); if (!b) return; const w = b.closest(".tbl"), i = +b.dataset.et;
  w.querySelectorAll(".etabs button").forEach((x, j) => x.setAttribute("aria-pressed", i === j)); w.querySelectorAll(".epanel").forEach((x, j) => x.hidden = i !== j); });

/* ==== 羅馬語音導覽地圖 (rome-audio/): the list of guides, nearest first once GPS is on ==== */
(() => {
  const PIN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="1.6" fill="currentColor"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/></svg>';
  const box = document.querySelector(".mapbox"), GUIDES = SPOTS.filter(s => s.audio), zme = document.getElementById("z-me");
  const sheet = document.createElement("section"); sheet.className = "aud-sheet"; sheet.id = "aud-sheet"; sheet.setAttribute("aria-label", "語音導覽清單");
  sheet.innerHTML = `<div class="aud-top"><button type="button" class="aud-gps">${PIN}<span>找離我最近的導覽</span></button><p class="aud-msg" role="status"></p><p class="aud-offsay off-say" role="status" hidden></p></div><ul class="aud-list"></ul>`;
  box.append(sheet); L.DomEvent.disableClickPropagation(sheet); L.DomEvent.disableScrollPropagation(sheet);
  const gps = sheet.querySelector(".aud-gps"), msg = sheet.querySelector(".aud-msg"), ul = sheet.querySelector(".aud-list");
  /* 有沒有人在用: anonymous counts only (GoatCounter, no cookies). Never sends a position, only 「在羅馬／不在」 after GPS was used.
     USAGE_CODE is empty until she has an account = nothing is sent. The numbers page (stats/) marks its own browser as "not counted". */
  let place = "unknown"; const sent = new Set();
  function count(name, title) {
    if (!USAGE_CODE || location.protocol !== "https:" || navigator.webdriver) return;
    try { if (localStorage.getItem("rome-audio-nocount") === "1") return; } catch (e) {}
    if (sent.has(name)) return; sent.add(name);   // once per opening of the page
    const url = "https://" + USAGE_CODE + ".goatcounter.com/count?e=true&p=" + encodeURIComponent(name) + "&t=" + encodeURIComponent(title) + "&rnd=" + Math.random().toString(36).slice(2);
    if (!(navigator.sendBeacon && navigator.sendBeacon(url))) new Image().src = url;
  }
  function countListen(id, app) { const s = byId(id); if (!s) return; count("listen-" + id + "-" + place, "收聽：" + s.name); count("app-" + app.toLowerCase(), "用 " + app + " 聽"); }
  const START = `共 ${GUIDES.length} 集，點名稱看介紹。`;
  let watch = null, me = null, inCity = false, dot = null, acc = null, drawn = "";

  function render() {
    const rows = GUIDES.map(s => ({ s, d: inCity ? hav(me, s.ll) : null }));
    if (inCity) rows.sort((a, b) => a.d - b.d);
    const html = rows.map(({ s, d }, i) => `<li class="aud-row${d !== null && i === 0 ? " near" : ""}"><button type="button" class="aud-open" data-id="${esc(s.id)}"><b>${esc(s.name)}</b><small>${d !== null ? "步行約 " + walkText(d) : "導覽長度 " + esc(s.audio.len || "")}</small></button>${(s.audio.apps || []).map(([n, u]) => `<a href="${esc(u)}" target="_blank" rel="noopener" aria-label="用 ${esc(n)} 聽${esc(s.name)}">${esc(n)}</a>`).join("")}</li>`).join("");
    if (html !== drawn) { drawn = html; ul.innerHTML = html; }   // only when something changed, so a tap is not lost while walking
    box.style.setProperty("--sheet", sheet.offsetHeight + "px");
    return rows;
  }
  /* what the sheet and the bar cover, so points are shown in the free part of the map */
  function view(pts, maxZoom) {
    const phone = matchMedia("(max-width: 640px)").matches, el = sheet.getBoundingClientRect();
    map.fitBounds(L.latLngBounds(pts), { paddingTopLeft: [phone ? 60 : el.right + 60, 60], paddingBottomRight: [phone ? 150 : 180, phone ? el.height + 50 : 60], maxZoom, animate: false });
  }
  const all = () => view(GUIDES.map(s => s.ll), 16.5);
  const near = rows => view([me, rows[0].s.ll], 16.75);

  function off(text) {
    if (watch !== null) navigator.geolocation.clearWatch(watch);
    watch = null; me = null; inCity = false; if (dot) dot.remove(); if (acc) acc.remove(); dot = acc = null;
    gps.classList.remove("wait"); zme.classList.remove("wait"); zme.setAttribute("aria-pressed", "false");
    msg.textContent = text || START; render();
  }
  function locate() {
    if (watch !== null) { if (inCity) near(render()); return; }   // already on: back to me and the nearest one
    if (!navigator.geolocation) { msg.textContent = "這個瀏覽器不能定位，請用 Safari 或 Chrome 打開。"; return; }
    count("gps", "按了找最近的導覽"); gps.classList.add("wait"); zme.classList.add("wait"); msg.textContent = "正在找你的位置…"; let first = true;
    watch = navigator.geolocation.watchPosition(p => {
      me = [p.coords.latitude, p.coords.longitude]; const km = hav(me, CITY.center) / 1000; inCity = km < CITY.farKm;
      place = inCity ? "rome" : "away"; count("place-" + place, inCity ? "人在羅馬" : "人不在羅馬");
      gps.classList.remove("wait"); zme.classList.remove("wait"); zme.setAttribute("aria-pressed", "true");
      if (!inCity) { off(`你現在離羅馬約 ${Math.round(km).toLocaleString()} 公里。到了羅馬再按一次，就會依距離排列。`); return; }
      if (!dot) { acc = L.circle(me, { radius: p.coords.accuracy, className: "me-acc", interactive: false }).addTo(map);
        dot = L.marker(me, { icon: L.divIcon({ className: "me-dot", iconSize: [18, 18] }), interactive: false, keyboard: false, zIndexOffset: 1000 }).addTo(map); }
      else { dot.setLatLng(me); acc.setLatLng(me).setRadius(p.coords.accuracy); }
      msg.textContent = "由近到遠排列，距離是估算。"; const rows = render();
      if (first) { first = false; ul.scrollTop = 0; near(rows); }
    }, e => {
      if (me && e.code !== 1) return;   // a short gap in the signal: keep the last place
      if (e.code === 1) count("gps-denied", "沒有允許定位");
      off(e.code === 1 ? "沒有拿到定位權限。請在瀏覽器設定裡允許「位置」，再按一次。" : "暫時抓不到位置，請到空曠一點的地方再試一次。");
    }, { enableHighAccuracy: true, maximumAge: 10000, timeout: 20000 });
  }
  gps.addEventListener("click", locate); zme.addEventListener("click", locate);
  zme.setAttribute("aria-label", "找離我最近的導覽"); zme.title = "找離我最近的導覽";
  ul.addEventListener("click", e => { const b = e.target.closest(".aud-open"); if (!b) return; view([byId(b.dataset.id).ll], 16.5); openSpot(b.dataset.id); });
  document.addEventListener("click", e => { const a = e.target.closest && e.target.closest(".aud-row a, .audio-apps a"); if (!a) return;
    const row = a.closest(".aud-row"); countListen(row ? row.querySelector(".aud-open").dataset.id : drawer.dataset.spot, /kkbox/.test(a.href) ? "KKBOX" : "Spotify"); }, true);
  const _openSpot = openSpot; openSpot = function (id) { const s = byId(id); if (s) count("card-" + id, "看介紹：" + s.name); return _openSpot.apply(this, arguments); };

  /* 使用說明 */
  const help = document.createElement("div"); help.className = "aud-help"; help.hidden = true; help.setAttribute("role", "dialog"); help.setAttribute("aria-modal", "true"); help.setAttribute("aria-labelledby", "aud-help-h");
  help.innerHTML = `<div><h2 id="aud-help-h">使用說明</h2>
    <h3>怎麼找附近的導覽？</h3><p>按「找離我最近的導覽」，允許使用位置，清單就會由近到遠排列。</p>
    <h3>怎麼聽？</h3><p>按 Spotify 或 KKBOX，會打開那一集。想先看文字介紹，點景點名稱。</p>
    <h3>不想用國外的網路流量？</h3><p>出國前先在 Spotify 或 KKBOX 把節目下載好，到現場就能離線聽。</p>
    <h3>地圖可以離線看嗎？</h3><p>可以。出發前在 Wi-Fi 下按上面的「⬇ 存起來離線用」，街道圖和景點介紹就會存在手機裡，沒網路也能打開、也能定位。語音不包含在內，要另外在 Spotify 或 KKBOX 下載。</p>
    <h3>怎麼放到手機桌面？</h3><p>iPhone 用 Safari 打開，按分享 →「加入主畫面」。Android 用 Chrome 打開，按「⋮」→「加到主畫面」。</p>
    <p class="src">你的位置只在這台裝置上用來算距離，不會傳出去。${USAGE_CODE ? "這個網頁會匿名統計使用次數（例如有沒有按收聽、人在不在羅馬），不記錄你是誰。" : ""}<br>底圖 © Esri，資料含 © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> 貢獻者。<br><a id="foot-report" href="#" target="_blank" rel="noopener">發現錯誤？匿名回報給作者</a></p>
    <button type="button" class="aud-close">關閉</button></div>`;
  document.body.append(help);
  const hb = document.createElement("button"); hb.type = "button"; hb.className = "aud-help-btn"; hb.textContent = "使用說明"; document.getElementById("fs-bar").append(hb);
  /* 存起來離線用：上面的列一顆按鈕，說明和狀態在「使用說明」裡和清單上方 */
  const ob = document.createElement("button"); ob.type = "button"; ob.className = "aud-help-btn aud-off off-save"; ob.innerHTML = "⬇ 存起來離線用"; hb.before(ob); OFFSAVE();
  const shut = () => { help.hidden = true; hb.focus(); };
  hb.addEventListener("click", () => { help.hidden = false; help.querySelector(".aud-close").focus({ preventScroll: true }); });
  help.addEventListener("click", e => { if (e.target === help || e.target.closest(".aud-close")) shut(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !help.hidden) shut(); });

  msg.textContent = START; render(); count("open", "打開地圖"); if (matchMedia("(display-mode: standalone)").matches || navigator.standalone) count("homescreen", "從手機桌面打開"); map.invalidateSize({ animate: false }); all();
  window.addEventListener("resize", () => setTimeout(() => { render(); if (!me) all(); }, 60));
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { render(); if (!me) all(); });
})();

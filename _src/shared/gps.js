/* ==== 我在哪：找位置的共用做法（2026-12-28 她：「GPS說正在找我就關掉了」）====
   找的時候提示一直留著；GPS 找不到就改用 Wi-Fi／基地台再找一次；還是不行就寫出原因、怎麼做，附「再試一次」。
   位置只在這支手機裡計算，不會送出去。
   seekMe({ say(html, retry), ok(position), fail(code) }) → 回傳 stop()。fail 的 code：1 沒權限、2／3 找不到、0 瀏覽器沒回應或不能定位 */
function seekMe(o) {
  const UA = navigator.userAgent, ios = /iPhone|iPad/.test(UA), droid = /Android/.test(UA);
  const inApp = /Line\/|FBAN|FBAV|Instagram/i.test(UA) ? "<br>你是從 LINE、臉書這類 App 裡打開的，那裡常常不能定位，請改用 Safari 或 Chrome 打開。" : "";
  const how = ios ? "iPhone：打開「設定 → 隱私權與安全性 → 定位服務」，確認有開，再找到你用的瀏覽器（Safari 是「Safari 網站」），選「使用 App 期間」。"
    : droid ? "Android：先確認手機的「定位」有開，再點網址列左邊的圖示 → 權限 → 位置 → 允許。"
    : "電腦：點網址列左邊的圖示，把「位置」改成允許。Windows 還要打開「設定 → 隱私權與安全性 → 位置」。";
  let id = null, turn = 0, timer = 0, found = false;
  const stop = () => { turn++; clearTimeout(timer); if (id !== null) navigator.geolocation.clearWatch(id); id = null; };
  const fail = (code, html) => { stop(); o.fail(code); o.say(html + inApp, true); };
  if (!navigator.geolocation) { fail(0, "<b>這個瀏覽器不能定位。</b><br>請用 Safari 或 Chrome 打開這個網頁。"); return stop; }
  const look = precise => {
    stop(); const mine = turn;
    timer = setTimeout(() => {
      o.say("<b>還在找你的位置…</b><br>如果有跳出詢問，請按「允許」。在室內或高牆旁會比較慢。");
      timer = setTimeout(() => fail(0, "<b>還是沒有找到你的位置。</b><br>瀏覽器一直沒有回應。" + how), 50000);
    }, 10000);
    id = navigator.geolocation.watchPosition(p => { if (mine !== turn) return; clearTimeout(timer); found = true; o.ok(p); }, e => {
      if (mine !== turn || (found && e.code !== 1)) return;   // a short gap in the signal: keep the last place
      if (e.code === 1) fail(1, "<b>沒有定位權限，所以找不到你。</b><br>" + how);
      else if (precise) { o.say("<b>還在找你的位置…</b><br>GPS 訊號弱，換另一種方式再找一次。"); look(false); }
      else fail(e.code, "<b>這次沒有找到你的位置。</b><br>請走到空曠一點、離高牆遠一點的地方再試。" + (ios || droid ? "也請確認手機的定位有打開。" : how));
    }, { enableHighAccuracy: precise, maximumAge: precise ? 10000 : 120000, timeout: precise ? 25000 : 20000 });
  };
  o.say("<b>正在找你的位置…</b><br>如果跳出詢問，請按「允許」。");
  look(true);
  return stop;
}
/* 人不在這座城市時的說明 */
const gpsAway = (km, name) => "<b>有找到你，但你現在不在" + name + "。</b><br>你離" + name + "約 " + Math.round(km).toLocaleString() + " 公里。定位功能是正常的，到了" + name + "再按一次，就會看到藍點。";
/* 畫面下方的定位提示：不會自己消失，按 ✕ 才關。box(html, retry) 顯示、box("") 收起 */
function gpsBox(again, close) {
  const el = document.createElement("div"); el.hidden = true; el.setAttribute("role", "status"); el.id = "gps-say";
  const st = document.createElement("style");
  st.textContent = "#gps-say{position:fixed;left:50%;bottom:calc(24px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:3001;box-sizing:border-box;width:max-content;max-width:min(92vw,480px);display:flex;align-items:flex-start;gap:6px;background:#fff;color:#222;border:1.5px solid #1D5FBF;border-radius:12px;padding:10px 4px 10px 14px;font-size:15px;line-height:1.55;box-shadow:0 6px 20px rgba(0,0,0,.28)}#gps-say[hidden]{display:none}#gps-say>div{flex:1}#gps-say>button{flex:none;border:0;background:none;color:inherit;width:44px;height:40px;margin-top:-6px;font-size:16px;cursor:pointer}@media(prefers-color-scheme:dark){#gps-say{background:#262421;color:#f0ece6;border-color:#7FB0F5}}" + GPS_AGAIN_CSS;
  document.head.append(st); el.innerHTML = '<div></div><button type="button" aria-label="關閉">✕</button>'; document.body.append(el);
  el.addEventListener("click", e => { if (e.target.closest(".gps-again")) again(); else if (e.target.closest("[aria-label]")) { el.hidden = true; close(); } });
  return (html, retry) => { el.hidden = !html; el.firstChild.innerHTML = html ? html + (retry ? GPS_AGAIN : "") : ""; };
}
const GPS_AGAIN = '<br><button type="button" class="gps-again">再試一次</button>';
const GPS_AGAIN_CSS = ".gps-again{margin:7px 0 1px;border:0;border-radius:999px;background:#1D5FBF;color:#fff;font-family:inherit;font-size:15px;font-weight:700;padding:6px 16px;min-height:40px;cursor:pointer}";

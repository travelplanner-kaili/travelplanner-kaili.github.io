# 義大利旅遊地圖 — 給下一個 Claude 的交接

使用者（travelplanner-kaili）用繁體中文溝通，自稱「電腦白痴」：技術步驟要一步一步、用白話講，不要丟指令給她跑。
她做 2027 義大利自助旅行的互動景點地圖，會公開分享連結（Threads）。出發前持續更新，2027 年 2 月後停止。

- 行程：羅馬 1/26–2/3（Hotel Nazionale Roma）→ 盧卡 2/3–2/5（Hotel Ilaria）→ 威尼斯 2/5–2/8。
- 網站：https://travelplanner-kaili.github.io/ （本 repo，GitHub Pages，main 分支一推就上線，約 1 分鐘）
  - `lucca/`、`rome/`、`venice/`：已上線的真地圖版（Leaflet 真街道底圖 + 全部功能）。
  - `index.html`：地圖目錄頁。
- claude.ai Project「旅遊地圖」放了同樣的成品和規格書：`claude/盧卡真地圖版.html`、`claude/羅馬真地圖版.html`、
  `claude/旅遊地圖製作規格.md`（＝ `_src/spec.md`），還有舊的手繪版。

## 為什麼這樣做 → 看 git log 和規格書
- `git log` 每個 commit 都寫了原因（使用者決定了什麼、為什麼）。改東西前先 `git log -p -- <檔案>` 看來龍去脈。
- `_src/spec.md` 是規則書：每條規則都標日期，很多是使用者逐字定稿的文字（Q&A、導覽文字），不要自己改寫。
- 新規則：寫進 `_src/spec.md`，同步上傳 Project 的 `claude/旅遊地圖製作規格.md`（先 project_read 再 project_write）。

## 原始碼（`_src/`，網站不會公開它）
- 開工：把 repo clone 到 `/home/claude/travelplanner-kaili.github.io`，跑 `_src/setup.sh`
  （腳本用 `/home/claude/lucca`、`/home/claude/rome` 這種絕對路徑，setup 會建好連結、npm install）。
- `_src/lucca/real/engine.js`：所有城市共用的真地圖引擎；城市差異只放在 CITY 設定
  （盧卡：`city_lucca.js`；羅馬：`build_rome.py` 裡的 CITY）。
- `_src/lucca/real/build_real.py`：手繪盧卡頁 `_src/lucca/live/lucca.html` → `lucca-real.html`。
- `_src/rome/real/build_rome.py`：以剛建好的盧卡真地圖當模板，換成羅馬資料 + `rome_extra.js`（City Walk、購物、搶票）。
- 手繪版產生器：`_src/rome/gen.py`→`data.json`、`build.py`→`羅馬地圖.html`；盧卡 `luc.py`/`patch.py`；威尼斯只有成品 html。
- 測試：`_src/*/real/tests/*.js`（Playwright，`node 檔名`）。容器連不到圖磚和步行路線服務，畫面上底圖會是空白，屬正常。

## 每次改完的固定流程（使用者習慣）
1. 改 `_src/`，跑 build，用 Playwright 在電腦（1280）和手機（390）寬度都測，截圖自己看。
2. `_src/deploy.sh rome|lucca|venice|all` 複製成品 → `git commit`（訊息寫原因）→ `git -c push.negotiate=true push origin main`，用 `gh run watch` 等上線。
3. 上傳 Project：`claude/羅馬真地圖版.html` / `claude/盧卡真地圖版.html` / `claude/威尼斯真地圖版.html`（成品）、`claude/旅遊地圖製作規格.md`（規格）。
4. 如果連得到她的電腦（remote-devices 工具），把成品存到桌面 `C:\Users\alily\OneDrive\桌面\盧卡真地圖版.html` / `羅馬真地圖版.html` / `威尼斯真地圖版.html`，用 md5 核對。
5. 回報：做了什麼、哪裡要她自己看。網站更新要 1～2 分鐘，叫她看地圖下方「最新更新」時間。

## 目前狀態（2026-11-27 交接時）
- 羅馬：已上線最新版（2026-11-27 13:16），她目前在羅馬地圖上逐項回饋，改一項就上線一次。11-20～11-27 改過的東西都在規格書最後幾節
  （「2026-11-20 使用者回饋」「2026-11-21 晚 使用者回饋」以及之後每條標日期的規則），重點：
  - 眼睛三種模式（自動／全覽／簡潔），按鈕上不加小圓；路名也跟著眼睛（自動＝拉遠收起，全覽、簡潔一律顯示），路名字 10px。
  - 顏色：我的行程＝橘色（只有它用橘色）；City Walk（沒有主題色的路線）＝紅色 --walk；購物街＝粉紅 --shop-street；台伯河藍色、深淺跟路一樣。
  - 我的行程：地圖上只有編號和虛線（距離膠囊已刪，距離寫在清單）；每天的筆記；每列「去過」＋「這天全部去過」（同樣的膠囊按鈕）；
    待選景點列公休日、最下面列 City Walk 可整條加入；底部「匯出本日行程｜Google 導航↗｜轉文字」；天數那排「＋」和「＋ 匯入本日行程」（只收單日連結）。
  - 地圖上方「▶ 功能導覽・匯出整份地圖・匯入地圖」（手機在 ☰ 篩選）；匯入地圖三選一：加上去／全部換成對方的／只匯入其中一天。單日一律加成新的一天。
  - 點對點、我的行程、City Walk 互相關掉（engine 的 tripMode()／trip-mode 事件）。☰ 篩選選了不會自動收起。
  - 標籤排版：開某一天時那天的景點先排、編號圓圈是障礙物；框和膠囊避開行程面板、縮放鈕、路線選擇鈕。
  - 景點介紹和 City Walk 介紹的「加入行程」日期是一排可左右滑；我的行程日期列 touch-action: pan-x、長按 0.3 秒才拖曳。
  - Porta Portese 跳蚤市場改成區域（次要、免費、只有週日）。
  - 使用方式：基礎功能／我的行程／客製你的地圖上下排（各自接 Q&A）；分組「分享、匯出與不同裝置」；我的行程導覽 8 張。
- 盧卡：2026-11-27 下午照羅馬規則更新上線（共用 engine.js / build_real.py 的所有羅馬改動一起帶上）。全覽／簡潔用手繪盧卡的框位置
  （build_real.py 算 LAB 和 CITY.unitM；字級在 <style id="geo-city">，build_rome.py 會拿掉它和 CITY.unitM 那行）。之後改共用引擎，三個城市都要重建部署（deploy.sh all）。
  購物（11-27）：build_real.py 的 SHOPS（11-28 起是 Da Gastone，test 已拿掉）、按鈕 class lucca-only 和 <style id="lucca-only"> 由 build_rome.py 拿掉；導覽「購物」卡文字是暫擬。
- 威尼斯：2026-11-27 上線（venice/）。_src/venice/real/build_venice.py（盧卡模板＋羅馬的介紹頁＋venice_extra.js：水上巴士 V、渡船、購物）。
  座標在 coords_raw.json（OSM 查的），大運河 canal.json。容器連不到 OSM，查座標／抓圖塊要透過她電腦 Claude App 的內建瀏覽器（javascript_tool fetch）。
  預設住宿是聖馬可廣場旁的「範例住宿」，不放她的民宿（安全考量）。購物店家目前只有暫放的 test。
- 桌面資料夾（OneDrive\桌面）11-27 已連上；三張地圖每次部署後都存到桌面並用 md5 核對（device_commit_files 用新檔名的 stagedPath，同名舊路徑會讀到舊檔）。
- 隱私（11-27）：她把行蹤看得很重。威尼斯地圖顯示的天數往後推一週（2/12–2/15），拿掉車次、座位、到站時間、【這趟旅程】；
  威尼斯預設住宿是範例位置（她住 BnB，地址＝她的房間，絕對不能放）。GitHub 舊修改紀錄裡還有地址，她決定保留、不改寫。
  公開 repo 的 _src 會被看到：之後不要把她的住址、車次、座位寫進任何檔案或 commit 訊息。

## 待辦／等她決定（2026-11-27 16:50）
- 11-27 傍晚她決定：羅馬、盧卡不用推日期、不用拿掉【這趟旅程】；匯入框不放「你的地圖更新時間」（已拿掉）。
- 威尼斯 11-27 傍晚改了：水上巴士站和渡船用 OSM 真實位置（build_venice.py 的 STOP_LL、TRAG_LINE）、站是黃色路線標籤「1／2／1・2」、
  渡船框虛線＋淡藍綠底、大運河四座橋畫成橋（venice_extra.js BRIDGE_IDS）。
  同天再改（她說黃色數字標籤「很不 OK」）：1、2 號線畫成點線（OSM 航線 vap_routes_osm.json），站是小圓點；橋名照路名寫法沿橋寫、不放框（engine .nolab／.lbl-obst）。等她看過回饋。
- 購物店家：三個城市都只有暫放的「test」，等她給真的店家。盧卡、羅馬、威尼斯導覽「購物」卡文字是暫擬。
- 威尼斯 Q&A 改成「地圖上黃色的點線是什麼？」（回答第一句是我改寫的：圓點線＝1 號線、虛線＝2 號線、小圓點＝站），渡船那句拿掉；她還沒確認字。
- 她回報「威尼斯篩選沒作用」：實測正常；推測是購物模式開著（購物時類型篩選暫停）。等她再回報。
- 介紹片（羅馬，37 秒）：_src/video/，做法見 README；配樂她自己在 IG／臉書加。

## 做事的小技巧（11-20～11-27 學到的）
- Playwright 在 `/opt/npm-tools/node_modules/playwright`（測試檔用 `NODE_PATH=/opt/npm-tools/node_modules`）。手機觸控要用 CDP
  `Input.dispatchTouchEvent` 才測得到真的滑動／長按。底圖圖磚、步行路線、Overpass 都連不到，屬正常。
- `build_real.py` 後半段新加的 CSS 是一個用 repr() 寫進去的字串，裡面的換行是 `\n` 跳脫字元；用 Python 改時要找跳脫後的寫法。
- 使用方式 Q&A：`build_real.py` 裡用 `items.append(...)` 加題，分組靠 `PLANQ`、`CUSTQ`、分組標題清單裡的關鍵字；題號和 [[ref:]] 會自動重排。
  羅馬專屬的字句在 `build_rome.py` 對 faq 字串 replace。我的行程導覽是 engine.js 的 `PLAN` 陣列（可用 el2 框第二個東西）。
- 新增羅馬景點：改 `_src/rome/notes.py`（NEW、SHOP_IDS、WEEK、EXTRA_REMIND），跑 `gen.py`（約 16 分鐘，會重排全部手繪標籤）和 `build.py`；
  跑完要把舊景點的手繪框位置（lx/ly、ux/uy、nx/ny、shx/shy、slx/sly）從舊的 data.json 還原，只留新景點的位置。只改區域形狀就用 gen.py 的 proj() 重算 areaPts。
- Project 檔：新聊天室第一次 project_write 前，要先 project_read 同一個路徑（工具規定），之後就能用 local_path 直接上傳。
  local_path 只收這個聊天室裡完整讀過的檔案：地圖 html 太大（50 萬字）讀不完，11-27 傍晚那次沒上傳成品 html（網站和桌面是最新的）。
- 回覆她的時候：條列、白話；她喜歡「簡答／詳答」的寫法，不要硬套比喻；導覽和 Q&A 的字是她定稿的，改之前先列建議給她選。

## 羅馬藝術觀脈絡頁（2026-11-22 上線：`rome-art/`）
- 內容就是 `rome-art/rome_art.md`：網頁打開時直接讀這份檔案（讀不到才用內嵌的備份）。她會自己在 GitHub 網頁上改這份檔案，不經過 Claude。
  所以改內容一律改 `rome-art/rome_art.md`；之後若改版面，先把網站上最新的 rome_art.md 複製回 `_src/rome-art/`，再跑 `_src/rome-art/build.py`（會覆寫 rome-art/ 裡兩個檔）。
- 檔案格式：`## 段落標題 @時代色`（@pre＝脈絡圖最上面的 Q0 問答、@intro＝問答頁前言）、`### Q5-3-1 | 題目`（編號決定縮排）、`> 簡答`（可多行）、`#### 小標`、`- ` 條列、`1. ` 編號、`* ` 縮排小項、`:: ` 灰框、`|` 表格、一行 `=== 深究` 之後收進可展開的「深究」。
- 寫法（2026-11-23 她定）：簡答＝一句小結論；詳答＝條列；深究才寫敘述。遊客耐心有限，不要贅詞和形容。用台灣人的語感，不要中國用語（例：情商、C位、賽道、視頻、質量）；一律用「教宗」不用「教皇」。不要口號式金句（像文宣標語的對句、收尾漂亮話），平實好讀就好。
- 版面與脈絡圖表格的文字在 `_src/rome-art/content.js`（ERAS）、`template.html`、`app.js`。她的內容多半是自己貼上逐字稿，照貼；有史實疑慮在回覆裡講，不在網頁上標。
- 她不喜歡硬套的比喻；問答要一題接一題往下推，不要突然冒出新概念。

## 2026-11-28 規則（她定）
- 有翻譯菜單的店（資料有 menu）地圖框一律加文件線條圖示（11-28 她不要 📖、不要底框、不要刀叉），介紹頁菜單標題也加同一個。engine.js 自動加，三張地圖都適用。菜單共用區塊 _src/lucca/real/menu_blk.py（羅馬用；威尼斯 build_venice.py 有自己一份）。
- 營業時間：網路查得到（Google 地圖／官網）就照網路，不照她貼的文字。
- 店家一句話（slogan）她給就用她的；沒給是 Claude 擬，回報時說一聲。
- 加星號（11-28）：engine.js 最後一段（applyStars、#d-star 按鈕、trip-star-<城市>，匯出整份地圖會帶 starred）。

## 她明確不要的東西（別再提）
點底圖上的 POI、行程時間自動檢查、廁所／超市、日落時間、預約待辦（用備註）、換底圖來源、立體剪紙地標（真地圖不放）、
我的行程地圖上的距離時間膠囊（她比對不出屬於哪段，11-21 刪掉）、City Walk 的「全部」按鈕、讓使用者自己改標籤文字（11-28 她決定不要）。

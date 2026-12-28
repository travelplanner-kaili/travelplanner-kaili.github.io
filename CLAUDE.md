# 義大利旅遊地圖 — 給下一個 Claude 的交接

使用者（travelplanner-kaili）用繁體中文溝通，自稱「電腦白痴」：技術步驟要一步一步、用白話講，不要丟指令給她跑。
她做 2027 義大利自助旅行的互動景點地圖，會公開分享連結（Threads）。出發前持續更新，2027 年 2 月後停止。

- 行程：羅馬 1/26–2/3（Hotel Nazionale Roma）→ 盧卡 2/3–2/5（Hotel Ilaria）→ 威尼斯 2/5–2/8（2026-12-05 她說住宿已藏好，日期可以公開；住址、車次、座位、到站時間仍然不寫）。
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
4. 如果連得到她的電腦（remote-devices 工具），把三張成品存一份備份到她電腦（盧卡真地圖版.html / 羅馬真地圖版.html / 威尼斯真地圖版.html），用 md5 核對。
   2026-12-05 起存到她 Dropbox 的旅遊資料夾（不是桌面了）；資料夾名稱含她的行程日期，**完整路徑不要寫進這個公開 repo**，問她或用 get_device_info／device_request_folder_access 找「私人\旅遊」底下羅馬威尼斯那個資料夾。備份只是她安心用，不影響網站。
5. 回報：做了什麼、哪裡要她自己看。網站更新要 1～2 分鐘，叫她看地圖下方「最新更新」時間。

## 目前狀態（2026-11-27 交接時；之後的看下一節）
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
  預設住宿是聖馬可廣場旁的「範例住宿」，不放她的民宿（安全考量）。
- 桌面資料夾（OneDrive\桌面）11-27 已連上；三張地圖每次部署後都存到桌面並用 md5 核對（device_commit_files 用新檔名的 stagedPath，同名舊路徑會讀到舊檔）。
- 隱私（11-27）：她把行蹤看得很重。威尼斯地圖顯示的天數往後推一週（2/12–2/15），拿掉車次、座位、到站時間、【這趟旅程】；
  威尼斯預設住宿是範例位置（她住 BnB，地址＝她的房間，絕對不能放）。GitHub 舊修改紀錄裡還有地址，她決定保留、不改寫。
  公開 repo 的 _src 會被看到：之後不要把她的住址、車次、座位寫進任何檔案或 commit 訊息。

## 最新狀態與待辦（2026-12-03 交接）
- 三張地圖都上線最新版（2026-12-02），桌面三個檔也同步了（md5 核對過）。規格書最後幾節「2026-11-28」「2026-11-29」「2026-12-02」是最近的改動。
- 購物店家（她一家一家給，Claude 查資料、翻菜單）：
  - 羅馬：Castroni 兩家、Raku、Il Sorpasso、Miscele e Fuoco、POMPI（特雷維店）、Armando al Pantheon（官網菜單）、Antica Birreria Peroni（官網菜單）＋次要景點特雷維噴泉地下城。
    新增羅馬店家做法：notes.py 加 _shop＋WEEK、data.json 直接加一筆（照 s_raku 複製，x/y 用 gen.py 的 proj 公式算），跑 build.py → deploy；一句話在 build_rome.py 的 SLOGAN、菜單 rome/real/menu_*.py。
  - 盧卡：Da Gastone、Osteria Parlascio、Osteria Da Rosolo（都有菜單）。做法：build_real.py 的 SHOPS（dict 直接寫，含 menu）、lucca/real/menu_*.py。
  - 威尼斯：冰淇淋 6 家（Gallonetto、Suso 本店＋分店有口味表）、Al Nono Risorto、Dal Moro's、Fried Land、Osteria Al Squero（酒單）、I Tre Mercanti、Farini、Bistrot de Venise、Trattoria Bar Pontini 等。做法：build_venice.py 的 EAT（dict），菜單 venice/real/menu_*.py／flavors.py。
- 查店家資料的順序：Google 地圖（透過她電腦 Claude App 內建瀏覽器，用 javascript_tool 讀 [role=main] 文字、點「菜單」分頁讀每個分類）→ 官網 → 網誌。她電腦沒連上時 WebFetch 可以解開 maps.app.goo.gl 短網址（302 會給店名地址），其他先用網路資料、註明「沒能核對」，連上後再核對。
- 等她：Claude 擬的店家一句話（羅馬多數、威尼斯 Vagone／Oppa／Saraceno／Zemei／Natura）她說先不改；導覽「購物」卡文字仍是暫擬。
- 介紹片（羅馬，37 秒）：_src/video/，做法見 README；配樂她自己在 IG／臉書加。

## 2026-12-05 更新（她定的購物／餐飲規則，詳見規格書「2026-12-05 晚」）
- 餐飲店：地圖框一句話後面有「Google 4.6」評分；評分和子分類都在 `_src/ratings.py`（RATING、KIND，三個城市共用）。
- 購物子分類（engine.js 最後一段 #shop-pick）：訂位餐廳／餐廳／街頭小吃／外帶／甜點／購物／其他；一家可多類（KIND 值用 list），沒分類＝其他；只顯示有店的分類。不寫進 Q&A／導覽。
- 新增店家一律：自動分類、找 Google 地圖菜單做中英對照（菜單檔：羅馬 rome/real/menu_more.py、威尼斯 venice/real/menu_more.py）、網頁來源附在相關連結、查 Google 評分加進 ratings.py。
- 查 Google 地圖用她電腦內建瀏覽器：localStorage.__G / __B 存了抓「座標、評分、時間、菜單」的腳本（`await eval(localStorage.__G)`；__B 不濾掉酒類）。
- 威尼斯渡船：兩岸座標照她給的 Google 共享地圖（TRAG_LINE），介紹頁附兩岸 Google 地圖連結。
- 隱私（12-05）：她要求連原始碼也刪掉私人行程，已改手繪原檔和 build_venice.py；任何檔案都不寫她的威尼斯真實日期、車次、座位、到站時間、住址。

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
- 加星號（11-28）：engine.js 最後一段（applyStars、#d-star 按鈕、trip-star-<城市>，匯出整份地圖會帶 starred）；按鈕下方有提示（電腦滑過、手機按下後 3.5 秒）；Q&A「可以標記想去的景點嗎？」（12-02 她定稿）。
- 購物的介紹頁不顯示「全天開放」分類標籤（11-29）。罷工查詢連 Via Libera（https://vialibera.app/，12-02 她指定）。

## 她明確不要的東西（別再提）
點底圖上的 POI、行程時間自動檢查、廁所／超市、日落時間、預約待辦（用備註）、換底圖來源、立體剪紙地標（真地圖不放）、
我的行程地圖上的距離時間膠囊（她比對不出屬於哪段，11-21 刪掉）、City Walk 的「全部」按鈕、讓使用者自己改標籤文字（11-28 她決定不要）。

## 2026-12-05 深夜
- 威尼斯地圖「我的行程」預設天數改回真實的 2/5（五）～2/8（一）（她同意；民宿地址仍不能公開，車次、座位、到站時間也照舊不寫）。
- 她要做「2027 威尼斯面具節」：活動表＋時間軸（現在哪裡在辦什麼），活動可以加入我的行程；官網 2027 活動表還沒公布（日期 1/23–2/9），先做架子，她會自己先給查到的資料（例：早上 7–10 點面具人出沒的地點）。做法討論中，見 spec 2026-12-05 深夜。

## 2026-12-06 早（已完成）
- 面具節水上表演改成她示範的寫法：「水上表演 18:45 場：怎麼去」一項，接駁船、水上巴士各一行 起 → 迄（carnival.js 的 legs、CARN.short）。
- 水上巴士加線：「水路交通」旁「主要｜外島」小按鈕；外島（3、4.1／4.2、12，綠色，預設關）；面具節模式才出現 4.1／4.2／5.1／5.2 到 Bacini 那段（紫色）。
  航線資料 _src/venice/real/vap_isle_osm.json（OSM relation，從她電腦內建瀏覽器用 api.openstreetmap.org/api/0.6/relation/<id>/full.json 抓；Overpass 常常 502 忙線，改用這個）。
- Dropbox 三張地圖已備份（md5 核對）；Project 規格書已同步。

## 梵蒂岡館內導覽（vatican/，2026-12-07）
- 原始檔 `_src/vatican/vatican.html`（工作時複製到 /home/claude/vatican/index.html 改），`python3 _src/vatican/build.py` 產生 vatican/index.html；也發佈成 claude.ai artifact（slug 4cf0b06a-5d2d-45cd-9db9-9750446b0f3d）。
- **整理展廳內容的固定做法**寫在 `_src/spec.md` 最後一節「梵蒂岡館內導覽：整理展廳內容的固定做法」：畫作解說／背景知識／本廳亮點各放什麼、本廳亮點四段排法（燭台廊 HLX 是範例）、她貼別的 AI 內容時「核實後原文照貼、只改不符藝術史的地方並逐條回報」。她說之後不用再叮嚀，照做。
- 2026-12-07 晚 改名：本廳亮點→「參觀建議」、畫作解說→「作品解析」、路線→「回到展廳」；頁籤順序 參觀建議｜背景知識｜作品解析｜回到展廳，進展廳預設開參觀建議（程式裡的代號 hl／bg／d／r 沒改）。

## 羅馬語音導覽地圖（rome-audio/，2026-12-23）
- 她要的精簡版：旅客到現場按 GPS，找到最近的語音導覽來聽。只放有音檔的景點；沒有我的行程、星期幾去、住宿。先做免費網頁版，App 以後再說。設計以「一看就會用」為優先，不要把大地圖的功能搬過來。
- `_src/rome/real/build_lite.py` 從 rome-real.html 產生（deploy.sh rome 會一起跑）；畫面在同資料夾的 lite.js、lite.css。新的一集只要加進 build_rome.py 的 AUDIO，就會自動出現；景點資料另存 rome-audio/guides.json。
- 卡片文字提到她的行程、飯店的句子會自動拿掉（TRIP），build 時會印出來。
- 使用統計：GoatCounter 匿名計數，代碼填在 build_lite.py 的 USAGE_CODE（空白＝不統計）；數字頁是 rome-audio/stats/（lite_stats.html）。只記「在羅馬／不在」，不可以送出座標。

## 每張地圖必備的三個功能（她 2026-12-28 定的規則）
- 現有的和以後新做的每張地圖都要有：**離線下載按鈕**（⬇ 存起來離線用）、**有更新時跳出提醒**（version.json）、**GPS 定位**。只有梵蒂岡導覽不做 GPS（館內沒有收訊）。
- 共用程式 `_src/shared/offline.js`，離線街道圖 `<城市>/offline-map.json`；做法和「為什麼不能直接下載底圖」見 `_src/spec.md` 最後「2026-12-28 地圖必備功能」。改了 sw.js 的存檔方式要把 VERSION 加一。
- 測離線：用 localhost 開網頁（把頁面裡 `location.protocol === "https:"` 的判斷放行），按按鈕、`context.setOffline(true)`、重新打開。

## 古羅馬廣場遊園圖（rome-forum/，2026-12-28）
- 原始檔不在這個 repo，在 Project 檔案 `rome-forum-map/src/`（stations.json 改站點、入口和文字，build.py 產生）。改完把 `rome-forum-map/web/*` 複製到 `rome-forum/` 再推，同時更新 claude.ai 的預覽頁。目錄頁還沒放連結（她要等語音稿完成再放）。

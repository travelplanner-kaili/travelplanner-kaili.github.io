"""Venice real-map version (2026-11-27): the Lucca real map (lucca-real.html, freshly built) is the template, like Rome;
Venice's data comes from the hand-drawn venice.html, the info card is Rome's (links, 小提醒, transport), plus venice_extra.js
(water-bus stops, traghetto crossings, 購物).
Coordinates: real ones from OpenStreetMap (Nominatim, looked up 2026-11-27 through her desktop browser) in coords_raw.json;
places it could not find (water-bus stops, traghetti, the Ghetto) use the hand-drawn spot through a least-squares affine
(most drawn spots are within ~50 m). The Grand Canal is OSM's centre line (canal.json): she finds her way by the canals."""
import json, re, math, subprocess, datetime as dt
from urllib.parse import urlparse
import numpy as np
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')); from ratings import RATING as _RATING, KIND as _KIND   # 2026-12-05 Google 評分

LR = '/home/claude/lucca/real/'
VR = '/home/claude/venice/'
OUT = VR + 'real/'
RH = open('/home/claude/rome/羅馬地圖.html').read()          # Rome's hand-drawn page: its drawer is reused
subprocess.run(['python3', LR + 'build_real.py'], check=True, cwd=LR, capture_output=True)
T = open(LR + 'lucca-real.html').read()
H = open(VR + 'venice.html').read()
C = json.load(open(OUT + 'coords_raw.json'))
CANAL = json.load(open(OUT + 'canal.json'))
# 2026-11-27 (her feedback: some water-bus stops sat far from the shore): real positions from OpenStreetMap (Overpass, looked up
# through her desktop browser): the ACTV stops where lines 1/2 call, and the traghetto crossings (OSM route=ferry ways).
# tr_ferrovia is not in OSM: it keeps the hand-drawn crossing.
STOP_LL = {'v_proma': [45.43888, 12.31895], 'v_ferrovia': [45.44030, 12.32130], 'v_sanstae': [45.44176, 12.33081], 'v_rmercato': [45.43944, 12.33531],
           'v_rialto': [45.43730, 12.33510], 'v_santoma': [45.43517, 12.32792], 'v_accademia': [45.43174, 12.32853], 'v_salute': [45.43118, 12.33437],
           'v_vallaresso': [45.43209, 12.33730], 'v_zaccaria': [45.43335, 12.34300], 'v_sangiorgio': [45.42947, 12.34222], 'v_zattere': [45.42913, 12.32679],
           'v_fnove': [45.44300, 12.34094]}
# 2026-12-05: both ends of each crossing from the Google My Maps she sent ("Venice Traghetti da Parada", linked from venicetraveltips.com).
TRAG_LINE = {'tr_giglio': [[45.4316051, 12.3330936], [45.430992, 12.3331726]], 'tr_sofia': [[45.4400137, 12.3342228], [45.4405252, 12.3343075]],
             'tr_toma': [[45.4353115, 12.3294466], [45.4355168, 12.3283379]], 'tr_dogana': [[45.4323538, 12.3371636], [45.4310046, 12.3362616]],
             'tr_carbon': [[45.4367763, 12.334295], [45.4371567, 12.3339281]]}
C.update(STOP_LL)
C.update({k: [round((v[0][0] + v[1][0]) / 2, 6), round((v[0][1] + v[1][1]) / 2, 6)] for k, v in TRAG_LINE.items()})   # pin in the middle of the crossing

i = H.index('const ALL = ') + len('const ALL = '); ALL = json.loads(H[i:H.index(';\n', i)])
WEEK = json.loads(H[H.index('const WEEK = ') + 13:H.index(', WEEK_PREFIX', H.index('const WEEK = '))])
VAPL = {v['id']: v for v in json.loads(H[H.index('const VAP_LABELS = ') + 19:H.index(';\n', H.index('const VAP_LABELS = '))])}
SHOPL = {v['id']: v for v in json.loads(H[H.index('const SHOP_LABELS = ') + 20:H.index(';\n', H.index('const SHOP_LABELS = '))])}
SHOP_PATHS = re.findall(r'<path class="st-band" d="([^"]+)"', H)   # same order as the shop entries
SHOP_IDS = [a['id'] for a in ALL if a['cat'] == 'shop']
assert len(SHOP_PATHS) == len(SHOP_IDS) == 5
A = {a['id']: a for a in ALL}

_ACTV_TT = ['水上巴士官方時刻表（ACTV，每條線可下載 PDF）', 'https://avm.avmspa.it/it/content/orari-servizio-di-navigazione-0']   # 2026-12-06 her link
# ---- privacy (2026-11-27 / 2026-12-05): she asked not to expose where she is. The public map shows 2/12–2/15; her real trip
# details were scrubbed from the hand-drawn source itself on 2026-12-05 (she keeps them herself), so nothing private is written here.
for id in ('tr_dogana', 'tr_giglio', 'v_ferrovia'):
    A[id]['remind'] = [x for x in A[id]['remind'] if not x.startswith('【這趟旅程】')]
# 2026-12-05 her text: how to get from the station to the main places (shown as 看點 in the station card)
A['station']['remind'] = [x.replace('或步行約 40～50 分鐘', '或步行約 27 分鐘').replace('從聖馬可走到火車站約 40～50 分鐘', '從聖馬可走到火車站約 27 分鐘') for x in A['station']['remind']]   # match her walking time
A['station']['tips'] = ['往聖馬可廣場：步行 27 分鐘（2 公里）；水上巴士 1、2、4.1、5.1、N 線 18 分鐘。',
                        '往里亞托橋：步行 21 分鐘（1.6 公里）；水上巴士 1、2、N 線 19 分鐘。',
                        '往學院橋：步行 25 分鐘（1.9 公里）；水上巴士 1、2、N 線 21 分鐘。',
                        '往麗都島（Lido）：水上巴士 1、2（季節性）、5.1、5.2、N 線，不到一小時。',
                        '往穆拉諾島（Murano）：水上巴士 3、4.2、N 線 17 分鐘。']
# ---- 2026-12-05 her ask: check the traghetti against the shared Google My Map; both ends get a Google Maps link ----
_GM = lambda ll: 'https://www.google.com/maps/search/?api=1&query=%s,%s' % (ll[0], ll[1])
_TRAG_MAP = ['渡船位置與時間（Google 共享地圖 Venice Traghetti da Parada）', 'https://www.google.com/maps/d/viewer?mid=1wvA7oCvmuNUqkSodr26iIDJLztWLbDw']
_TRAG_ART = ['Cheapest gondola ride in Venice（Venice Travel Tips）', 'https://www.venicetraveltips.com/cheapest-gondola-ride-venice/']
_TEND = {'tr_dogana': ('聖馬可這側碼頭（San Marco Vallaresso 旁）', '海關角這側碼頭（Dorsoduro）'), 'tr_giglio': ('聖馬可這側碼頭（百合聖母）', 'Dorsoduro 這側碼頭（San Gregorio）'),
         'tr_toma': ('聖馬可這側碼頭（Ca’ Garzon）', '聖保羅這側碼頭（聖托馬）'), 'tr_carbon': ('聖馬可這側碼頭（Riva del Carbon）', '聖保羅這側碼頭（Riva del Vin）'),
         'tr_sofia': ('聖保羅這側碼頭（里亞托市場）', '卡納雷吉歐這側碼頭（聖索菲亞）')}
_THRS = {'tr_dogana': (['每日 09:00–18:00'], ['09:00–18:00'] * 7), 'tr_giglio': (['每日 09:00–18:00'], ['09:00–18:00'] * 7),
         'tr_toma': (['週一至五 08:30–19:00', '週六、日、假日 09:00–18:30'], ['08:30–19:00'] * 5 + ['09:00–18:30'] * 2),
         'tr_carbon': (['週一至五 09:00–12:00', '週六、日、假日停駛'], ['09:00–12:00'] * 5 + ['', '']),
         'tr_sofia': (['週一至五 08:30–19:00', '週六、日、假日 09:00–18:00'], ['08:30–19:00'] * 5 + ['09:00–18:00'] * 2)}
for _id, (_h, _w) in _THRS.items():
    _a = A[_id]
    _a['hours'] = _h + ['（Google 共享地圖 Venice Traghetti da Parada 的資料，現場碼頭木樁上通常貼有時刻表，以現場為準）']; WEEK[_id] = _w
    _a['links'] = [['%s・Google 地圖' % _TEND[_id][k], _GM(TRAG_LINE[_id][k])] for k in (0, 1)] + [_TRAG_MAP, _TRAG_ART]
    _a['remind'] = [x for x in _a['remind'] if '14:00 準時收班' not in x]
    _a['remind'] = [x.replace('比海關渡船開得久（冬季到 17:00），但離聖馬可廣場遠一點', '離聖馬可廣場遠一點') for x in _a['remind']]
A['tr_dogana']['when'] = '從聖馬可過去看安康聖母大殿、海關角。'
A['tr_carbon']['when'] = '平日上午（09:00–12:00），週末不開。'
A['tr_sofia']['name'] = '渡船・聖索菲亞（最美）'   # her: 這個航段註明最美
A['tr_sofia']['feature'] = '【最美航段】從聖索菲亞碼頭出發，途經聖保羅區的里亞托市場，到達卡納雷吉歐區，距離新街僅幾步之遙的這段旅程。途中有美麗的黃金宮和佩薩羅宮。'
A['tr_ferrovia']['remind'] = A['tr_ferrovia']['remind'] + ['Google 共享地圖 Venice Traghetti da Parada 沒有列這條，可能已經沒開，出發前再確認。']
for _id in list(_THRS) + ['tr_ferrovia']: A[_id]['tips'] = ['站著搭的公共貢多拉（traghetto），兩位船夫划槳，橫渡大運河約 5 分鐘，一船最多約 10 人；比觀光貢多拉（白天約 €90、晚上約 €110）便宜很多。', '推薦文建議傍晚搭，夕陽照在兩岸宮殿上最漂亮。']
# 2026-12-05 her rule: a sight that is free to enter and only charges for some parts counts as a free sight (like St Peter's in Rome)
A['sangiorgio']['cat'] = 'free'; A['sangiorgio']['pl'] = '免費（鐘樓約 €8）'
# 2026-12-05 her notes for people with an opera ticket (checked against teatrolafenice.it FAQ: admission 45 min before, free cloakroom,
# intermission bells, last-minute tickets, under-4s); her own seat and show time are left out (public map)
A['fenice']['remind'] = A['fenice'].get('remind', []) + [
  '看歌劇：開演前 45 分鐘開放入場（官網）；要在現場取票的話，官網建議至少提早 30 分鐘到。',
  '看歌劇：準時開演、門關上後，遲到通常要等第一幕結束的中場休息才能入座，不要壓線到。',
  '看歌劇：憑歌劇票就能看一樓池座（Platea）和劇院大廳；開演前或中場可以上二樓的阿波羅廳（Sale Apollinee）和休息廳逛逛，吧台飲料自費。',
  '看歌劇：有免費寄物處，可以寄外套和包包；官網規定外套、衣物不能放在欄杆、椅背或空位上。',
  '看歌劇：中場休息結束前 10 分鐘、5 分鐘會響鈴提醒回座（官網）。',
  '看歌劇：白天觀光的語音導覽行程、瑪麗亞・卡拉絲紀念展室、別人的包廂，看歌劇時不開放參觀，想看要另外買白天的參觀票。',
  '看歌劇：開演前 1 小時，還有空位的話可能會賣最後一分鐘的優惠票；4 歲以下兒童不能進觀眾席（官網）。']
A['fenice']['links'] = A['fenice'].get('links', []) + [['看歌劇須知（鳳凰歌劇院官網）', 'https://teatrolafenice.it/en/faq/acquisto']]
# 2026-12-06 her mass times, checked against the basilica's own 「Servizi liturgici」 page (official wins: adoration is Thursday,
# the rosary is every day Mon–Sat, Lauds 07:40, free entry for prayer by the Porta dei Fiori)
# 2026-12-06 she: put the mass items in one fold-out block, laid out to be easy to read (table / list / steps) instead of 7 bullets
A['sanmarco']['fold'] = dict(
  title='彌撒與祈禱：時間、差別、怎麼參加',
  intro='參加彌撒或祈禱免費，從北側小獅廣場（Piazzetta dei Leoncini）的「花門」（Porta dei Fiori）進去，不用排付費觀光的隊伍。教堂每天 07:30–19:30 開放祈禱。',
  img='data:image/jpeg;base64,' + __import__('base64').b64encode(open(OUT + 'porta_fiori.jpg', 'rb').read()).decode(),   # 2026-12-06 her floor plan
  img_alt='聖馬可大教堂平面圖，紅色箭頭指著花門（Porta dei Fiori）', img_cap='紅色箭頭就是花門：在教堂北側、小獅廣場那一面（不是正面的大門）。',
  head=['時間', '週一至週六', '週日、宗教節日'],
  rows=[['07:40', '晨禱（Nicopeia 祭壇）', '—'],
        ['08:00', '彌撒（Nicopeia 祭壇）', '彌撒（中殿）'],
        ['10:00', '彌撒（Nicopeia 祭壇）', '莊嚴彌撒，唱詩班演唱（中殿）'],
        ['12:00', '—', '管風琴彌撒（中殿）'],
        ['17:00', '聖體朝拜（只有週四）', '—'],
        ['17:45', '晚禱', '晚禱與聖體降福（Nicopeia 祭壇）'],
        ['18:15', '玫瑰經', '—'],
        ['18:45', '彌撒（週六在中殿）', '彌撒（中殿）']],
  note='時間照官網「Servizi liturgici」頁；節日和特別禮儀會調整，去之前再確認。',
  defs=[['彌撒（S. Messa）', '完整的禮拜，有讀經和聖體聖事。'],
        ['莊嚴彌撒（Messa Solenne）', '週日 10:00，聖馬可唱詩班（Cappella Marciana）唱聖樂，最隆重，時間也最長。'],
        ['管風琴彌撒（Messa d\'Organo）', '週日 12:00，配管風琴聖樂。'],
        ['晨禱（Lodi）、晚禱（Vespri）', '念聖經、聖詠和祈禱，不是完整彌撒，比較短、安靜。'],
        ['玫瑰經（Rosario）', '大家一起念聖母經、默想的祈禱，節奏固定。'],
        ['聖體降福（Benedizione Eucaristica）', '接在晚禱後面，向聖體致敬、領受降福。']],
  more=[['想聽唱詩班或管風琴', ['週日 10:00 莊嚴彌撒：由聖馬可唱詩班（Cappella Marciana）演唱，想聽合唱、唱詩，這場最有代表性。',
                             '週日 12:00 管風琴彌撒：以管風琴聖樂為主，想聽管風琴，這場最直接。',
                             '其他時段的彌撒和晨禱、晚禱，有時也會有吟唱、聖詠或簡單伴奏，只是不像這兩場是以唱詩班或管風琴為主的專場。']]],
  steps=['從花門進去，不要排付費觀光的隊伍。',
         '開始前 10～15 分鐘進去坐好；儀式進行中不要走動或拍照。',
         '彌撒大約 1 小時，進行中不能隨意進出；先上好洗手間，後面的行程留足時間。',
         '穿著端莊（不露肩、不穿短褲短裙），進去脫帽、手機調靜音。',
         '不是天主教徒的話，坐在位子上安靜參與、跟著大家起立坐下就好；領聖體（Comunione）是天主教友的儀式，不領的人留在座位上安靜祈禱。'])
A['sanmarco']['links'] = (A['sanmarco'].get('links') or []) + [['彌撒與禮儀時間（聖馬可大教堂官網）', 'https://www.basilicasanmarco.it/calendario-liturgico/servizi-liturgici/']]
for _a in ALL:
    if _a['cat'] == 'vap': _a['links'] = (_a.get('links') or []) + [_ACTV_TT]
for a in ALL: a.pop('rows', None)   # the hand-drawn label rows (not used on the real map)
_left = re.findall(r'2/[5-8](?!\d)|號位|這趟旅程', re.sub(r'data:image/[^"]*', '', json.dumps(ALL, ensure_ascii=False))); assert not _left, _left   # (image data skipped)

# drawn x,y → lat,lng (least squares on well-known landmarks)
CORE = ['sanmarco', 'ducale', 'piazza', 'campanile', 'sospiri', 'rialto', 'accademia', 'salute', 'guggenheim', 'sangiorgio', 'frari', 'sanrocco',
        'fenice', 'bovolo', 'mercato', 'pontacc', 'dogana', 'acquaalta', 'zanipolo', 'miracoli', 'correr', 'cadoro', 'grimani', 'oriente',
        'scalzi', 'costituzione', 'station', 'proma']
M = np.linalg.lstsq(np.array([[A[k]['x'], A[k]['y'], 1] for k in CORE]), np.array([C[k] for k in CORE]), rcond=None)[0]
def aff(x, y): v = np.array([x, y, 1]) @ M; return [round(float(v[0]), 6), round(float(v[1]), 6)]
KM = [111320, 111320 * math.cos(math.radians(45.435))]
def dist(p, q): return math.hypot((p[0] - q[0]) * KM[0], (p[1] - q[1]) * KM[1])
_p0, _p1 = aff(0, 0), aff(1000, 0); UNIT_M = dist(_p0, _p1) / 1000

LL = {}
for a in ALL:
    LL[a['id']] = C[a['id']] if a['id'] in C else aff(a['x'], a['y'])
def _on_canal(p):
    best = None
    for q, r in zip(CANAL, CANAL[1:]):
        ax, ay = (q[1] - p[1]) * KM[1], (q[0] - p[0]) * KM[0]; bx, by = (r[1] - p[1]) * KM[1], (r[0] - p[0]) * KM[0]
        dx, dy = bx - ax, by - ay; t = max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy or 1)))
        x, y = ax + t * dx, ay + t * dy; dd = math.hypot(x, y)
        if best is None or dd < best[0]: best = (dd, [round(p[0] + y / KM[0], 6), round(p[1] + x / KM[1], 6)])
    return best
BRIDGES = ['rialto', 'pontacc', 'scalzi', 'costituzione']
for _b in BRIDGES:
    _d, _p = _on_canal(LL[_b]); assert _d < 60, (_b, _d); LL[_b] = _p

def lab_of(a):
    # the drawn label corner; when the real spot is far from where it was drawn (> 60 m), move the label with it
    pin = aff(a['x'], a['y']); off = [LL[a['id']][0] - pin[0], LL[a['id']][1] - pin[1]] if dist(pin, LL[a['id']]) > 60 else [0, 0]
    lab = {}
    for key, (x, y) in {'l': ('lx', 'ly'), 'u': ('ux', 'uy'), 'n': ('nx', 'ny')}.items():
        if a.get(x) is not None: p = aff(a[x], a[y]); lab[key] = [round(p[0] + off[0], 6), round(p[1] + off[1], 6)]
    return lab

DROP = {'x', 'y', 'lx', 'ly', 'ux', 'uy', 'nx', 'ny', 'rows', 'H', 'Hs', 'hl', 'pl', 'fromBase', 'gq', 'cross', 'pass_', 'site'}
spots, GQ = [], {}
for a in ALL:
    t = {k: v for k, v in a.items() if k not in DROP}
    if a.get('pass_'): t['pass'] = a['pass_']
    if a.get('site'): t['site'] = [urlparse(a['site']).netloc.replace('www.', ''), a['site']]
    if a.get('pl'): t['sPrice'] = a['pl']
    if a.get('hl') and a['id'] not in WEEK: t['sHours'] = a['hl']
    if a['cat'] == 'shop': t.update(cat='open', tier='購物', shop=True, shopStreet=True, cold=True)
    if a['cat'] == 'vap': t['tier'] = None
    lab = lab_of(a)
    if lab: t['lab'] = lab
    if a.get('gq'): GQ[a['id']] = a['gq'] + ', Venezia'
    spots.append(t)
# default lodging = an EXAMPLE spot near Piazza San Marco, not hers (2026-11-27: she stays at a B&B — the address is her room,
# too dangerous on a public map). People set their own with 改成我的住宿 (kept only in their browser).
spots.append(dict(id='hotel', cat='base', name='範例住宿（聖馬可廣場）', latin='範例位置', mapName='HOTEL', sPrice='範例住宿',
                  feature='這是範例位置，方便看各景點從市中心走過去要多久。點「改成我的住宿」換成你自己的住宿，只會存在你自己的瀏覽器。'))
LL['hotel'] = [45.43430, 12.33810]; GQ['hotel'] = 'Piazza San Marco, Venezia'
# 2026-11-27: from her picture 「從聖露西亞車站散步到聖馬可廣場」 — places to eat rated 4.5+ on Google (Cantina Do Mori 4.4 left out;
# DESPAR, Fried Land, Pastificio Rizzo had no rating), and the sights spread over the tiers. Positions: Google Maps / OSM (her browser).
# Each shop has a slogan for its box (her rule: a name alone says nothing). Replaces the 「test」 placeholder shop.
_GH = '（Google 地圖資料）'
_GEL = ['威尼斯冰淇淋推薦（Monica in Europe）', 'https://monicaineurope.com/italy-venice-gelato/']
_VTT = ['Best gelato in Venice（Venice Travel Tips）', 'https://www.venicetraveltips.com/best-gelato-in-venice/']   # 2026-12-05 her article, 7 shops
EAT = [
  dict(id='s_vagone', ll=[45.4418996, 12.3220173], name='Trattoria Il Vagone', latin='Trattoria Il Vagone', slogan='車站旁人氣小館',
       feature='聖露西亞火車站附近的義大利家常小館，Google 評分 4.6。', tips=['離火車站走路幾分鐘，剛到威尼斯或要離開前順路吃一頓。'],
       when='剛到或要離開威尼斯時。', week=['12:00–23:00'] * 7, hours=['每日 12:00–23:00', _GH], price='一人約 €20–30（Google 地圖）', sPrice='€20–30'),
  dict(id='s_oppa', ll=[45.4421384, 12.3217142], name='Oppa 韓式中式料理', latin='Oppa Ristorante coreano e cinese', slogan='韓式・中式料理',
       feature='火車站附近的韓國、中式餐廳，Google 評分 4.5。吃膩義大利菜時的選擇。', tips=['想吃米飯、熱湯時可以來。'],
       when='吃膩義大利菜的時候。', week=None, hours=['營業時間請看 Google 地圖'], price='一人約 €10–20（Google 地圖）', sPrice='€10–20'),
  dict(id='s_suso', ll=[45.4377263, 12.3374098], name='Suso 冰淇淋（本店）', latin='Gelatoteca Suso', slogan='口味超多冰淇淋',
       feature='里亞托橋旁小巷裡（Sotoportego de la Bissa）的人氣冰淇淋店，只有威尼斯有。口味二十多種、可以免費試吃，也賣自家做的蛋糕、餅乾和巧克力。Google 評分 4.6。',
       tips=['推薦招牌「雙焦糖」（甜但不膩）；芒果口味偏酸。', '本店常大排長龍，可以走約 3 分鐘到分店（Salizada San Giovanni Grisostomo），人比較少。', '店裡沒有內用座位，附近的 Sant\'Antonio 橋可以拍運河。'],
       when='逛里亞托橋一帶時。', week=['10:00–23:00'] * 7, hours=['每日 10:00–23:00（推薦文資料）'],
       price='一球 €2.5、兩球 €4、三球 €5.9、四球 €6.9；加鮮奶油或換巧克力甜筒 +€0.5，部分口味另加價（推薦文資料）', sPrice='一球 €2.5', links=[_GEL]),
  dict(id='s_saraceno', ll=[45.4379258, 12.3352382], name='Ristorante Caffè Saraceno', latin='Ristorante Caffè Saraceno', slogan='里亞托運河邊餐廳',
       feature='里亞托橋旁大運河邊的餐廳，Google 評分 4.6。', tips=['想坐運河邊的位子，早一點去或先訂位。'],
       when='逛完里亞托橋，坐下來吃一頓。', week=['08:00–24:00'] * 7, hours=['每日 08:00–24:00', _GH], price='一人約 €20–70（Google 地圖）', sPrice='€20–70'),
  dict(id='s_zemei', ll=[45.4379089, 12.3329955], name='Ostaria dai Zemei', latin='Ostaria dai Zemei', slogan='威尼斯小點 cicchetti',
       feature='里亞托橋西邊（聖保羅區）的小酒館，Google 評分 4.5，站著點幾樣威尼斯小點（cicchetti）配一杯酒。', tips=['週二休息；週六、日到 19:00。'],
       when='逛里亞托市場一帶時，當點心或簡單一餐。', week=['09:00–20:30', '', '09:00–20:30', '09:00–20:30', '09:00–20:30', '09:00–19:00', '09:00–19:00'],
       hours=['週一、三至五 09:00–20:30', '週六、日 09:00–19:00', '週二休', _GH], price='一人約 €10–20（Google 地圖）', sPrice='€10–20'),
]
from menu_nono import MENU as _NONO_MENU, MENU_NOTE as _NONO_NOTE
from menu_tremercanti import MENU as _TM_MENU, MENU_NOTE as _TM_NOTE
from menu_squero import MENU as _SQ_MENU, MENU_NOTE as _SQ_NOTE
from menu_friedland import MENU as _FL_MENU, MENU_NOTE as _FLM_NOTE
from menu_dalmoro import MENU as _DM_MENU, MENU_NOTE as _DM_NOTE
import menu_more as _MM   # 2026-12-05 her rule: every eating place gets a menu
import menu_testo as _TESTO   # 2026-12-05
import menu_gelato2 as _G2   # 2026-12-05 gelato shops from venicetraveltips.com, menus from Google Maps
from flavors import GALLONETTO as _FL_GAL, SUSO as _FL_SUSO, FLAV_NOTE as _FL_NOTE   # gelato flavors from the article (2026-11-27)   # her menu photo, Italian / English / 中文 (2026-11-27)
# 2026-11-27: the five gelato shops from the article she sent (monicaineurope.com/italy-venice-gelato); Suso is above
EAT += [
  dict(id='s_gallonetto', ll=[45.4372522, 12.3393132], name='Gallonetto 冰淇淋', latin='Gelateria Gallonetto', slogan='被說最好吃冰淇淋',
       feature='聖馬可廣場北邊 Salizada San Lio 上的冰淇淋店，常被稱為威尼斯最好吃的冰淇淋之一，Google 評分 4.9。', 
       tips=['推薦草莓（天然、偏酸，像台灣的雪酪）和焦糖（濃郁滑順）。', '不會講義大利文也沒關係，店員很有耐心，用手指就可以點。', '也有冰沙（granita）和奶昔（frappé）。', '另一篇推薦開心果、絲綢起司（stracciatella）、提拉米蘇；甜筒可以要求內層塗黑巧克力或滾堅果碎。沒有座位，尖峰至少排 10 分鐘。'],
       when='聖馬可廣場和里亞托之間散步時。', week=['11:00–23:00'] * 7, hours=['每日 11:00–23:00（推薦文資料）'],
       price='一球 €1.6、兩球 €2.5、三球 €3.5；加鮮奶油或巧克力醬另計，可以刷卡（推薦文資料）', sPrice='一球 €1.6', links=[_GEL, _VTT]),
  dict(id='s_natura', ll=[45.4401139, 12.3366705], name='Gelato di Natura（聖使徒廣場店）', latin='Gelato di Natura – Campo Santi Apostoli', slogan='在地人推薦冰淇淋',
       feature='在地人推薦的冰淇淋連鎖店，店內裝潢漂亮、價格便宜。威尼斯有好幾家分店，這家在聖使徒廣場（十二使徒橋旁），Google 評分 4.5。',
       tips=['朋友推薦提拉米蘇和水果口味。', '其他分店：聖雅各伯廣場（Campo San Giacomo dell\'Orio）、聖瑪利亞福爾摩沙廣場、聖馬可廣場旁。'],
       when='從火車站走往里亞托時順路。', week=None, hours=['營業時間請看 Google 地圖'], price='價格便宜（推薦文資料）', sPrice=None, links=[_GEL]),
  dict(id='s_amorino', ll=[45.4387078, 12.3343289], name='Amorino 冰淇淋', latin='Amorino', slogan='不限口味冰淇淋',
       feature='義大利連鎖冰淇淋「小天使」，店員會把冰淇淋堆成玫瑰花瓣的樣子，很好拍。在里亞托橋西邊的 Ruga Vecchia San Giovanni 上。',
       tips=['依份量大小算錢，口味可以隨便混，選幾種都可以。'],
       when='逛里亞托市場一帶時。', week=['12:00–23:00'] * 5 + ['11:00–23:00', '11:00–23:00'], hours=['週一至五 12:00–23:00', '週六、日 11:00–23:00（推薦文資料）'],
       price='依份量計價（推薦文資料）', sPrice=None, links=[_GEL]),
  dict(id='s_grom', ll=[45.4413385, 12.321211], name='GROM 冰淇淋（火車站店）', latin='GROM – Stazione Santa Lucia', slogan='天然連鎖冰淇淋',
       feature='義大利連鎖冰淇淋，強調天然食材、不加人工香料和色素，品質穩定不踩雷。這家在聖露西亞火車站裡，Google 評分 4.6。',
       tips=['剛到或要離開威尼斯時順便吃。', '另一家分店在聖巴拿巴廣場（Campo San Barnaba）。'],
       when='進出火車站時。', week=None, hours=['營業時間請看 Google 地圖'], price='依店家公告', sPrice=None, links=[_GEL]),
]
EAT.append(  # 2026-11-27 she asked to add it (Google 4.2; her own pick, so outside the 4.5 rule)
  dict(id='s_nono', ll=[45.4397051, 12.3313417], name='Al Nono Risorto', latin='Osteria Trattoria Al Nono Risorto', slogan='CP值高好餐廳',
       feature='里亞托市場西邊小巷裡（Sotoportego de Siora Bettina）的老餐館，菜單上寫「1870 年起的老店」。披薩、手工麵和威尼斯菜都有，Google 評分 4.2。',
       tips=['入座費（coperto）每人 €2.50；披薩加料每樣 €1.50，加冷切肉 €3。', '菜單上標 * 的海鮮可能是冷凍的（店家自己註明）。',
             'Google 地圖上還有兩組套餐：€29（海鮮義大利麵＋威尼斯式墨魚配玉米糕）、€26（千層麵＋烤牛排配馬鈴薯）。'],
       when='逛里亞托市場一帶時，吃午餐或晚餐。', week=['12:00–15:00、18:00–23:00'] * 5 + ['12:00–22:30', '12:00–22:30'],
       hours=['週一至五 12:00–15:00、18:00–23:00', '週六、日 12:00–22:30', _GH], price='一人約 €20–30（Google 地圖）', sPrice='€20–30',
       links=[['Al Nono Risorto 食記（Monica in Europe）', 'https://monicaineurope.com/venice-al-nono-risorto/']]))
EAT.append(  # 2026-11-27 her pick: article monicaineurope.com/venice-dal-moros-freshpastatogo + the brand's site menu
  dict(id='s_dalmoro', ll=[45.436192, 12.339795], name="Dal Moro's 外帶義大利麵", latin="Dal Moro's Fresh Pasta To Go", slogan='好吃外帶義麵',
       feature='很有名的手工義大利麵外帶店（Google 評分 4.6），在聖瑪利亞福爾摩沙廣場附近的小巷（Calle de la Casseleria）。只外帶、沒有內用，從窗戶看得到裡面做麵。',
       tips=['買了坐在河邊或橋邊吃，是威尼斯流行的吃法；比餐廳便宜，也省掉入座費。', '熱門時段排隊會排到把巷子堵住，避開正中午比較好。',
             '份量很夠，兩個人吃一份也可以。', '網誌心得：麵很有嚼勁，但 2 號培根蛋黃口味覺得普通。'],
       when='聖馬可廣場和里亞托之間散步時，買午餐帶著走。', week=['12:00–18:00'] * 7, hours=['每日 12:00–18:00', _GH],
       price='一人約 €10–20（Google 地圖）', sPrice='€10–20',
       links=[["Dal Moro's 食記（Monica in Europe）", 'https://monicaineurope.com/venice-dal-moros-freshpastatogo/']]))
EAT.append(  # 2026-11-27 she: Suso has two shops (her Google Maps link)
  dict(id='s_suso2', ll=[45.4389856, 12.3371667], name='Suso 冰淇淋（分店）', latin='Suso – Salizada San Giovanni Grisostomo', slogan='口味超多冰淇淋',
       feature='Suso 的第二家店，在里亞托橋北邊的 Salizada San Giovanni Grisostomo，離本店走路約 3 分鐘，Google 評分 4.6。口味和本店一樣。',
       tips=['本店排隊太長時來這裡，人比較少（Google 評論）。', '推薦招牌「雙焦糖」；開心果、榛果也常被推薦。'],
       when='逛里亞托橋一帶時。', week=['09:30–22:30'] * 7, hours=['每日 09:30–22:30', _GH],
       price='同本店（一球約 €2.5，推薦文資料）', sPrice='一球 €2.5', links=[_GEL]))
EAT += [  # 2026-11-27 her list (text and hours as she gave them)
  dict(id='s_bistrot', ll=[45.4355689, 12.3364874], name='Bistrot de Venise', latin='Bistrot de Venise', slogan='貴貴米其林',
       feature='聖馬可廣場和里亞托之間 Calle dei Fabbri 上的米其林推薦餐廳，價位高，Google 評分 4.6。', tips=['價位高，想好好吃一頓、慶祝時再來；建議先訂位。'],
       when='想吃一頓好的晚餐時。', week=['12:00–14:40、18:00–23:00'] * 7, hours=['每日 12:00–14:40、18:00–23:00', _GH], price='一人超過 €100（Google 地圖）', sPrice='€100+'),
  dict(id='s_friedland', ll=[45.4423503, 12.3324272], name='Fried Land', latin='Fried Land / fresh pasta to go', slogan='外帶炸物店',
       feature='卡納雷吉歐區巷子裡的外帶小店，主打炸海鮮和現煮義大利麵，份量足、價格親民，Google 評分 4.5。',
       tips=['炸魷魚圈、小魚、蝦子、沙丁魚都受稱讚，麵衣薄脆，擠檸檬汁更清爽；墨魚麵、培根蛋麵也有人推。',
             '一份約 €7.5–9，一人一份或兩人合點就很飽，適合買來當宵夜。',
             '幾乎沒有座位，用紙杯或外帶盒出餐，可以邊走邊吃或坐運河邊吃；店員親切。',
             '口味偏道地義式：有人覺得麵偏硬、蒜味淡；炸蝦是連頭帶殼一起炸。',
             '在運河邊吃要小心海鷗和鴿子搶食。'],
       when='想吃宵夜或簡單外帶時。', week=['11:00–21:00'] * 7, hours=['每日 11:00–21:00', _GH], price='炸物 €4–11、麵 €7.5–9、沙拉 €7（菜單照片）', sPrice='€4–11',
       links=[['威尼斯美食總整理（Monica in Europe）', 'https://monicaineurope.com/venice-food-guides/'],
              ['Fried Land 評論（Tripadvisor）', 'https://www.tripadvisor.com.tw/Restaurant_Review-g187870-d7224041-Reviews-Fried_Land-Venice_Veneto.html']]),
]
EAT.append(  # 2026-11-27 her pick; slogan hers, details from her pasted summary + Google Maps
  dict(id='s_squero', ll=[45.4301018, 12.3261331], name='Osteria Al Squero', latin='Osteria Al Squero', slogan='2歐威尼斯小點',
       feature='多爾索杜羅區聖特羅瓦索運河邊的小酒館，以便宜好吃的威尼斯小點 cicchetti 出名，對面就是修貢多拉的造船廠（Squero di San Trovaso）。Google 評分 4.7。',
       tips=['玻璃櫃裡每天有幾十種 cicchetti（麵包片配南瓜泥、莫札瑞拉配帕瑪火腿、青醬起司番茄、海鮮、鹹魚醬等），一塊約 €1.5–2.5，部分可以請店家加熱。',
             '配一杯 Spritz 或在地葡萄酒（單杯 €3–6.5），一人約 €10–20。',
             '店小座位少，大家多半拿著吃的喝的站在運河邊，看對面修貢多拉船。',
             '下午到傍晚人最多（週三至五、週六下午）；不接受訂位，現場排隊點。',
             '在運河邊吃要小心海鷗搶食。'],
       when='逛學院美術館一帶時，下午點心或傍晚小酌。',
       week=['10:00–20:30'] * 5 + ['10:00–15:00', ''], hours=['週一至五 10:00–20:30', '週六 10:00–15:00', '週日休', _GH],
       price='cicchetti 一塊約 €1.5–2.5；一人約 €10–20（Google 地圖）', sPrice='€10–20',
       links=[['Osteria Al Squero 評論（Tripadvisor）', 'https://www.tripadvisor.com.tw/Restaurant_Review-g187870-d3226055-Reviews-Osteria_Al_Squero-Venice_Veneto.html']]))
EAT.append(  # 2026-11-27 her pick (「早午餐店推薦」), details from her text; hours from Google Maps (her rule)
  dict(id='s_farini', ll=[45.4375254, 12.33825], name='Farini', latin='Farini', slogan='大家都推的佛卡夏',
       feature='平價、快速、從早開到晚的烘焙坊，賣切片披薩（pizza al taglio）、佛卡夏、可頌和咖啡，是早餐、早午餐或快速簡餐的好選擇。這家（Calle Seconda de la Fava）最熱門，附近還有兩家分店。Google 評分 4.4。',
       tips=['店內有廁所，沒有管制，臨時找不到廁所可以來借。',
             '切片披薩是羅馬式厚片、發酵久、口感蓬鬆，一片約 €4.90–5.40 起；也有夾餡佛卡夏。',
             '可頌約 €1.80 起，配卡布奇諾或濃縮咖啡；也有開心果可頌、提拉米蘇（約 €5.10）。',
             '櫃檯點餐、不接受訂位；座位多是高腳椅或站著吃，尖峰時段很擠，適合趕行程、省預算。'],
       when='早餐、早午餐，或逛里亞托一帶時快速吃一頓。', week=['07:30–22:00'] * 7, hours=['每日 07:30–22:00', _GH],
       price='一人約 €1–10（Google 地圖）', sPrice='€1–10',
       links=[['Farini 威尼斯官方菜單（San Lio 店）', 'https://farini.com/en/menu/venice/san-lio/']]))
EAT.append(  # 2026-11-28 her pick (「手工提拉米蘇店推薦」); hours from Google Maps
  dict(id='s_tremercanti', ll=[45.436285, 12.339373], name='Tiramisù – I Tre Mercanti', latin='Tiramisù - I Tre Mercanti', slogan='手工提拉米蘇店',
       feature='威尼斯每家手工提拉米蘇都有自己的風味，但這家是最好吃的一間！許多旅客公認的必吃名店，Google 評分 4.5（5,200 多則評論）。',
       tips=['馬斯卡彭起司層綿密濃郁、入口即化，底下的手指餅乾濕潤、有咖啡可可香；表面可可粉微苦，甜度平衡不膩。',
             '除了經典原味，每天還輪流有開心果等特殊口味。',
             '透明櫥窗看得到師傅現場製作；店小，多半站著吃或外帶。',
             '下午容易排隊，避開尖峰或早點去。'],
       when='聖馬可廣場和里亞托之間散步時，下午點心。', week=['11:00–18:30'] * 7, hours=['每日 11:00–18:30', _GH],
       price='依店家公告', sPrice=None))
EAT.append(  # 2026-11-28 her pick (slogan hers); written from the Monica in Europe article she sent; hours from Google Maps
  dict(id='s_pontini', ll=[45.4440018, 12.325357], name='Trattoria Bar Pontini', latin='Trattoria Bar Pontini', slogan='河邊預約餐廳',
       feature='尖塔橋旁卡納雷吉歐運河邊的餐廳，戶外座位在河景第一排，看得到貢多拉和來往的船；面朝西邊，傍晚可以看粉紅色的日落。海鮮、義大利麵很多選擇，有單點也有套餐。Google 評分 4.4。',
       tips=['常常客滿，尤其戶外座位：一定要先打電話訂位（+39 041 714123），或順路經過時現場預約隔天的位子，可以指定戶外區。',
             '網誌點的菜：海鮮拼盤 Sea Food Platter €30（醋漬沙丁魚、鱈魚泥、扇貝、煙燻鮭魚、花枝、蝦，還附一大盤炸海鮮）；番茄大蝦麵 Spaghetti alla busera €16；番茄海鮮麵 Spaghetti allo scoglio €15（淡菜、蛤蜊多）；手工提拉米蘇 €8（很大份，建議兩三人分）。',
             '網誌作者說這家是她在威尼斯吃過最好吃的海鮮義大利麵。',
             '點完餐會先送麵包籃；開胃酒可以點 Aperol Spritz。',
             '亞洲客人很多。'],
       when='傍晚看日落吃晚餐（記得先訂位）。', week=['07:30–22:30', '', '07:30–22:30', '07:30–22:30', '07:30–22:30', '07:30–22:30', '10:00–22:30'],
       hours=['週二至六 07:30–22:30', '週日 10:00–22:30', '週一休', _GH], price='一人約 €20–30（Google 地圖）', sPrice='€20–30',
       links=[['Trattoria Bar Pontini 食記（Monica in Europe）', 'https://monicaineurope.com/venice-restaurant-trattoria-bar-pontini/']]))
EAT += [  # 2026-12-05 her article venicetraveltips.com/best-gelato-in-venice (7 shops; Gallonetto was already here). Hours, positions from Google Maps.
  dict(id='s_melaverde', ll=[45.4355981, 12.3440083], name='La Mela Verde 冰淇淋', latin='La Mela Verde, Fondamenta de l\'Osmarin', slogan='開心果無花果冰淇淋',
       feature='聖馬可廣場後面安靜河岸邊的冰淇淋店，走路幾分鐘。Google 評分 4.5。', 
       tips=['推薦開心果和無花果，水果雪酪也很好，季節口味值得點。', '常常要排隊。', '是季節性營業的店（大約嘉年華到秋天），冬天出發前先確認有沒有開。'],
       when='逛完聖馬可廣場往東走時。', week=['11:00–22:00', '11:00–21:30', '', '11:00–21:30', '11:00–22:00', '11:00–22:00', '11:00–22:00'],
       hours=['週五至一 11:00–22:00', '週二、四 11:00–21:30', '週三休', _GH], price='一球約 €2–3（推薦文資料）', sPrice=None, links=[_VTT]),
  dict(id='s_nico', ll=[45.4296112, 12.3261576], name='Gelateria Nico', latin='Gelateria Nico, Zattere', slogan='運河邊露台冰淇淋',
       feature='扎泰雷河岸（Zattere）上的老牌冰淇淋店，有威尼斯數一數二大的露台，對著朱代卡運河。Google 評分 3.9。',
       tips=['招牌是 gianduiotto：榛果巧克力冰淇淋加鮮奶油，裝在小杯裡。', '傍晚去，坐在木頭露台上吃，很划算的小享受。'],
       when='傍晚逛扎泰雷河岸看夕陽時。', week=['07:00–22:00', '07:00–22:00', '07:00–22:00', '', '07:00–22:00', '07:00–22:00', '07:30–22:00'],
       hours=['週一至三、五、六 07:00–22:00', '週日 07:30–22:00', '週四休', _GH], price='一球約 €2–3（推薦文資料）', sPrice=None, links=[_VTT]),
  dict(id='s_ildoge', ll=[45.4338559, 12.3240379], name='Gelateria Il Doge', latin='Gelateria Il Doge, Rio Terà Canal', slogan='總督奶油冰淇淋',
       feature='聖瑪加利大廣場（Campo Santa Margherita）旁的冰淇淋店，Google 評分 4.5。聖托馬廣場附近還有一家分店。',
       tips=['招牌 Crema del Doge：沙巴雍風味的奶油冰淇淋，加糖漬水果和巧克力。', '夏天有新鮮水果做的冰沙（granita）。', '學在地人，拿著甜筒坐在廣場的台階上吃。'],
       when='逛聖瑪加利大廣場、學院美術館一帶時。', week=['10:00–21:00'] * 7, hours=['每日 10:00–21:00', _GH], price='一球約 €2–3（推薦文資料）', sPrice=None, links=[_VTT]),
  dict(id='s_bacarogelato', ll=[45.4440787, 12.3330303], name='Bacaro del Gelato', latin='Bacaro del Gelato, Fondamenta de la Misericordia', slogan='當地人推的小冰淇淋店',
       feature='卡納雷吉歐區小酒館（bacaro）一帶的冰淇淋店，離聖馬可走路約 20 分鐘。Google 評分 4.8。', warn='Google 地圖目前顯示「暫時關閉」，出發前再確認有沒有開。',
       tips=['推薦卡士達配餅乾的組合、鹹味開心果、季節水果口味。', '份量實在，比聖馬可附近便宜。', '小酒館巡禮的最後一站剛好。'],
       when='晚上在卡納雷吉歐吃 cicchetti 之後。', week=None, hours=['Google 地圖顯示暫時關閉', '推薦文寫每日 10:00–22:00'], price='比聖馬可附近便宜（推薦文資料）', sPrice=None, links=[_VTT]),
  dict(id='s_ducale', ll=[45.439678, 12.340704], name='Gelateria Ducale', latin='Gelateria Ducale, Calle Larga Giacinto Gallina', slogan='季節口味冰淇淋',
       feature='聖若望保祿大殿（Santi Giovanni e Paolo）附近安靜小巷裡的冰淇淋店，Google 評分 4.9。',
       tips=['只用當季水果和天然食材，口味常常換，例如桃子羅勒、蘭姆巧克力、春天有聖伊拉斯謨島的朝鮮薊口味。', '店員會介紹今天有什麼新鮮的。', '價格公道。'],
       when='逛聖若望保祿大殿一帶時。', week=['12:00–20:00'] * 7, hours=['每日 12:00–20:00', _GH], price='價格公道（推薦文資料）', sPrice=None, links=[_VTT]),
  dict(id='s_fantasy', ll=[45.435017, 12.3371013], name='Gelato Fantasy', latin='Gelato Fantasy, Calle dei Fabbri (San Marco 929)', slogan='聖馬可旁冰淇淋',
       feature='聖馬可廣場旁 Calle dei Fabbri 上的冰淇淋店，Google 評分 4.6。在聖馬可、聖保羅區、城堡區還有幾家分店。',
       tips=['經典口味和花俏口味都有，也有純素和無糖的選擇。', '以這一帶來說份量很大方。', '住聖馬可附近最方便。'],
       when='逛聖馬可廣場時。', week=['10:00–23:00'] * 7, hours=['每日 10:00–23:00', _GH], price='一球約 €2–3（推薦文資料）', sPrice=None, links=[_VTT]),
  dict(id='s_testo', ll=[45.4393191, 12.3339051], name='Testo', latin='Testo – Non chiamatela focaccia, Ruga dei Spezieri 374', slogan='現烤夾餡三明治',
       feature='里亞托魚市場旁幾步路的三明治店，Google 評分 4.9。Venice Travel Tips 那篇「威尼斯最好吃的三明治」只推這一家。',
       tips=['在櫃檯點，看著店員把麵包放上鐵板現烤再夾料。', '文章推薦 Maestro（肉腸、開心果、布拉塔起司）和 Soleggiato（豬頸肉、奶油起司絲、脆餅碎）。', '一份就是一餐，比坐下來吃午餐便宜很多。'],
       when='逛里亞托市場的時候，午餐外帶。', week=['10:00–18:30'] * 4 + ['11:00–20:00'] * 3, hours=['週一至四 10:00–18:30', '週五至日 11:00–20:00', _GH],
       price='一個 €10.5–15.5（Google 地圖菜單）', sPrice='€10.5 起',
       remind=['店很小，排隊的人越來越多。', '店裡沒寫座位；包裝紙上的 QR code 會推薦附近可以坐著吃的地方，文章推薦大運河邊的 Riva dell\'Ogio。', '在運河邊吃要小心海鷗。'],
       links=[['Best sandwich in Venice（Venice Travel Tips）', 'https://www.venicetraveltips.com/best-sandwich-in-venice/']]),
]
_PAS = ['Best pastry shops in Venice（Venice Travel Tips）', 'https://www.venicetraveltips.com/best-pastry-shops-venice/']   # 2026-12-05 her article, 7 shops
_HID = ['Best hidden restaurants in Venice（Venice Travel Tips）', 'https://www.venicetraveltips.com/best-hidden-restaurants-venice/']   # 2026-12-05 her article, 5 restaurants
_C2 = '、'
def _wk(mon, tue, wed, thu, fri, sat, sun): return [mon, tue, wed, thu, fri, sat, sun]
EAT += [
  dict(id='s_rosasalva', ll=[45.4352359, 12.337838], name='Rosa Salva（San Marco 店）', latin='Rosa Salva, Calle Fiubera 950', slogan='百年老字號甜點店',
       feature='十九世紀就開業的老字號甜點店，聖馬可廣場附近 Calle Fiubera 這家是本店，Google 評分 4.1。另一家在聖若望保祿廣場（Castello 6779）。',
       tips=['推薦奶油泡芙（bignè）、可頌、迷你提拉米蘇、起司蛋糕、千層派。', '嘉年華期間有季節限定的炸球（frittelle）。', '也有鹹點和午餐（麵、主菜）。'],
       when='早餐或下午逛聖馬可時。', week=_wk('08:00–20:00', '08:00–20:00', '08:00–20:00', '08:00–20:00', '08:00–20:00', '08:00–20:00', ''), hours=['週一至六 08:00–20:00', '週日休', _GH],
       price='糕點一個 €1.8 起（Google 地圖菜單）', sPrice=None, links=[_PAS]),
  dict(id='s_tonolo', ll=[45.435947, 12.325193], name='Pasticceria Tonolo', latin='Pasticceria Tonolo, Calle San Pantalon 3764', slogan='在地人排隊泡芙店',
       feature='Dorsoduro 區的老牌甜點店，Google 評分 4.6。',
       tips=['招牌是奶油泡芙（bignè），還有水果塔、可頌、嘉年華的炸球（frittella）。', '早點去選擇最多。', '站在櫃檯吃，價格很在地（濃縮咖啡 €1.3、糕點一個 €1.6）。'],
       when='早上逛 Dorsoduro、去學院美術館前。', week=_wk('', '07:30–19:00', '07:30–19:00', '07:30–19:00', '07:30–19:00', '07:30–19:00', '07:30–13:00'), hours=['週二至六 07:30–19:00', '週日 07:30–13:00', '週一休', _GH],
       price='糕點一個 €1.6、咖啡 €1.3（Google 地圖菜單）', sPrice='糕點 €1.6', links=[_PAS], remind=['人很多，嘉年華期間更擠。']),
  dict(id='s_dalmas', ll=[45.4419932, 12.3233121], name='Pasticceria Dal Mas', latin='Pasticceria Dal Mas, Rio Terà Lista di Spagna 150', slogan='火車站旁甜點早餐',
       feature='聖露西亞火車站往聖馬可方向的大街上，Google 評分 4.3。剛下火車肚子餓很方便。',
       tips=['可頌、西西里捲、奶油泡芙、蛋糕、手工餅乾，也有盒裝甜點可以帶走。', '沒有座位，外帶或站在櫃檯吃。', '人多但出餐很快。'],
       when='剛到威尼斯或要搭火車前。', week=_wk('06:30–19:30', '06:30–19:30', '06:30–19:30', '06:30–19:30', '06:30–19:30', '06:30–19:30', '07:30–19:30'), hours=['週一至六 06:30–19:30', '週日 07:30–19:30', _GH],
       price='€1–10（Google 地圖）', sPrice=None, links=[_PAS]),
  dict(id='s_rizzardini', ll=[45.43726, 12.3312241], name='Pasticceria Rizzardini', latin='Pasticceria Rizzardini, Campiello dei Meloni 1415', slogan='1742 年炸球老店',
       feature='San Polo 區 1742 年開業的小甜點店，Google 評分 4.7。',
       tips=['很多威尼斯人說它的炸球（frittelle）是全城最好吃。', '店很小，咖啡和甜點只能站在櫃檯吃。'],
       when='逛里亞托往聖保羅區的路上。', week=_wk('07:00–19:30', '', '07:00–19:30', '07:00–19:30', '07:00–19:30', '07:00–19:30', '08:00–19:30'), hours=['週一、三至六 07:00–19:30', '週日 08:00–19:30', '週二休', _GH],
       price='€1–10（Google 地圖）', sPrice=None, links=[_PAS]),
  dict(id='s_colussi', ll=[45.4360947, 12.3354488], name='Colussi', latin='Emilio Colussi, Campo San Luca 4579', slogan='威尼斯甜麵包老店',
       feature='聖路加廣場上的家族麵包甜點店，Google 評分 4.7。',
       tips=['招牌是威尼斯甜麵包（focaccia veneziana），還有杏仁膏可頌（kipfel）、傳統威尼斯餅乾、塔類。', '早餐和下午點心都很多人，店員很親切。'],
       when='早餐或下午點心。', week=_wk('07:30–13:30、16:00–19:00', '07:30–13:30、16:00–19:00', '07:30–13:30、16:00–19:00', '07:30–13:30、16:00–19:00', '07:30–19:00', '08:00–19:00', ''),
       hours=['週一至四 07:30–13:30、16:00–19:00', '週五 07:30–19:00', '週六 08:00–19:00', '週日休', _GH], price='價格看現場', sPrice=None, links=[_PAS], remind=['平日中午 13:30–16:00 午休。']),
  dict(id='s_bonifacio', ll=[45.4349238, 12.3415297], name='Pasticceria Bonifacio', latin='Pasticceria Bonifacio, Calle degli Albanesi 4237', slogan='安靜巷弄甜點店',
       feature='聖馬可廣場東邊小巷裡的甜點店，Google 評分 4.7，比 Tonolo、Dal Mas 安靜。',
       tips=['推薦可頌、酥皮點心、奶油泡芙；Google 熱門還有「貢多拉之吻」小餅乾（baci in gondola）。', '咖啡可以外帶。'],
       when='上午逛完聖馬可後休息。', week=_wk('06:00–17:30', '06:00–17:30', '06:00–17:30', '', '06:00–17:30', '06:00–17:30', '06:00–16:00'), hours=['週一至三、五、六 06:00–17:30', '週日 06:00–16:00', '週四休', _GH],
       price='€1–10（Google 地圖）', sPrice=None, links=[_PAS]),
  dict(id='s_ballarin', ll=[45.4387681, 12.3371076], name='Pasticceria Ballarin', latin='Bar Pasticceria Ballarin, Salizada San Giovanni Grisostomo 5794', slogan='里亞托旁早餐甜點',
       feature='里亞托橋附近、往新街（Strada Nova）的熱鬧路上，Google 評分 4.4。',
       tips=['可頌、塔、奶油泡芙、蛋糕；也有冰淇淋和三明治。', '近中午人很多，早餐時段早點去。'],
       when='早餐。', week=_wk('07:30–19:00', '07:30–19:00', '07:30–19:00', '07:30–19:00', '07:30–19:00', '07:30–19:00', '08:00–18:00'), hours=['週一至六 07:30–19:00', '週日 08:00–18:00', _GH],
       price='糕點一個 €3.5（Google 地圖菜單）', sPrice='糕點 €3.5', links=[_PAS]),
  dict(id='s_cicheto', ll=[45.4423403, 12.3228463], name='Osteria al Cicheto', latin='Osteria al Cicheto, Calle de la Misericordia 367/A', slogan='車站旁小點小館',
       feature='聖露西亞火車站走幾分鐘的小館，Google 評分 4.6，€20–60。可以只吃威尼斯小點（cicchetti），也可以點當季的正餐。',
       tips=['酒是威尼托小酒莊的自然酒、有機酒。', '座位很少，推薦文建議先訂位。'],
       when='午餐或晚餐。', week=_wk(*(['11:00–15:00、17:30–22:30'] * 6), ''), hours=['週一至六 11:00–15:00、17:30–22:30', '週日休', _GH],
       price='前菜 €14–19、麵 €16–18、主菜 €18–25（Google 地圖菜單）', sPrice=None, links=[_HID], remind=['座位很少，要先訂位。']),
  dict(id='s_cortesconta', ll=[45.4347585, 12.3479576], name='Corte Sconta', latin='Corte Sconta, Calle del Pestrin 3886', slogan='隱藏庭院海鮮餐廳',
       feature='城堡區（Castello）的海鮮餐廳，店名意思是「隱藏的庭院」，在花園庭院裡吃，Google 評分 4.3，€40–90。威尼斯菜加一點現代做法，也有肉和素食。',
       tips=['很多威尼斯本地人來吃。', '午餐比較不擠；午間套餐 €50（鮪魚薄片、墨魚麵或扇貝麵、提拉米蘇、一杯白酒）。'],
       when='午餐比較不擠。', week=_wk('', *(['12:30–14:00、19:00–22:00'] * 6)), hours=['週二至日 12:30–14:00、19:00–22:00', '週一休', _GH, '推薦文寫週日也休，出發前再確認'],
       price='前菜 €20–26、麵 €22–24、主菜 €24–30（Google 地圖菜單）', sPrice=None, links=[_HID]),
  dict(id='s_frasca', ll=[45.4420789, 12.3400766], name='Osteria alla Frasca', latin='Osteria Alla Frasca, Corte de la Carità 5176', slogan='有頂露台的老小館',
       feature='Fondamenta Nove 水上巴士站附近小廣場裡的老小館，Google 評分 4.6，€20–60。用市場食材做簡單的傳統威尼斯菜，價格實在。',
       tips=['有屋頂的戶外露台最好坐。', '傍晚去氣氛比較好。'],
       when='傍晚、晚餐。', week=['12:00–14:30、19:00–22:00'] * 7, hours=['每日 12:00–14:30、19:00–22:00', _GH], price='€20–60（Google 地圖）', sPrice=None, links=[_HID]),
  dict(id='s_marisa', ll=[45.4457715, 12.320117], name="Trattoria da'a Marisa", latin="Trattoria da'a Marisa, Fondamenta San Giobbe 652", slogan='大份量家常菜',
       feature='卡納雷吉歐運河邊的家常小館，Google 評分 4.3。份量很大、很熱鬧，學生和在地人很多；推薦文寫價位 €。',
       tips=['沒有固定菜單，套餐是當天的第一道、第二道加配菜、酒、水和咖啡。', '午餐比較安靜；夏天有運河邊的座位。'],
       when='午餐。', week=_wk('12:00–14:00', '12:00–14:00、19:30–22:00', '12:00–14:00', '12:00–14:00、19:30–22:00', '12:00–14:00、19:30–22:00', '12:00–14:00、19:30–22:00', '12:00–14:00'),
       hours=['每日 12:00–14:00', '晚餐只有週二、四、五、六 19:30–22:00', _GH], price='€20–50（Google 地圖）', sPrice=None, links=[_HID], remind=['推薦文說非常建議先訂位。']),
  dict(id='s_alcovo', ll=[45.4341933, 12.3476131], name='Al Covo', latin='Al Covo, Campiello de la Pescaria 3968', slogan='聖伊拉斯謨島菜園餐廳',
       feature='城堡區的家族餐廳，Google 評分 4.5，€50–100，不便宜。主廚是「Osti in Orto」計畫的創辦人之一：13 家威尼斯餐廳在聖伊拉斯謨島（Sant’Erasmo）自己種菜。',
       tips=['用在地食材做的現代菜。', '推薦文建議吃晚餐。', '離聖馬可廣場約 10 分鐘。'],
       when='晚餐。', week=_wk('12:45–14:00、19:30–22:00', '', '', '12:45–14:00、19:30–22:00', '12:45–14:00、19:30–22:00', '12:45–14:00、19:30–22:00', '12:45–14:00、19:30–22:00'),
       hours=['週四至一 12:45–14:00、19:30–22:00', '週二、三休', _GH], price='€50–100（Google 地圖）', sPrice=None, links=[_HID]),
]
_CIC = ['Cicchetti in Venice（Venice Travel Tips）', 'https://www.venicetraveltips.com/cicchetti-in-venice/']   # 2026-12-05 her article
_MUST = ['Must-eat food in Venice（Venice Travel Tips）', 'https://www.venicetraveltips.com/must-eat-food-in-venice/']   # 2026-12-05 her article
_L1, _L2 = '10:00–14:30、18:00–21:00', '11:30–14:30、18:30–22:30'
EAT += [
  dict(id='s_almerca', ll=[45.4389887, 12.3350065], name='Al Mercà', latin='Al Mercà, Campo Bella Vienna 213', slogan='站著吃的人氣小酒館',
       feature='威尼斯最有名的小酒館（bacaro）之一，離里亞托市場不遠，Google 評分 4.7，€1–10。', tips=['小點和迷你三明治，站在街上吃（沒有座位）。', '一杯氣泡酒 €3 起。'],
       when='中午或傍晚喝一杯。', week=_wk(_L1, _L1, _L1, _L1, '10:00–14:30、18:00–21:30', '10:00–21:30', ''), hours=['週一至四 10:00–14:30、18:00–21:00', '週五 到 21:30', '週六 10:00–21:30', '週日休', _GH],
       price='€1–10（Google 地圖）', sPrice=None, links=[_CIC]),
  dict(id='s_domori', ll=[45.438995, 12.3340309], name='Cantina Do Mori', latin='Cantina Do Mori, Calle Do Mori 429', slogan='最古老的小酒館',
       feature='威尼斯最古老的小酒館之一，里亞托橋旁幾條小巷裡，Google 評分 4.4。', tips=['吃小點（cicchetti）的老字號。', '白酒一杯 €4.5–8。'],
       when='逛里亞托時。', week=_wk('', '08:00–19:30', '08:00–19:30', '08:00–19:30', '08:00–19:30', '08:00–15:00', ''), hours=['週二至五 08:00–19:30', '週六 08:00–15:00', '週日、一休', _GH],
       price='€10–20（Google 地圖）', sPrice=None, links=[_CIC]),
  dict(id='s_bancogiro', ll=[45.4387161, 12.3354529], name='Osteria Bancogiro', latin='Osteria Bancogiro, Campo San Giacometto 122', slogan='大運河邊小點',
       feature='里亞托市場旁的小酒館，小點種類多、每天現做，Google 評分 4.2，€10–60。', tips=['一定要坐外面面對大運河的桌子。'],
       when='傍晚。', week=_wk('', *(['09:00–24:00'] * 6)), hours=['週二至日 09:00–24:00', '週一休', _GH], price='€10–60（Google 地圖）', sPrice=None, links=[_CIC]),
  dict(id='s_allarco', ll=[45.438892, 12.3340577], name="Bar All'Arco", latin="Bar All'Arco, San Polo 436", slogan='鱈魚泥小點名店',
       feature='里亞托市場旁的小酒館，Google 評分 4.7。', tips=['推薦文推經典小點：鱈魚泥（baccalà mantecato）和醋漬沙丁魚（sarde in saor）。', '還有夾餡麵包 €10–14。'],
       when='上午到中午（只開到 14:30）。', week=_wk(*(['10:00–14:30'] * 6), ''), hours=['週一至六 10:00–14:30', '週日休', _GH], price='€10–20（Google 地圖）', sPrice=None, links=[_CIC]),
  dict(id='s_gislon', ll=[45.4377382, 12.3372608], name='Rosticceria Gislon', latin='Rosticceria Gislon, Calle de la Bissa 5424/A', slogan='平價熟食小館',
       feature='不是小酒館，是熟食店兼小餐廳，Google 評分 4.4，€10–20。冷熱食很多，可以便宜吃威尼斯菜，也有小點。', tips=['樓上有座位，樓下可以找位子站著吃。', 'Google 熱門：炸莫札瑞拉三明治、綜合炸海鮮、海鮮千層麵、墨魚麵。'],
       when='午餐、晚餐。', week=['09:00–21:30'] * 7, hours=['每日 09:00–21:30', _GH], price='€10–20（Google 地圖）', sPrice=None, links=[_CIC]),
  dict(id='s_schiavi', ll=[45.4309335, 12.3267112], name='Cantine del Vino già Schiavi', latin='Cantine del Vino già Schiavi, Fondamenta Nani 992', slogan='€1.6 小點酒窖',
       feature='Dorsoduro 區的小酒館兼酒窖，就在 Osteria Al Squero 斜對面，Google 評分 4.7。', tips=['在吧台挑小點，配一杯酒。', '小點一個 €1.6、小三明治 €4–5.5（Google 地圖菜單）。'],
       when='逛學院美術館一帶時。', week=_wk(*(['08:30–14:00、16:00–20:30'] * 5), '09:30–14:30', ''), hours=['週一至五 08:30–14:00、16:00–20:30', '週六 09:30–14:30', '週日休', _GH],
       price='小點一個 €1.6（Google 地圖菜單）', sPrice='小點 €1.6', links=[_CIC]),
  dict(id='s_timon', ll=[45.4455545, 12.3284179], name='Al Timon', latin='Al Timon, Fondamenta dei Ormesini 2754', slogan='大學生最愛小酒館',
       feature='卡納雷吉歐區、猶太區附近的小酒館，大學生很愛，Google 評分 4.4。', tips=['下午 5 點後人很多。'],
       when='傍晚。', week=None, hours=['Google 地圖顯示暫時關閉'], price='€20–60（Google 地圖）', sPrice=None, links=[_CIC],
       warn='Google 地圖目前顯示「暫時關閉」，出發前再確認有沒有開。'),
  dict(id='s_lele', ll=[45.4375571, 12.3212678], name='Bacareto da Lele', latin='Bacareto da Lele, Fondamenta dei Tolentini 183', slogan='最便宜的小酒館',
       feature='在地人和觀光客都愛、威尼斯最便宜的小酒館之一，Google 評分 4.7，€1–10。', tips=['開胃酒時間很多人，常排長隊，但出得很快。', '點一小杯酒配小三明治，坐在運河邊的岸上吃。'],
       when='早上或開胃酒時間（週六只開到 14:00）。', week=_wk(*(['06:00–20:00'] * 5), '06:00–14:00', ''), hours=['週一至五 06:00–20:00', '週六 06:00–14:00', '週日休', _GH],
       price='€1–10（Google 地圖）', sPrice=None, links=[_CIC]),
  dict(id='s_riccio', ll=[45.4402657, 12.3368408], name='Osteria dal Riccio Peoco', latin='Osteria dal Riccio Peoco, Campo Santi Apostoli 4462', slogan='大蒜可頌小點',
       feature='聖使徒廣場上平價的開胃酒小館，Google 評分 4.1，€1–10。', tips=['招牌小點 panino scrocchio：大蒜奶油鹹可頌夾特製臘腸醬。', '小點配 Aperol Spritz。'],
       when='開胃酒時間。', week=['08:00–03:00'] * 7, hours=['每日 08:00–03:00', _GH], price='€1–10（Google 地圖）', sPrice=None, links=[_CIC]),
  dict(id='s_vedova', ll=[45.4413942, 12.3345202], name="Ca' d'Oro alla Vedova", latin="Cà D'oro alla Vedova, Ramo Ca' d'Oro 3912", slogan='招牌炸肉丸',
       feature='掛滿銅鍋的溫馨小酒館，黃金宮附近，Google 評分 4.1，€20–30。', tips=['招牌炸肉丸（一顆 €2.5）。', '威尼托的酒選擇很好。'],
       when='午餐、晚餐。', week=_wk(_L2, _L2, '18:30–22:30', '', _L2, _L2, '12:00–14:30、18:30–22:30'), hours=['週一、二、五、六 11:30–14:30、18:30–22:30', '週三只有晚餐', '週日 12:00 開', '週四休', _GH],
       price='€20–30（Google 地圖）', sPrice=None, links=[_MUST]),
  dict(id='s_diavolo', ll=[45.4384534, 12.3343054], name="Il Diavolo e l'Acqua Santa", latin="Il Diavolo e l'Acqua Santa, Calle de la Madonna 561", slogan='炸莫札瑞拉三明治',
       feature='San Polo 區、里亞托附近的新式小酒館，Google 評分 4.2，€20–30。', tips=['推薦文推炸莫札瑞拉三明治（mozzarella in carrozza），夾鯷魚或火腿。'],
       when='午餐、晚餐。', week=_wk('09:30–22:30', '09:30–22:30', '', '', '', '09:30–22:30', '09:30–22:30'), hours=['週六至二 09:30–22:30', '週三至五休（Google 地圖，可能是冬季時間）', _GH],
       price='€20–30（Google 地圖）', sPrice=None, links=[_MUST]),
]
for _e2 in EAT:   # her articles also name shops already on the map: add the article link
    if _e2['id'] in ('s_squero', 's_zemei'): _e2['links'] = (_e2.get('links') or []) + [_CIC]
    if _e2['id'] in ('s_cicheto', 's_marisa', 's_tonolo'): _e2['links'] = (_e2.get('links') or []) + [_MUST]
_STF = ['Venice street food（Venice Travel Tips）', 'https://www.venicetraveltips.com/venice-street-food/']   # 2026-12-05 her article
_FRIT = '狂歡節期間可以買經典的威尼斯甜點「frittella」（經典口味是葡萄乾和松子 raisins and pine nuts）。'   # 2026-12-05 her note, verbatim
EAT += [
  dict(id='s_lollo', ll=[45.4391129, 12.3344111], name='Bar Rialto da Lollo', latin='Bar Rialto da Lollo, Ruga dei Spezieri 234', slogan='威尼斯最好吃三明治',
       feature='里亞托橋附近的小吧，Google 評分 4.4，€1–10。Venice Travel Tips 的作者最推這裡的威尼斯三角三明治（tramezzini）。',
       tips=['作者建議午餐時間去。', '威尼斯三角三明治是軟白吐司切三角，夾很滿，例如鮪魚醃洋蔥、蟹肉水煮蛋。'],
       when='午餐。', week=_wk(*(['07:30–18:00'] * 6), '09:00–17:00'), hours=['週一至六 07:30–18:00', '週日 09:00–17:00', _GH], price='€1–10（Google 地圖）', sPrice=None, links=[_STF]),
]
for _e3 in EAT:
    if _e3['id'] in ('s_tonolo', 's_rosasalva', 's_rizzardini', 's_bonifacio'):   # shops that sell frittelle (her note)
        _e3['remind'] = (_e3.get('remind') or []) + [_FRIT]
EAT.append(  # 2026-12-06 from her picture 「從聖露西亞車站散步到聖馬可廣場」; hours, position from Google Maps (no rating shown: a shop, not a place to eat)
  dict(id='s_rizzo', ll=[45.4387664, 12.3370571], name='Pastificio Giacomo Rizzo', latin='Pasta di Giacomo Rizzo, Salizada S. Giovanni Grisostomo 5778', slogan='百年手工義大利麵專賣店',
       feature='1905 年開業、家族傳了四代的義大利麵專賣店，在十二使徒橋往里亞托橋的路上（Suso 分店旁）。賣各種形狀、彩色的乾燥義大利麵，還有新鮮的義大利餃、松露油、巴薩米克醋、橄欖油，可以買回台灣當伴手禮。',
       tips=['彩色義大利麵（菠菜、番茄、墨魚染色）和貢多拉造型的義大利麵是招牌伴手禮。', '店很小，乾麵很輕，適合放行李箱。'],
       when='從火車站走往里亞托橋時順路。', week=['09:00–13:00、15:00–19:00', '09:00–13:00、15:00–19:00', '09:00–13:00', '09:00–13:00、15:00–19:00', '09:00–13:00、15:00–19:00', '09:00–13:00、15:00–19:00', ''],
       hours=['週一、二、四至六 09:00–13:00、15:00–19:00', '週三只開上午 09:00–13:00', '週日休', '（Google 地圖資料，2026-12 查；當週週二是義大利國定假日休息，平常週二照常）'],
       price='看商品，乾燥義大利麵一包幾歐元起', sPrice=None, remind=['中午 13:00–15:00 午休。']))
for e in EAT:
    t = dict(id=e['id'], cat='open', tier='購物', shop=True, compact=True, name=e['name'], latin=e['latin'], slogan=e['slogan'], feature=e['feature'],
             tips=e['tips'], when=e['when'], stay='約 30 分鐘～1 小時', hours=e['hours'], price=e['price'], sPrice=e['sPrice'], sTime='用餐')
    if not t['sPrice']: del t['sPrice']
    if e['week']: WEEK[e['id']] = e['week']
    if e['id'] == 's_tremercanti': t['menu'] = _TM_MENU; t['menuNote'] = _TM_NOTE; t['menuTitle'] = ['菜單（中英對照）', '展開菜單（照 Google 地圖和店內價目板翻譯）']
    if e['id'] == 's_squero': t['menu'] = _SQ_MENU; t['menuNote'] = _SQ_NOTE; t['menuTitle'] = ['酒單（中英對照）', '展開酒單（照 Google 地圖菜單翻譯）']
    if e['id'] == 's_friedland': t['menu'] = _FL_MENU; t['menuNote'] = _FLM_NOTE; t['menuTitle'] = ['菜單（義中對照）', '展開菜單（照店家菜單照片翻譯）']
    if e['id'] == 's_dalmoro': t['menu'] = _DM_MENU; t['menuNote'] = _DM_NOTE; t['menuTitle'] = ['菜單（義中對照）', '展開菜單（照推薦文翻譯）']
    _mm = {'s_vagone': (_MM.VAGONE, _MM.NOTE), 's_oppa': (_MM.OPPA, _MM.NOTE), 's_saraceno': (_MM.SARACENO, _MM.SARACENO_NOTE), 's_zemei': (_MM.ZEMEI, _MM.NOTE),
           's_bistrot': (_MM.BISTROT, _MM.BISTROT_NOTE), 's_pontini': (_MM.PONTINI, _MM.PONTINI_NOTE), 's_farini': (_MM.FARINI, _MM.NOTE), 's_natura': (_MM.NATURA, _MM.NATURA_NOTE),
           's_amorino': (_MM.AMORINO, _MM.NOTE), 's_grom': (_MM.GROM, _MM.GROM_NOTE), 's_rosasalva': (_MM.ROSASALVA, _MM.NOTE), 's_tonolo': (_MM.TONOLO, _MM.TONOLO_NOTE),
           's_dalmas': (_MM.DALMAS, ['Google 地圖菜單沒有標價格，以現場為準。']), 's_rizzardini': (_MM.RIZZARDINI, ['Google 地圖只有熱門品項、沒有價格。']),
           's_colussi': (_MM.COLUSSI, ['Google 地圖只有品項、沒有價格。']), 's_bonifacio': (_MM.BONIFACIO, ['Google 地圖只有熱門品項、沒有價格。']), 's_ballarin': (_MM.BALLARIN, _MM.NOTE),
           's_cicheto': (_MM.CICHETO, _MM.NOTE), 's_cortesconta': (_MM.CORTE, _MM.CORTE_NOTE), 's_frasca': (_MM.FRASCA, ['Google 地圖菜單沒有標價格，菜色看當天市場。']),
           's_marisa': (_MM.MARISA, _MM.MARISA_NOTE),
           's_almerca': (_MM.ALMERCA, _MM.NOTE), 's_domori': (_MM.DOMORI, _MM.NOTE), 's_bancogiro': (_MM.BANCOGIRO, _MM.BANCOGIRO_NOTE), 's_allarco': (_MM.ALLARCO, _MM.ALLARCO_NOTE),
           's_gislon': (_MM.GISLON, ['Google 地圖只有熱門品項、沒有價格。']), 's_schiavi': (_MM.SCHIAVI, _MM.NOTE), 's_timon': (_MM.TIMON, _MM.TIMON_NOTE), 's_lele': (_MM.LELE, _MM.LELE_NOTE),
           's_riccio': (_MM.RICCIO, ['Google 地圖只有熱門品項、沒有價格。']), 's_vedova': (_MM.VEDOVA, _MM.NOTE), 's_diavolo': (_MM.DIAVOLO, _MM.DIAVOLO_NOTE)}.get(e['id'])
    if _mm: t['menu'], t['menuNote'] = _mm; t['menuTitle'] = ['菜單（中英對照）', '展開菜單（照 Google 地圖菜單翻譯）']
    if e['id'] == 's_testo': t['menu'] = _TESTO.MENU; t['menuNote'] = _TESTO.NOTE; t['menuTitle'] = ['菜單（義英中對照）', '展開菜單（照 Google 地圖菜單翻譯）']
    if e['id'] in _RATING: t['rating'] = _RATING[e['id']]
    if e['id'] in _KIND: t['kind'] = _KIND[e['id']]
    if e['id'] == 's_nono': t['menu'] = _NONO_MENU; t['menuNote'] = _NONO_NOTE
    _g2 = {'s_melaverde': _G2.MELAVERDE, 's_nico': _G2.NICO, 's_ildoge': _G2.ILDOGE, 's_ducale': _G2.DUCALE, 's_fantasy': _G2.FANTASY}.get(e['id'])
    if _g2: t['menu'] = _g2; t['menuNote'] = _G2.NOTE; t['menuTitle'] = ['菜單（義英中對照）', '展開菜單（照 Google 地圖菜單翻譯）']
    if e['id'] in ('s_gallonetto', 's_suso', 's_suso2'): t['menu'] = _FL_GAL if e['id'] == 's_gallonetto' else _FL_SUSO; t['menuNote'] = _FL_NOTE; t['menuTitle'] = ['口味（義中對照）', '展開口味（照推薦文翻譯）']
    if e.get('links'): t['links'] = e['links']
    _k = _KIND.get(e['id'], []); _k = [_k] if isinstance(_k, str) else _k
    if set(_k) & {'街頭小吃', '外帶', '甜點'}:
        if _STF not in t.get('links', []): t['links'] = t.get('links', []) + [_STF]   # 2026-12-05 her street-food article
    if e.get('warn'): t['warn'] = e['warn']
    if e.get('remind'): t['remind'] = e['remind']
    spots.append(t); LL[e['id']] = e['ll']; GQ[e['id']] = e['latin'] + ', Venezia'
SIGHTS = [
  dict(id='guglie', tier='推薦', cat='open', ll=[45.44363, 12.32546], name='尖塔橋', latin='Ponte delle Guglie',
       feature='跨卡納雷吉歐運河的石橋，兩端橋柱上有尖塔（guglie）裝飾，名字就是這樣來的。從火車站往里亞托走一定會經過。',
       tips=['站在橋上可以看卡納雷吉歐運河兩岸。'], when='從火車站走往里亞托時順路。', stay='約 5 分鐘'),
  dict(id='apostoli', tier='次要', cat='open', ll=[45.44002, 12.33646], name='十二使徒橋', latin='Ponte dei Santi Apostoli',
       feature='新街（Strada Nova）往里亞托路上的橋，旁邊是聖使徒廣場和聖使徒教堂，名字來自這座教堂。',
       tips=['附近有冰淇淋和義大利麵專賣店，散步時可以停一下。'], when='從火車站走往里亞托時順路。', stay='約 5 分鐘'),
  dict(id='teatroitalia', tier='次要', cat='free', ll=[45.4440769, 12.3294959], name='義大利劇院超市（Despar）', latin='Despar Teatro Italia, Campiello de l\'Anconeta',
       feature='1916 年開幕的老劇院（後來當電影院），新哥德式加新藝術風格的建築；整修後 2016 年 12 月改成 Despar 超市，天花板的濕壁畫、灰泥裝飾都還在，被稱為「義大利最美的超市」。在尖塔橋和新街（Strada Nova）之間，就在散步路線上。',
       tips=['抬頭看天花板中間的濕壁畫《義大利榮耀的寓言》。', '可以順便買水、零食、伴手禮（巧克力、餅乾、義大利麵）。', '正面的窗戶仿總督宮的哥德式窗。'],
       when='從火車站走往里亞托時順路，進去逛 10 分鐘。', stay='約 10～15 分鐘',
       hours=['每日 08:00–21:00', '（Google 地圖資料，2026-12 查）'], price='免費（是超市，進去逛不用錢）。',
       links=[['Despar Teatro Italia 介紹（idealista，英文）', 'https://www.idealista.it/en/news/node/441993']],
       remind=['是營業中的超市，拍照時別擋到購物的人。']),
  dict(id='geremia', tier='次要', cat='free', ll=[45.44264, 12.32533], name='聖耶肋米亞教堂', latin='Chiesa dei Santi Geremia e Lucia',
       feature='尖塔橋旁的教堂，裡面供奉聖露西亞（Santa Lucia）的遺體；聖露西亞火車站的名字就是來自她。',
       tips=['教堂就在火車站往里亞托的路上，經過時可以進去看看。'], when='從火車站走往里亞托時順路。', stay='約 15 分鐘', hours=['週一至週六 10:00–13:00、14:00–18:00', '週日 09:30–13:00、14:00–17:30', '（Google 地圖資料，2026-12 查；宗教節日可能不同）'], price='免費。',
       remind=['彌撒時段（Google 地圖資料）：週日 10:00、週二四六 16:30，彌撒時請勿參觀走動。']),
  dict(id='chiodo', tier='次要', cat='open', ll=[45.44284, 12.33473], name='釘子橋與仁慈橋', latin='Ponte Chiodo / Ponte della Misericordia',
       feature='米塞里科迪亞一帶的兩座小橋。釘子橋兩側沒有欄杆，保留威尼斯老橋的樣子，很少見。',
       tips=['釘子橋沒有欄杆，拍照時注意腳步。'], when='逛米塞里科迪亞堤岸時順路。', stay='約 10 分鐘'),
  dict(id='bartolomeo', tier='次要', cat='open', ll=[45.43768, 12.33681], name='聖巴托洛梅奧廣場', latin='Campo San Bartolomeo',
       feature='里亞托橋聖馬可這一側橋下的小廣場，中間有劇作家哥爾多尼（Carlo Goldoni）的雕像，在地人常約在這裡碰面。',
       tips=['旁邊的小巷裡有 Suso 冰淇淋。'], when='逛里亞托橋時順路。', stay='約 10 分鐘'),
  # 2026-12-05 her list of museums to add (the other 9 on it were already on the map). Hours/prices: visitmuve.it official pages
  # (Google Maps showed Mocenigo open on Mondays; the official page says closed Mondays in winter — official wins).
  # Positions: Google Maps (her browser).
  dict(id='rezzonico', tier='次要', cat='paid', ll=[45.4335405, 12.3268258], name='雷佐尼科宮', latin="Ca' Rezzonico", sPrice='€15',
       feature='大運河旁的 18 世紀貴族宅邸，現在是市立「18 世紀威尼斯博物館」，整棟保留當年的廳堂、家具和天頂壁畫。',
       tips=['提埃坡羅（Tiepolo）畫的天頂壁畫。', '隆吉（Pietro Longhi）描繪威尼斯貴族日常生活的小幅畫作。', '頂樓重建的 18 世紀藥局。'],
       hours=['11/1–3/31 10:00–17:00（最後入場 16:00）', '週二休館'],
       when='上午參觀，接著走到聖瑪格麗特廣場或學院美術館。', stay='約 1～1.5 小時',
       price='全票 €15、優待票 €7.50（6–14 歲、15–25 歲學生、65 歲以上）。「18 世紀威尼斯三館聯票」€20，3 個月內三館各進一次。',
       pass_=['雷佐尼科宮', '莫塞尼格宮博物館', '哥爾多尼故居'],
       warn='舞廳修復中搭了鷹架，可以通過但看不到牆面和天頂壁畫；一樓圖書室暫時關閉（官網公告，沒寫結束日期）',
       remind=['搭 1 號水上巴士到 Ca’ Rezzonico 站，下船就到。', '「博物館通行證」（Museum Pass，€50）也包含這館，6 個月內可進總督宮、柯雷爾等市立博物館各一次。'],
       site='https://carezzonico.visitmuve.it/'),
  dict(id='mocenigo', tier='次要', cat='paid', ll=[45.4406552, 12.3298576], name='莫塞尼格宮博物館', latin='Museo di Palazzo Mocenigo', sPrice='€15',
       feature='聖斯塔埃（San Stae）附近的莫塞尼格家族宅邸，現在是市立紡織、服裝與香水歷史博物館，可以看到 18 世紀貴族的居家擺設和衣著。',
       tips=['18 世紀的男女服裝與布料。', '香水展區：介紹威尼斯的香水歷史，可以聞各種香料。'],
       hours=['11/1–3/31 10:00–17:00（最後入場 16:00）', '冬季週一休館'],
       when='搭 1 號水上巴士到 San Stae 站，可以和東方藝術博物館（佩薩羅宮）排同一天。', stay='約 1 小時',
       price='全票 €15、優待票 €7.50；包含在「18 世紀威尼斯三館聯票」（€20，票價見雷佐尼科宮）。',
       pass_=['雷佐尼科宮', '莫塞尼格宮博物館', '哥爾多尼故居'],
       remind=['Google 地圖寫週一有開，官網寫冬季週一休館，以官網為準。', '「博物館通行證」（Museum Pass，€50）也包含這館。'],
       site='https://mocenigo.visitmuve.it/'),
  # 2026-12-05 her ask. Position: Google Maps (Campo de la Tana, by the Porta Magna). Open hours: comune.venezia.it
  # (north Arsenale Mon–Fri 08:00–15:00); the gate and campo outside are always open → all-day open (green).
  # Carnival water show: carnevale.venezia.it (2026 edition, Darsena Grande, ticketed).
  dict(id='arsenale', tier='次要', cat='open', ll=[45.4348469, 12.3500799], name='威尼斯兵工廠', latin='Arsenale di Venezia',
       feature='威尼斯共和國的造船廠，全盛時期可以在很短時間內造好一艘戰船，是海上霸權的基地。現在分成市政府、海軍和雙年展三塊使用。',
       tips=['大門（Porta Magna）：1460 年完成，常被說是威尼斯第一座文藝復興風格的建築，門前有幾尊石獅子。',
             '從 Arsenale 水上巴士站沿運河走過去，可以看到兩座塔守著的水門。'],
       hours=['大門和門前廣場全天可看', '北區公共空間：週一至五 08:00–15:00（市政府網站）', '南區是雙年展場地，只有展期（約 5～11 月）買票才能進'],
       when='白天經過看大門；狂歡節期間晚上有水上表演。', stay='約 15～30 分鐘（只看大門）', price='看大門免費；狂歡節水上表演要買票。',
       remind=['狂歡節期間，兵工廠的大水池（Darsena Grande）晚上有水上表演（Arsenale Water Show：噴泉、燈光、火、音樂），要在狂歡節官網買票。2027 年的場次和票價出發前到官網查。',
               '大部分區域平常不開放（海軍和雙年展用地），沒有展覽時主要就是看大門和外面的運河。',
               '搭 1 號或 4.1 號水上巴士到 Arsenale 站，或從聖馬可沿斯拉夫人堤岸往東走約 15 分鐘。',
               '去看狂歡節水上表演不要在 Arsenale 站下船：表演入口在兵工廠北側，要搭 4.1、4.2、5.1、5.2 號線到「Bacini – Arsenale Nord」站，班次看 ACTV 官方時刻表。'],
       links=[['兵工廠水上表演的地點和走法（容易迷路，臉書社團分享）', 'https://www.facebook.com/groups/584408401736023/posts/3462254523951382/'], ['威尼斯狂歡節官網（水上表演購票）', 'https://www.carnevale.venezia.it/'], _ACTV_TT, ['怎麼參觀兵工廠（威尼斯市政府）', 'https://www.comune.venezia.it/it/node/24843']]),
]
# 2026-12-25 her ask (「兩座都加」, add them like the other sights): the two churches that have audio-guide scripts.
# Positions: OpenStreetMap church buildings (Nominatim via her browser: way 162035005, way 138804512); hours: Chorus map page (Formosa),
# travel sites for San Zaccaria (no official page found). Names match her scripts.
SIGHTS += [
  dict(id='zaccaria', tier='次要', cat='free', ll=[45.4347126, 12.3435664], name='聖撒迦利亞堂', latin='Chiesa di San Zaccaria', sPrice='免費（禮拜堂 €1.5）',
       feature='聖馬可廣場東邊幾步路的教堂，原本是貴族女兒修道的修道院。一座教堂裡就看得到威尼斯藝術從哥德式走到文藝復興：正面下半部哥德式、上半部文藝復興，裡面有貝里尼晚年的祭壇畫。',
       tips=['左側第二個祭壇：喬凡尼・貝里尼的祭壇畫（1505 年），聖母和四位聖人站在同一個空間裡，是「神聖對話」的代表作。',
             '右側的門進去是幾間禮拜堂：最裡面的金色禮拜堂（聖塔拉西奧禮拜堂）有 1443 年維瓦里尼的哥德式祭壇屏風，天花板是卡斯塔尼奧 1442 年的壁畫；底下的地下墓室常常淹水。',
             '正面：下半部是甘貝洛蓋的晚期哥德式，上半部由柯杜奇完成，1458 到 1515 年間建成。'],
       when='逛聖馬可廣場一帶時順路，或搭水上巴士在 San Zaccaria 站下船走過去。', stay='約 30 分鐘',
       hours=['週一至週六 10:00–12:00、16:00–18:00', '週日 16:00–18:00', '（旅遊網站資料，沒查到教堂官方頁面；彌撒時不開放參觀）'],
       price='主廳免費；禮拜堂和地下墓室約 €1.5（旅遊網站資料，以現場為準）。',
       remind=['禮拜堂和地下墓室的開放時間，各網站寫法不一，出發前再確認。']),
  dict(id='formosa', tier='次要', cat='paid', ll=[45.4370329, 12.3410358], name='聖瑪利亞福摩薩堂', latin='Chiesa di Santa Maria Formosa', sPrice='約 €3.5',
       feature='聖瑪利亞福摩薩廣場上有圓頂和鐘樓的教堂，「福摩薩」意思是「美麗」，跟台灣的福爾摩沙同一個字。1492 年由科杜西重建，裡面同時看得到 1473 年維瓦里尼的三聯畫和老帕爾瑪約 1523 年的《聖芭芭拉》，威尼斯繪畫五十年的變化放在同一個屋頂下。',
       tips=['右側走道靠運河大門的第一間禮拜堂：維瓦里尼的三聯畫《慈悲聖母》（1473 年），比現在的教堂還老。',
             '右翼的砲兵禮拜堂：老帕爾瑪的《聖芭芭拉》（約 1523 年），常被認為是他最好的作品。',
             '外面有兩個立面：朝運河那面（1542）和朝廣場那面（1604），都是卡佩羅家族出錢蓋的；鐘樓入口上方有一張怪臉。'],
       when='從聖馬可廣場往里亞托或聖若望及保祿大殿的路上順路。', stay='約 20～30 分鐘',
       hours=['週一至週六 10:30–17:00', '週日不開放參觀', '（Chorus 官網）'],
       price='約 €3.5（Chorus 官網沒寫金額，跟奇蹟聖母堂標同一價位，以現場為準）；也可以用 Chorus 教堂聯票。',
       links=[['Chorus 教堂（官網）', 'https://chorusvenezia.org/en/map/']]),
]
WEEK['zaccaria'] = ['10:00–12:00、16:00–18:00'] * 6 + ['16:00–18:00']
WEEK['formosa'] = ['10:30–17:00'] * 6 + ['']
WEEK['teatroitalia'] = ['08:00–21:00'] * 7   # 2026-12-06 (Google Maps)
WEEK['geremia'] = ['10:00–13:00、14:00–18:00'] * 6 + ['09:30–13:00、14:00–17:30']   # 2026-12-06 she: the box had no hours (Google Maps)
WEEK['rezzonico'] = ['10:00–17:00', '', '10:00–17:00', '10:00–17:00', '10:00–17:00', '10:00–17:00', '10:00–17:00']   # Mon..Sun, closed Tue
WEEK['mocenigo'] = ['', '10:00–17:00', '10:00–17:00', '10:00–17:00', '10:00–17:00', '10:00–17:00', '10:00–17:00']    # closed Mon
for e in SIGHTS:
    t = {k: v for k, v in e.items() if k not in ('ll', 'pass_', 'site')}
    if e.get('pass_'): t['pass'] = e['pass_']
    if e.get('site'): t['site'] = [urlparse(e['site']).netloc.replace('www.', ''), e['site']]
    t.setdefault('hours', ['全天開放']); t.setdefault('price', '免費。')
    spots.append(t); LL[e['id']] = e['ll']; GQ[e['id']] = e['latin'] + ', Venezia'

# ---- 2026-12-05 she: 2027 面具節 (Carnevale di Venezia). Official dates from carnevale.venezia.it (2027-01-23 … 02-09);
# the 2027 programme is not out yet, so the day pattern and the times below are her research (web, general pattern), worded
# without anything personal. carnival.js draws the button / time bar / 活動表 and removes it all from 2027-02-10 00:00 Venice time.
_CARN_OFF = '2027 完整節目表（威尼斯面具節官網）'; _CARN_URL = 'https://carnevale.venezia.it/programma-completo/'   # 2026-12-05 her link (was the home page)
_CARN_GUIDE = ['第一次看威尼斯嘉年華必讀（venicewalk 中文攻略）', 'https://venicewalk.com/2025/12/14/first-time-venice-carnival-what-changed-and-what-to-see/']   # 2026-12-05 her link
CARN_SPOTS = [
  dict(id='c_piazzetta', name='聖馬可小廣場水岸', latin='Piazzetta San Marco – Molo', ll=[45.4331816, 12.3392193],
       feature='聖馬可小廣場靠潟湖的水岸，貢多拉停靠處。面具節清晨常有穿華服、戴面具的人在這裡拍照，背景是潟湖和聖喬治馬焦雷島。'),
  dict(id='c_paglia', name='麥稈橋', latin='Ponte della Paglia', ll=[45.4336381, 12.3410121],
       feature='總督宮旁的石橋，站在橋上可以看嘆息橋。面具節清晨是華服面具玩家常拍照的地方。'),
  dict(id='c_cassiano', name='聖卡西亞諾廣場', latin='Campo San Cassiano', ll=[45.4396017, 12.3319135],
       feature='里亞托市場附近的小廣場，面具節期間是街頭表演的廣場之一（2027 年以官網節目表為準）。'),
  dict(id='c_darsena', name='兵工廠大水池（水上表演）', latin='Arsenale – Darsena Grande', ll=[45.4359252, 12.3539721],
       feature='兵工廠北側的大水池（Darsena Grande）。面具節晚上的水上表演（Arsenale Water Show）在這裡：每場約 45 分鐘，以潟湖水面當舞台，水上藝術家、舞者搭配高空水柱、雷射光雕和火焰特效說故事（2026 年主題是向奧林匹亞致敬的《Echoes of Olympia》）。',
       tips=['水上浮台（Floating Platforms）：蓋在水面上的看台，離表演最近、臨場感最強。', '岸邊階梯看台（Grandstands）：碼頭邊的高架座位，視野開闊，不容易被前排擋住。',
             '選位建議：Pontile B 的階梯看台、中間走道旁的位置。'],
       hours=['2026 年：2/6–2/8、2/12–2/17 每晚 18:45、21:00 兩場（各約 45 分鐘）', '2027 年日期和場次還沒公布'],
       when='晚上；21:00 場建議 20:15 左右到步行入口，或搭 20:00 的專屬接駁船。', stay='約 45 分鐘（加上進出場約 1.5～2 小時）',
       price='2026 年官網全票：18:45 場浮台第一區 €50、第二區 €40、第三區 €20，看台第一區 €45、第二區 €40；21:00 場浮台第一區 €45、第二區 €40，看台第一區 €40、第二區 €35。未滿 18 歲、家庭票另有優惠。',
       warn='全部對號入座、實名、不能退換，現場不賣票；2027 年的日期和場次還沒公布',
       remind=['官網沒寫幾點開放入場，只說遲到可能不能進場，或被安排到別的位置（可能要站著），而且不退費。21:00 場建議 20:15 左右到步行入口。',
               '視野好的區域越接近演出越容易賣完，開賣後盡早買。除了官網，也可以帶證件到 Venezia Unica 售票點買（羅馬廣場、Tronchetto、里亞托、聖馬可廣場 IAT Correr 等）。',
               '晚上潟湖水邊風很冷，要穿防風保暖的衣服；大型嘉年華禮服或蓬裙會占位子、不好走動，最好不要穿去。',
               '小雨、霧、風照常演出；天氣太差可能延後、修改或取消，取消時官網會公布退票方式。',
               '有火焰和巨響，官網強烈建議不要帶狗（包括裝在包包裡的小狗）。'],
       fold=dict(title='怎麼去水上表演：水上巴士、接駁船、走路',
                 intro='一般水上巴士和專屬接駁船下船的地方不一樣：水上巴士停「Bacini – Arsenale Nord」站，接駁船開到兵工廠北側的 Porta Nuova 塔（Torre di Porta Nuova）。兩個都在表演場地附近。',
                 cards_title='三種去法', cards=[
                   ['一般水上巴士（ACTV）', [['搭', '4.1、4.2、5.1、5.2 號線'], ['下船', 'Bacini – Arsenale Nord 站'], ['注意', '不要在名字很像的「Arsenale」站下船：那站在南邊的斯拉夫人堤岸，離會場要走約 30 分鐘。散場時 Bacini 碼頭常要排隊。']]],
                   ['專屬接駁船（CA 線）', [['上船', '聖撒迦利亞（San Zaccaria）A 碼頭；18:45 場 17:45 開、21:00 場 20:00 開'], ['下船', 'Torre di Porta Nuova（兵工廠北側大塔）'], ['票', '只限有表演門票的人，還要 ACTV 船票（CA 來回 €5、時段票或 Rete Unica 票）'], ['回程', '散場後有回程船回聖撒迦利亞，官網推薦搭這個']]],
                   ['走路', [['時間', '從聖馬可約 30 分鐘'], ['進場', 'Celestia 人行橋 → 兵工廠北區 Tesa 105 入口'], ['注意', '只有持票的人能進，現場不賣票']]]],
                 note='2026 年面具節官網資料；2027 年出發前再到官網確認。',
                 steps=None),
       links=[['兵工廠水上表演的地點和走法（容易迷路，臉書社團分享）', 'https://www.facebook.com/groups/584408401736023/posts/3462254523951382/'], ['水上表演購票與交通（面具節官網）', 'https://carnevale.venezia.it/en/arsenale-water-show/'], _ACTV_TT]),
  dict(id='c_bacini', name='Bacini 水上巴士站（水上表演入口）', latin='Bacini – Arsenale Nord', ll=[45.439226, 12.3573109],
       feature='兵工廠北區的水上巴士站（4.1、4.2、5.1、5.2 號線），離水上表演的入口最近。注意不是「Arsenale」站，那站要再走約 30 分鐘。',
       remind=['散場時這裡的碼頭常要排隊，官網建議搭專屬接駁船回聖撒迦利亞。', '班次看 ACTV 官方時刻表（4.1、4.2、5.1、5.2 號線）。'], links=[_ACTV_TT, ['兵工廠水上表演的地點和走法（容易迷路，臉書社團分享）', 'https://www.facebook.com/groups/584408401736023/posts/3462254523951382/']]),
  dict(id='c_portanuova', name='Porta Nuova 塔（接駁船下船處）', latin='Torre di Porta Nuova – Arsenale', ll=[45.436315, 12.359146],
       feature='兵工廠北側的大塔。水上表演的專屬接駁船（CA 線）從聖撒迦利亞 A 碼頭開到這裡下船，散場後也從這裡搭回程船回聖撒迦利亞。一般水上巴士不停這裡（一般水上巴士停 Bacini 站）。（2026 年官網資料）'),
  dict(id='c_zacc_ca', name='聖撒迦利亞 A 碼頭（水上表演接駁船）', latin='San Zaccaria – pontile A', ll=[45.43335, 12.34300],
       feature='水上表演的專屬接駁船（CA 線）從這裡出發，只限有水上表演門票的人：18:45 場 17:45 開、21:00 場 20:00 開，散場後回到這裡。上船要水上表演門票，再加 ACTV 船票（例如 CA 來回票 €5）。（2026 年官網資料）',
       remind=['聖撒迦利亞有好幾個碼頭，接駁船是 A 碼頭，到了看碼頭上的字母。']),
]
for e in CARN_SPOTS:
    t = {k: v for k, v in e.items() if k != 'll'}
    t.update(tier='面具節', cat='open', carn=True); t['links'] = t.get('links', []) + [[_CARN_OFF, _CARN_URL], _CARN_GUIDE]
    t.setdefault('hours', ['面具節期間（2027/1/23～2/9），活動時間看「面具節」的時間軸和活動表'])
    t.setdefault('price', '免費。')
    spots.append(t); LL[e['id']] = e['ll']; GQ[e['id']] = e['latin'] + ', Venezia'
CARN = dict(start='2027-01-23', last='2027-02-09', end='2027-02-10T00:00:00+01:00',
  short={'c_zacc_ca': '聖撒迦利亞 A 碼頭', 'c_portanuova': 'Porta Nuova 塔', 'c_bacini': 'Bacini 站', 'c_darsena': '兵工廠大水池'},
  srcNote='時間是網路整理的一般情況，不是 2027 官方節目表；官網公布後會更新。',
  links=[[_CARN_OFF, _CARN_URL], _CARN_GUIDE],
  phases=[
    dict(**{'from': '06:00', 'to': '10:00'}, title='安靜的華服時段', short='華服面具玩家趁人少出來拍照，可以近距離看服裝細節。', points=[
      '觀光客和街頭活動還沒開始，聖馬可廣場、柱廊、小橋邊常看到穿戴精緻面具和華服的人拍照、走動。',
      '大約 07:00～08:30 最多（2 月日出約 07:20～07:30），攝影師也會趁天剛亮出來。',
      '集中在聖馬可廣場、總督宮一樓柱廊、聖馬可小廣場靠潟湖的水岸（貢多拉停靠處），以及嘆息橋旁的麥稈橋。',
      '09:30～10:00 觀光人潮湧入後，這批華服玩家通常就陸續離開休息。']),
    dict(**{'from': '10:00', 'to': '14:00'}, title='廣場暖場與街頭表演', short='各廣場街頭表演第一波開始，人潮增加但還走得動。', points=[
      '各廣場（例如聖斯德望廣場、聖瑪格麗特廣場、聖卡西亞諾廣場）的街頭劇場、音樂、雜耍，多半在 10:30～13:00 上演第一波；聖馬可廣場也有面具和服裝展示。',
      '官網會在節慶前公布每天的街頭表演（Venice Carnival Street Show）時間和廣場；節目之外，也有很多人自己戴面具走動、拍照。',
      '人潮明顯增加，但還算走得動，適合邊走邊看，找個廣場坐一下。']),
    dict(**{'from': '14:00', 'to': '19:00'}, title='全天最高峰', short='節目最密、人最多；主幹道和里亞托橋一帶很擠。', points=[
      '聖馬可廣場主舞台通常在 14:30～17:30 有最美面具服裝競賽（Concorso della Maschera più Bella）和主題巡遊。',
      '各廣場的街頭表演在 15:00～18:30 最密集，照官方時刻表輪流上演。',
      '週末常有大型傳統活動（例如瑪麗亞節 Festa delle Marie 的遊行），日期看官網節目表。',
      '主幹道、里亞托橋和熱門碼頭會非常擠；不想人擠人可以往巷子走，或先回住處休息。']),
    dict(**{'from': '19:00', 'to': '24:00'}, title='街頭收場，換成定點大秀與舞會', short='街頭表演結束；晚上的重心是要買票的水上表演、歌劇和面具舞會。', points=[
      '戶外廣場的街頭表演多半在傍晚到 19:00 左右結束；一日遊旅客離開後，街道比下午安靜很多。',
      '聖馬可廣場和主幹道（Mercerie、新街 Strada Nova）還有餐廳、酒吧客人，不會變成空城；沒有餐廳的住宅小巷，20:30～21:00 以後就很安靜。',
      '晚上的重心是要買票的活動：兵工廠水上表演、鳳凰歌劇院、宮殿面具舞會；散場時人潮會集中往特定碼頭或出口，回程路線可以先看熟。',
      '晚上沿著燈光亮的主要道路走，或搭水上巴士回住處。']),
  ],
  events=[
    dict(id='dawn', title='華服面具玩家拍照', slots=[['07:00', '09:30']], where=['piazza', 'ducale', 'c_piazzetta', 'c_paglia'],
         note='天剛亮、觀光客還沒進島時最多，可以近距離看服裝細節。'),
    dict(id='piazza_show', title='聖馬可廣場面具與服裝展示', slots=[['10:00', '13:00']], where=['piazza'], note=''),
    dict(id='street_am', title='廣場街頭表演（上午場）', slots=[['10:30', '13:00']], where=['stefano', 'margherita', 'c_cassiano'],
         note='雜技、喜劇、音樂、偶戲輪流上演；2027 年的廣場和時間以官網節目表為準。'),
    dict(id='contest', title='最美面具服裝競賽與主題巡遊', slots=[['14:30', '17:30']], where=['piazza'],
         note='Concorso della Maschera più Bella，在聖馬可廣場主舞台。'),
    dict(id='street_pm', title='廣場街頭表演（下午場）', slots=[['15:00', '18:30']], where=['stefano', 'margherita', 'c_cassiano'],
         note='一天中表演最密集的時段。'),
    dict(id='water_e_go', tent=True, days=['2027-01-29', '2027-01-30', '2027-01-31', '2027-02-04', '2027-02-05', '2027-02-06', '2027-02-07', '2027-02-08', '2027-02-09'], title='水上表演 18:45 場：怎麼去', slots=[['17:45', '18:45']], where=['c_zacc_ca', 'c_portanuova', 'c_bacini'],
         legs=[['接駁船（CA 線）', '17:45 開船', 'c_zacc_ca', 'c_portanuova', '下船後走到大水池'], ['水上巴士 4.1／4.2／5.1／5.2', '', '各站', 'c_bacini', '下船後走到入口；不要在「Arsenale」站下']],
         note='18:45 開演。官網沒寫幾點開放入場，遲到可能不能進場，建議 18:00 前後到。接駁船只限有表演門票的人，另要 ACTV 船票。'),
    dict(id='water_e', tent=True, days=['2027-01-29', '2027-01-30', '2027-01-31', '2027-02-04', '2027-02-05', '2027-02-06', '2027-02-07', '2027-02-08', '2027-02-09'], title='兵工廠水上表演（18:45 場，約 45 分鐘）', slots=[['18:45', '19:30']], where=['c_darsena'],
         note='要買票、對號入座。2027 年還沒公布：先照 2026 年的排法推估（面具節第一個週末和最後一週，每晚兩場）。'),
    dict(id='water_l_go', tent=True, days=['2027-01-29', '2027-01-30', '2027-01-31', '2027-02-04', '2027-02-05', '2027-02-06', '2027-02-07', '2027-02-08', '2027-02-09'], title='水上表演 21:00 場：怎麼去', slots=[['20:00', '21:00']], where=['c_zacc_ca', 'c_portanuova', 'c_bacini'],
         legs=[['接駁船（CA 線）', '20:00 開船', 'c_zacc_ca', 'c_portanuova', '下船後走到大水池'], ['水上巴士 4.1／4.2／5.1／5.2', '', '各站', 'c_bacini', '下船後走到入口；不要在「Arsenale」站下']],
         note='21:00 開演。官網沒寫幾點開放入場，建議 20:15 前後到。接駁船只限有表演門票的人，另要 ACTV 船票。'),
    dict(id='water_l', tent=True, days=['2027-01-29', '2027-01-30', '2027-01-31', '2027-02-04', '2027-02-05', '2027-02-06', '2027-02-07', '2027-02-08', '2027-02-09'], title='兵工廠水上表演（21:00 場，約 45 分鐘）', slots=[['21:00', '21:45']], where=['c_darsena'],
         note='要買票、對號入座。2027 年還沒公布：先照 2026 年的排法推估。'),
    dict(id='water_back', tent=True, days=['2027-01-29', '2027-01-30', '2027-01-31', '2027-02-04', '2027-02-05', '2027-02-06', '2027-02-07', '2027-02-08', '2027-02-09'], title='水上表演散場：怎麼回去', slots=[['19:30', '20:00'], ['21:45', '22:15']], where=['c_portanuova', 'c_zacc_ca', 'c_bacini'],
         legs=[['接駁船（CA 線）', '散場後開', 'c_portanuova', 'c_zacc_ca', '官網推薦搭這個'], ['水上巴士 4.1／4.2／5.1／5.2', '', 'c_bacini', '各站', 'Bacini 碼頭常要排隊']],
         note='官網推薦搭接駁船回去。'),
    dict(id='weekend', tba=True, title='週末大型傳統活動（例如瑪麗亞節遊行）', slots=[], where=['piazza'], note='日期和路線看官網節目表。'),
  ],
  tips=[
    '一般商店、服飾店、工藝品和面具店多半 19:00～19:30 打烊；聖馬可、里亞托主幹道的部分觀光商店，面具節期間可能開到 20:00 左右。',
    '超市（Coop、Conad、Despar）大型門市通常開到 20:00～20:30，週日部分分店 19:30～20:00 就關。',
    '餐廳和小酒館（bacari）晚餐多從 19:00 開到 22:00～23:00；紀念品和日用品最好在 19:00 前買好。',
    '出發前 2～3 週上面具節官網，下載當天的 PDF 節目表存在手機裡。'])
for _e in CARN['events']:
    for _w in _e['where']: assert _w in LL, _w

# water-bus lines 1 and 2 (2026-11-27, she asked for the stops joined into lines): OSM route relations ACTV Linea 1 / Linea 2,
# chained in order; on the Grand Canal the two lines run side by side (offset 7 m each way) so both stay visible.
def _chain(pieces, start=None):
    pieces = [list(map(list, p)) for _, p in pieces]; line = pieces.pop(0) if start is None else pieces.pop(start)
    close = lambda p, q: abs(p[0] - q[0]) < 2e-5 and abs(p[1] - q[1]) < 2e-5
    while pieces:
        for k, pc in enumerate(pieces):
            if close(pc[0], line[-1]): line += pc[1:]; break
            if close(pc[-1], line[-1]): line += pc[::-1][1:]; break
            if close(pc[-1], line[0]): line = pc[:-1] + line; break
            if close(pc[0], line[0]): line = pc[::-1][:-1] + line; break
        else: break
        pieces.pop(k)
    return line
def _offset(line, m):
    out = []
    for i, p in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        dx, dy = (b[1] - a[1]) * KM[1], (b[0] - a[0]) * KM[0]; L_ = math.hypot(dx, dy) or 1
        out.append([round(p[0] + (dx / L_) * m / KM[0], 6), round(p[1] - (dy / L_) * m / KM[1], 6)])
    return out
_R = json.load(open(OUT + 'vap_routes_osm.json'))
_l1 = [x for x in _R['1'] if x[0] not in ('Piazzale Roma', 'Piazzale Roma - San Marco via Canale della Giudecca', 'Piazzale Roma - Ferrovia')
       and not x[0].startswith(('Arsenale', 'Giardini', "Sant'Elena"))]
L1 = _chain(_l1, start=[x[0] for x in _l1].index('Ferrovia - Piazzale Roma'))
if L1[0][1] > L1[-1][1]: L1 = L1[::-1]   # P.le Roma first
L2 = _chain(_R['2'])
def _near(line, ll): return min(range(len(line)), key=lambda i: (line[i][0] - ll[0]) ** 2 + (line[i][1] - ll[1]) ** 2)
# the side-by-side offset is done in screen pixels by venice_extra.js (2026-11-27: same gap at every zoom, she asked for more room);
# sh = this point runs together with the other line (within 40 m), only those points are pushed apart
def _dseg(p, line): return min(dist(p, q) for q in line)
def _proj(p, line):   # nearest point on a polyline (flat metres)
    best = None
    for q, r in zip(line, line[1:]):
        ax, ay = (q[1] - p[1]) * KM[1], (q[0] - p[0]) * KM[0]; bx, by = (r[1] - p[1]) * KM[1], (r[0] - p[0]) * KM[0]
        dx, dy = bx - ax, by - ay; t = max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy or 1))); x, y = ax + t * dx, ay + t * dy
        if best is None or math.hypot(x, y) < best[0]: best = (math.hypot(x, y), [p[0] + y / KM[0], p[1] + x / KM[1]])
    return best[1]
# on the Grand Canal both lines follow the canal's smooth centre line (canal.json): the raw routes zig-zag to every pier, and
# pushed apart on screen those zig-zags became kinks (2026-11-27)
def _sub_on(line, base, near_m=45):
    def pi(p):
        best = None
        for k, (q, r) in enumerate(zip(base, base[1:])):
            ax, ay = (q[1] - p[1]) * KM[1], (q[0] - p[0]) * KM[0]; bx, by = (r[1] - p[1]) * KM[1], (r[0] - p[0]) * KM[0]
            dx, dy = bx - ax, by - ay; t = max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy or 1))); x, y = ax + t * dx, ay + t * dy
            if best is None or math.hypot(x, y) < best[0]: best = (math.hypot(x, y), k + t, [p[0] + y / KM[0], p[1] + x / KM[1]])
        return best
    on = [pi(p)[0] < near_m for p in line]; out = []; k = 0
    while k < len(line):
        if not on[k]: out.append(line[k]); k += 1; continue
        e = k
        while e + 1 < len(line) and on[e + 1]: e += 1
        (_, ta, pa), (_, tb, pb) = pi(line[k]), pi(line[e])
        if e - k >= 2 and abs(tb - ta) > .5:
            mid = [list(q) for q in base[int(ta) + 1:int(tb) + 1]] if ta <= tb else [list(q) for q in base[int(tb) + 1:int(ta) + 1]][::-1]
            out += [pa] + mid + [pb]
        else: out += line[k:e + 1]
        k = e + 1
    return out
L1 = _sub_on(L1, CANAL); L2 = _sub_on(L2, CANAL)
# where line 2 runs with line 1, it takes line 1's own path (same points), so the two are pushed apart from the same centre line
# and stay parallel (a point-by-point snap zig-zagged and the lines crossed)
def _proj_i(p):
    best = None
    for k, (q, r) in enumerate(zip(L1, L1[1:])):
        ax, ay = (q[1] - p[1]) * KM[1], (q[0] - p[0]) * KM[0]; bx, by = (r[1] - p[1]) * KM[1], (r[0] - p[0]) * KM[0]
        dx, dy = bx - ax, by - ay; t = max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy or 1))); x, y = ax + t * dx, ay + t * dy
        if best is None or math.hypot(x, y) < best[0]: best = (math.hypot(x, y), k, [p[0] + y / KM[0], p[1] + x / KM[1]])
    return best[1], best[2]
_sh = [_dseg(p, L1) < 40 for p in L2]; _new = []; k = 0
while k < len(L2):
    if not _sh[k]: _new.append(L2[k]); k += 1; continue
    e = k
    while e + 1 < len(L2) and _sh[e + 1]: e += 1
    if e - k >= 2:
        (ia, pa), (ib, pb) = _proj_i(L2[k]), _proj_i(L2[e]); assert ia <= ib, (ia, ib)
        _new += [pa] + [list(q) for q in L1[ia + 1:ib + 1]] + [pb]
    else: _new += L2[k:e + 1]
    k = e + 1
L2 = _new
# 2026-12-06 she asked for the N night line: it runs the same loop as line 2 (Giudecca Canal + Grand Canal, main stops only) late at
# night, so it is drawn on line 2's own path as a third lane. Lanes (screen offset, in units of VGAP): where all three run together
# 1 = +1.7, 2 = 0, N = -1.7; where only 2 and N run (Giudecca Canal) 2 = +0.85, N = -0.85.
LN = [list(p) for p in L2]
_w1 = [_dseg(p, L2) < 40 for p in L1]; _w2 = [_dseg(p, L1) < 40 for p in L2]
VAP_ROUTES = [dict(ref='1', pts=[[round(p[0], 6), round(p[1], 6)] for p in L1], off=[1.7 if w else 0 for w in _w1]),
              dict(ref='2', pts=[[round(p[0], 6), round(p[1], 6)] for p in L2], off=[0 if w else 0.85 for w in _w2]),
              dict(ref='N', pts=[[round(p[0], 6), round(p[1], 6)] for p in LN], off=[-1.7 if w else -0.85 for w in _w2])]
_ordN = ['v_zaccaria', 'v_sangiorgio', 'v_zattere', 'v_proma', 'v_ferrovia', 'v_sanstae', 'v_rmercato', 'v_rialto', 'v_santoma', 'v_accademia', 'v_vallaresso']
for _k in _ordN:
    if 'N' not in VAPL[_k]['lines']: VAPL[_k]['lines'] = list(VAPL[_k]['lines']) + ['N']

# cards for the two lines (2026-11-27, she asked to open an introduction by tapping a line): built from the stops' own card
# text (hours, prices, reminders), cat 'base' (住宿與交通: no 去過 / 加入行程); hidden as pins, opened from the line
_vr = A['v_rialto']; _nm = {a['id']: a['name'] for a in ALL if a['cat'] == 'vap'}
_ord1 = ['v_proma', 'v_ferrovia', 'v_sanstae', 'v_rmercato', 'v_rialto', 'v_santoma', 'v_accademia', 'v_salute', 'v_vallaresso', 'v_zaccaria']
_ord2 = ['v_proma', 'v_ferrovia', 'v_rialto', 'v_santoma', 'v_accademia', 'v_vallaresso', 'v_zaccaria', 'v_sangiorgio', 'v_zattere']
for _k in _ord1: assert '1' in VAPL[_k]['lines'], _k
for _k in _ord2: assert '2' in VAPL[_k]['lines'], _k
_tip_dir, _tip_more, _tip_dock, _tip_pass, _tip_sun = _vr['remind']
assert _tip_dir.startswith('1 號線沿大運河每站都停') and _tip_sun.startswith('看夕陽')
_h1, _h2 = _vr['hours']; assert _h1.startswith('1 號線約每 10～20 分一班')
for ref, order, feat, hrs, extra in (
    ('1', _ord1, '沿大運河每站都停，最慢但最適合看風景；終點是麗都島（Lido）。', '1 號線約每 10～20 分一班（白天）；深夜改由 N 號夜間線', []),
    ('2', _ord2 + ['v_proma'], '環線：大運河段只停火車站、里亞托、聖托馬、學院等大站，比較快；另一半繞朱代卡運河（聖撒迦利亞 → 聖喬治島 → 扎泰雷 → 羅馬廣場）。', '2 號線約每 12 分一班（白天）；深夜改由 N 號夜間線', [_tip_sun])):
    spots.append(dict(id='vline' + ref, cat='base', name='水上巴士 %s 號線' % ref, latin='ACTV Linea %s' % ref,
                      feature=feat + '地圖上的站：' + ' → '.join(_nm[k] for k in order) + '。',
                      hours=[hrs, _h2], price=_vr['price'], remind=[_tip_dock, _tip_pass] + extra, site=_vr['site'] if isinstance(_vr['site'], list) else [urlparse(_vr['site']).netloc.replace('www.', ''), _vr['site']],
                      isLine=True, links=[_ACTV_TT]))
    LL['vline' + ref] = LL['v_rialto']; GQ['vline' + ref] = 'ACTV Linea %s, Venezia' % ref
spots.append(dict(id='vlineN', cat='base', name='水上巴士 N 號夜間線', latin='ACTV Linea N (notturna)',
                  feature='深夜代替 1、2 號線的夜間線，路線跟 2 號線差不多，繞一大圈：聖撒迦利亞 → 朱代卡運河 → Tronchetto → 羅馬廣場 → 火車站 → 大運河（只停主要站）→ 聖馬可，再往麗都島。地圖上的站：' + ' → '.join(_nm[k] for k in _ordN) + '。',
                  hours=['大約 23:30～04:00，每 30 分鐘一班', '班次以 ACTV 官方時刻表為準'], price=_vr['price'],
                  remind=['大運河上只停主要站：安康聖母、Ca\' Rezzonico 不停。', '聖喬治島站要停的話，先跟船員說。', '另外兩條夜間線 NLN、NMU 是往北邊島嶼（穆拉諾、布拉諾等），從新堤岸出發，地圖上沒有畫。', _tip_dock, _tip_pass],
                  site=_vr['site'] if isinstance(_vr['site'], list) else [urlparse(_vr['site']).netloc.replace('www.', ''), _vr['site']],
                  isLine=True, links=[_ACTV_TT]))
LL['vlineN'] = LL['v_rialto']; GQ['vlineN'] = 'ACTV Linea N, Venezia'

# 2026-12-06 she agreed: 外島 lines (3, 4.1/4.2, 12) behind a 外島 button, off by default; the 面具節 water-show stretch of
# 4.1/4.2/5.1/5.2 (San Zaccaria → Arsenale → Giardini → Sant'Elena → Bacini → Fondamente Nove) only in 面具節 mode.
# Paths are the OSM route relations (vap_isle_osm.json), not drawn by hand. 4.1/4.2 only the Fondamente Nove → Murano stretch (the
# rest of the loop runs on lines 1/2's water); the CA shuttle's own path is not published, so only its two piers are marked.
_I = json.load(open(OUT + 'vap_isle_osm.json')); _S = _I['stops']
VAP_ISLE = dict(lines=[dict(card='3', cls='3', pts=_I['3']), dict(card='4', cls='4', pts=_I['4']), dict(card='4', cls='4', pts=_I['murano']),
                       dict(card='12', cls='12', pts=_I['12']), dict(card='CA', cls='Carn', pts=_I['carn'], carn=True)],
                stops=[dict(name=n, card='12' if n in ('Mazzorbo', 'Burano', 'Murano Faro') else '4', ll=_S[n]) for n in
                       ('Murano Colonna', 'Murano Venier', 'Murano Da Mula', 'Murano Museo', 'Murano Navagero', 'Murano Faro', 'Mazzorbo', 'Burano')]
                      + [dict(name=n, card='CA', ll=_S[n], carn=True) for n in ('Arsenale', 'Giardini', "Sant'Elena", 'Celestia', 'Ospedale')])
_site = _vr['site'] if isinstance(_vr['site'], list) else [urlparse(_vr['site']).netloc.replace('www.', ''), _vr['site']]
for ref, nm, latin, feat, hrs, rem in (
    ('3', '水上巴士 3 號線（直達穆拉諾）', 'ACTV Linea 3 – Diretto Murano',
     '從羅馬廣場、火車站出發，穿過 Cannaregio 運河直達穆拉諾（Murano），不繞路。地圖上的站：羅馬廣場 → 火車站 → 穆拉諾 Colonna → Venier → Da Mula → Museo → Navagero。',
     ['白天班次，冬天班次較少', '班次以 ACTV 官方時刻表為準'], ['外島線預設不顯示：篩選列「水路交通」旁的「外島」打開。']),
    ('4', '水上巴士 4.1／4.2 號線', 'ACTV Linea 4.1 / 4.2',
     '繞威尼斯本島一圈的環線（4.1 和 4.2 方向相反），中途去穆拉諾。從新堤岸（Fondamente Nove）到穆拉諾最常搭這條。地圖只畫新堤岸 → 穆拉諾這段和穆拉諾島上的站，其他段和 1、2 號線同一片水域。',
     ['約每 20 分一班（白天）', '班次以 ACTV 官方時刻表為準'], ['面具節水上表演也可以搭這條到 Bacini 站。', '外島線預設不顯示：篩選列「水路交通」旁的「外島」打開。']),
    ('12', '水上巴士 12 號線（穆拉諾、布拉諾）', 'ACTV Linea 12',
     '從新堤岸出發，停穆拉諾 Faro → 馬佐博（Mazzorbo）→ 布拉諾（Burano），再往托切洛（Torcello）、Treporti。地圖畫到布拉諾。',
     ['約每 30 分～1 小時一班', '班次以 ACTV 官方時刻表為準'], ['去托切洛：有些班次直接停，或在布拉諾轉 9 號短程船；以官方時刻表為準。', '外島線預設不顯示：篩選列「水路交通」旁的「外島」打開。']),
    ('CA', '面具節：水上表演怎麼搭船', 'Carnevale – Arsenale water show boats',
     '水上巴士 4.1／4.2／5.1／5.2 都會停 Bacini 站（水上表演入口）。地圖上的紫色虛線：聖撒迦利亞 → Arsenale → Giardini → Sant\'Elena → Bacini → Celestia → Ospedale → 新堤岸，兩個方向都有船。',
     ['表演日傍晚', '班次以 ACTV 官方時刻表為準'],
     ['不要在「Arsenale」站下，那邊不是表演入口。', '接駁船（CA 線）：聖撒迦利亞 A 碼頭 → Porta Nuova 塔，只限有表演門票的人；船走哪條水路官方沒公布，地圖只標上下船點。', '散場時 Bacini 站常要排隊。'])):
    spots.append(dict(id='vline' + ref, cat='base', name=nm, latin=latin, feature=feat, hours=hrs, price=_vr['price'],
                      remind=rem + [_tip_pass], site=_site, isLine=True, links=[_ACTV_TT] + ([[_CARN_OFF, _CARN_URL]] if ref == 'CA' else [])))
    LL['vline' + ref] = _S['Murano Colonna'] if ref != 'CA' else _S['Celestia']; GQ['vline' + ref] = 'ACTV ' + latin.split(' –')[0] + ', Venezia'

# water-bus stops (yellow V) and traghetto crossings
VAP = [dict(id=a['id'], ll=LL[a['id']], name=VAPL[a['id']]['name'], lines=VAPL[a['id']]['lines']) for a in ALL if a['cat'] == 'vap']
FERRY = []
for a in ALL:
    if a.get('cross'):
        if a['id'] in TRAG_LINE: FERRY.append(TRAG_LINE[a['id']]); continue
        x1, y1, x2, y2 = a['cross']; d = [LL[a['id']][0] - aff(a['x'], a['y'])[0], LL[a['id']][1] - aff(a['x'], a['y'])[1]]
        FERRY.append([[p[0] + d[0], p[1] + d[1]] for p in (aff(x1, y1), aff(x2, y2))])

# shopping streets: pink, name in Chinese + the Italian on the street signs; clicking opens the street's card
shop_streets = []
for sid, d in zip(SHOP_IDS, SHOP_PATHS):
    pts = [aff(float(x), float(y)) for x, y in re.findall(r'([\d.]+) ([\d.]+)', d)]
    shop_streets.append(dict(id=sid, name=SHOPL[sid]['name'] + ' ' + SHOPL[sid]['orig'], pts=pts, at=0.5, cls='shop-street', minZoom=16.25))

days = [dict(k='0205', date='2/5', wd=4), dict(k='0206', date='2/6', wd=5), dict(k='0207', date='2/7', wd=6), dict(k='0208', date='2/8', wd=0)]   # 2026-12-05 she put her real dates back (her B&B is hidden, so dates are fine); was shifted to 2/12–2/15 since 11-27
CITY = {
  'key': 'venice', 'name': '威尼斯', 'title': '威尼斯', 'center': [45.4365, 12.3330], 'farKm': 15,
  'bounds': [[45.4255, 12.3150], [45.4470, 12.3530]], 'homeSpot': 'rialto', 'homeZoom': 15.5,
  'unitM': round(UNIT_M, 4), 'river': CANAL, 'riverLabel': dict(ll=[45.43615, 12.33140], text='大運河 Canal Grande'),
  'wall': None, 'streets': shop_streets, 'days': days,
  'tourSpots': ['piazza', 'rialto', 'accademia', 'salute', 'sanmarco'], 'hideSpot': 'bovolo',
  'demo': [dict(id='sanmarco', time='09:30', note='先上官網預約時段'), dict(id='ducale', time='11:00', note=''), dict(id='rialto', time='14:00', note='')],
}
city_js = 'const CITY = ' + json.dumps(CITY, ensure_ascii=False) + ';\n'
# ---- 2026-12-06 she: City Walk from her picture 「從聖露西亞車站散步到聖馬可廣場」. The line is the OSM walking route
# (routing.openstreetmap.de, fetched through her desktop browser) through the stops, out-and-back spurs removed: walk_station_sanmarco.json.
_WALK = json.load(open(OUT + 'walk_station_sanmarco.json'))
import math as _m
_wl = sum(_m.hypot((_WALK[i][0] - _WALK[i - 1][0]) * 111320, (_WALK[i][1] - _WALK[i - 1][1]) * 111320 * _m.cos(_m.radians(45.44))) for i in range(1, len(_WALK)))
_wkm, _wmin = round(_wl / 1000, 1), int(round(_wl / 80 / 5) * 5)
_WS = [('station', '聖露西亞火車站', '起點。出站往左手邊的 Lista di Spagna 街走。'),
       ('scalzi', '赤足橋', '車站正前方橫跨大運河的石橋，出發前先上橋拍大運河（不用過橋）。'),
       ('s_vagone', 'Trattoria Il Vagone', '車站旁的人氣小館。'),
       ('s_oppa', 'Oppa 韓式中式料理', '想吃亞洲菜時。'),
       ('geremia', '聖耶肋米亞教堂', '供奉聖露西亞，車站的名字就是來自她；順路進去看。'),
       ('guglie', '尖塔橋', '橋頭有四座小尖塔；過了橋就是卡納雷吉歐區。'),
       ('ghetto', '猶太區', '從尖塔橋往北走約 3 分鐘，想看可以繞過去。'),
       ('teatroitalia', '義大利劇院超市（Despar）', '老劇院改建的超市，進去抬頭看天花板的壁畫。'),
       ('cadoro', '黃金宮', '新街（Strada Nova）旁、大運河邊的哥德式宮殿。'),
       ('s_friedland', 'Fried Land', '炸海鮮外帶，可以邊走邊吃。'),
       ('chiodo', '釘子橋與仁慈橋', '從新街往北一點，沒有欄杆的老橋。'),
       ('apostoli', '十二使徒橋', '新街走到底就是這座橋。'),
       ('s_suso2', 'Suso 冰淇淋（分店）', '十二使徒橋往里亞托的路上。'),
       ('s_rizzo', 'Pastificio Giacomo Rizzo', '百年義大利麵專賣店，買伴手禮。'),
       ('rialto', '里亞托橋', '上橋看大運河。要去聖馬可不用過橋，下橋往聖巴托洛梅奧廣場。'),
       ('bartolomeo', '聖巴托洛梅奧廣場', '里亞托橋下的小廣場，在地人常約在這裡。'),
       ('s_saraceno', 'Ristorante Caffè Saraceno', '過里亞托橋到對岸（聖保羅區），運河邊的餐廳。'),
       ('s_zemei', 'Ostaria dai Zemei', '過橋到對岸，威尼斯小點 cicchetti。'),
       ('s_domori', 'Cantina Do Mori', '過橋到對岸，老字號小酒館。'),
       ('piazza', '聖馬可廣場', '終點。從聖巴托洛梅奧廣場沿梅爾切里亞街（Mercerie）走，從鐘塔下的拱門進廣場。')]
ROUTES = [dict(id='w_sanmarco', name='City Walk：從車站散步到聖馬可廣場', tag='車站→聖馬可',
  latin='Santa Lucia → Strada Nova → Rialto → Piazza San Marco',
  stops=[k for k, n, t in _WS], stopsText=[[n, t] for k, n, t in _WS],
  summary='約 %s 公里，純步行約 %d 分鐘（不含參觀、吃東西）。從聖露西亞火車站走新街（Strada Nova）到里亞托橋，再沿梅爾切里亞街到聖馬可廣場，全程走路、不用搭船。' % (_wkm, _wmin),
  why=['第一次到威尼斯最推薦的走法：一路是威尼斯的日常街道、橋和運河。', '沿路有不少推薦的小吃、冰淇淋和伴手禮店，可以邊走邊吃。'],
  plan=['只走路約 30～45 分鐘；順路進教堂、超市、吃東西，抓 2～3 小時。', '早上或傍晚走比較舒服；中午新街和里亞托橋一帶人最多。'],
  start='從聖露西亞火車站正門出來就是起點。',
  end='回車站可以搭水上巴士 1 或 2 號線（約半小時），或原路走回去。',
  tips=['跟著牆上黃色指標「Per Rialto」「Per S. Marco」走就不會迷路。', '新街、里亞托橋一帶人多，注意隨身物品。', '邊走邊吃要小心海鷗。'],
  ll=_WALK, marks=[], pill=_WALK[len(_WALK) // 2], pillText='%s km・步行約 %d 分' % (_wkm, _wmin))]
city_js += 'CITY.unWalk = true;\n'
city_js += '''CITY.tourExtra = [
  { sel: ".icon-btn.route", t: "City Walk", x: "推薦的散步路線，沿著真的街道畫出來；點路線或距離膠囊看路線介紹。" },
  { sel: ".icon-btn.shop-btn", t: "購物", x: "地圖上粉紅色的路是購物街，點路名看介紹；按這顆會再加上店家（粉紅色實心框）。" }
];
'''

CAT = '''const CAT = {
  paid: { label: "需購票／有營業時限", color: "var(--paid)" },
  free: { label: "免費景點", color: "var(--free)" },
  open: { label: "全天無時限", color: "var(--open)" },
  base: { label: "住宿與交通", color: "var(--ink)" },
  vap: { label: "水上巴士站", color: "var(--vap)" }
};'''
data = ('<script>\n' + CAT + '\nconst SPOTS = ' + json.dumps(spots, ensure_ascii=False) + ';\nconst LL = ' + json.dumps(LL)
        + ';\nconst VAP = ' + json.dumps(VAP, ensure_ascii=False) + ', FERRY_CROSS = ' + json.dumps(FERRY) + ', VAP_ROUTES = ' + json.dumps(VAP_ROUTES) + ', VAP_ISLE = ' + json.dumps(VAP_ISLE, ensure_ascii=False) + ';\n')

out = T
# Lucca-only pieces of the template
# (the hand-drawn Venice uses Lucca's label sizes, 19 / 14.5, so <style id="geo-city"> stays)
out = re.sub(r'<style id="lucca-only">.*?</style>\n?', '', out, count=1, flags=re.S)
out, _n = re.subn(r'<button class="icon-btn shop-btn lucca-only"', '<button class="icon-btn shop-btn"', out); assert _n == 2   # Venice keeps the 購物 buttons
_carn_btn = lambda i: ('<button class="icon-btn carn-btn" id="%s" type="button" aria-pressed="false" aria-label="2027 面具節：活動時間軸和活動表" data-tip="面具節">'
  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7.5c3-1.6 6-1.6 9 0 3-1.6 6-1.6 9 0 0 5-2.4 8.5-5.6 8.5-1.6 0-2.6-1.4-3.4-2.8-.8 1.4-1.8 2.8-3.4 2.8C5.4 16 3 12.5 3 7.5z" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"/>'
  '<ellipse cx="8" cy="10.3" rx="1.9" ry="1.2" fill="currentColor"/><ellipse cx="16" cy="10.3" rx="1.9" ry="1.2" fill="currentColor"/></svg></button>') % i
out, _n = re.subn(r'(<button class="icon-btn shop-btn" id="(f-shop|fs-shop-btn)"[^>]*>.*?</button>)',
                  lambda m: m.group(1) + _carn_btn('f-carn' if m.group(2) == 'f-shop' else 'fs-carn-btn'), out, flags=re.S); assert _n == 2, _n
# 2026-12-06 City Walk button (Rome's icon) after 距離模式, and the route picker (one chip for now)
_wb = re.sub(r' id="f-route"', '', re.search(r'<button class="icon-btn route"[^>]*>.*?</button>', RH, flags=re.S).group(0))
out, _n = re.subn(r'(<button class="icon-btn dist" id="(f-dist|fs-dist-btn)"[^>]*>.*?</button>)',
                  lambda m: m.group(1) + _wb.replace('class="icon-btn route"', 'class="icon-btn route"' + (' id="f-route"' if m.group(2) == 'f-dist' else ' id="fs-route-btn"')), out, flags=re.S)
assert _n == 2, _n
out = out.replace('    <div class="rad-card"', '    <div class="route-pick" id="route-pick" role="group" aria-label="選擇要顯示的 City Walk" hidden></div>\n    <div class="rad-card"', 1)
assert 'id="route-pick"' in out
_rb = open('/home/claude/travelplanner-kaili.github.io/_src/rome/real/build_rome.py').read()
_k0 = _rb.index("css = " + "'" * 3 + "<style>") + 9
_rcss = _rb[_k0:_rb.index("</style>\n" + "'" * 3, _k0) + 8]
out = out.replace('</head>', _rcss.replace('/* ===== Rome: City Walk, 購物 ===== */', '/* ===== City Walk (Rome styles, 2026-12-06) ===== */') + '\n</head>', 1)
_n0 = out.count('["plan", "route-pick", "shop-pick"]'); assert _n0 == 1, _n0
out = out.replace('["plan", "route-pick", "shop-pick"]', '["plan", "route-pick", "shop-pick", "carn-pane"]')
# ---- data, days, city ----
i = out.index('<script>\nconst CAT = {'); j = out.index('const DKEY = ', i)
out = out[:i] + data + out[j:]
out = out.replace('const DKEY = "trip-days-lucca"', 'const DKEY = "trip-days-venice"', 1)
out, n = re.subn(r'const WEEK = \{.*?\}, WEEK_PREFIX = \{.*?\}, WEEK_NODIM = new Set\(\[.*?\]\);',
                 lambda m: 'const WEEK = ' + json.dumps(WEEK, ensure_ascii=False) + ', WEEK_PREFIX = {}, WEEK_NODIM = new Set([]);', out, count=1, flags=re.S)
assert n == 1
out, n = re.subn(r'const CITY = \{.*?\n\};\n', lambda m: city_js, out, count=1, flags=re.S); assert n == 1
out, n = re.subn(r'CITY\.unitM = [\d.]+;\n', '', out, count=1); assert n == 1
out = out.replace('const VKEY = "trip-visited-lucca"', 'const VKEY = "trip-visited-venice"', 1)
out, n = re.subn(r'const GQ = [^\n]*', lambda m: 'const GQ = ' + json.dumps(GQ, ensure_ascii=False) + ';', out, count=1); assert n == 1
out = out.replace('const REPORT_MAP = "盧卡";', 'const REPORT_MAP = "威尼斯";', 1)
# 星期幾去: Venice days are Fri–Sun (spec 2026-11-15)
out = re.sub(r'(<button class="chip day" type="button" data-day="(\d)" aria-pressed=")(true|false)',
             lambda m: m.group(1) + ('true' if m.group(2) in '456' else 'false'), out)
# 【水路交通】 chip (2026-11-27, her idea): water bus + traghetti in one switch, in the 主要／推薦／次要 row (those show/hide, like this one)
out, n = re.subn(r'(<button class="chip tier sup" id="f-sup"[^>]*>.*?</button>)',
                 lambda m: m.group(1) + '<button class="chip vap-chip" type="button" aria-pressed="true" style="--c:var(--vap)" data-tip="水上巴士（黃色點線：圓點是 1 號線、虛線是 2 號線）和 €2 過河渡船"><span class="dot"></span>水路交通</button><span class="vap-sub"><button class="vsub" type="button" data-vs="main" aria-pressed="true" data-tip="1、2、N 號線">主要</button><button class="vsub" type="button" data-vs="isle" aria-pressed="false" data-tip="去穆拉諾、布拉諾的 3、4.1／4.2、12 號線">外島</button></span>', out, count=1, flags=re.S)
assert n == 1

# ---- drawer: Rome's, with the same real-map patches ----
dj = RH[RH.index('/* ---- Drawer ---- */'):RH.index('</script>', RH.index('/* ---- Drawer ---- */'))]
dj = re.sub(r'\n\s*\$\{s\.fromHotel \? `<div><dt>從飯店出發</dt>.*?: ""\}', '', dj, count=1)
dj = dj.replace('|| s.fromHotel ', '')
dj, _n = re.subn(r'const STRIKE_IDS = \[[^\]]*\];', 'const STRIKE_IDS = ["station", "proma"];', dj, count=1); assert _n == 1
src = open(LR + 'build_real.py').read()
a = src.index('drawer_js = drawer_js.replace(\n'); b = src.index("assert 'planToggle' in drawer_js and 'PDAYS.map' in drawer_js")
ns = {'drawer_js': dj}; exec(src[a:b], ns); dj = ns['drawer_js']
for k in ('planToggle', 'h-change', 'hotelFromLine', 'bindMineEdit', 'bindHotel'): assert k in dj, k
dj = dj.replace('例如：Hotel Ilaria', '例如：你的旅館或民宿名稱')
dj, _n = re.subn(r'\n\s*\$\{s\.stars \? `<p class="stars".*?</p>` : ""\}', '', dj, count=1); assert _n == 1
i = out.index('/* ---- Drawer ---- */'); j = out.index('</script>', i)
_rx = open('/home/claude/travelplanner-kaili.github.io/_src/rome/real/rome_extra.js').read()
_cw = _rx[_rx.index('/* ---- City Walk ---- */'):_rx.index('/* ---- 購物')].replace('"routeShow-rome"', '"routeShow-venice"')
assert 'routeShow-venice' in _cw
_vx = open(OUT + 'venice_extra.js').read().replace('/*CITYWALK*/', 'const ROUTES = ' + json.dumps(ROUTES, ensure_ascii=False) + ';\n' + _cw, 1)
out = out[:i] + dj + '\n' + _vx + '\nwindow.CARN = ' + json.dumps(CARN, ensure_ascii=False) + ';\n' + open(OUT + 'carnival.js').read() + out[j:]

# ---- page text ----
rep = [
  ('<title>盧卡古城景點地圖（真地圖版）</title>', '<title>威尼斯景點地圖（真地圖版）</title>'),
  ('<h1>盧卡古城景點地圖</h1>', '<h1>威尼斯景點地圖</h1>'),
  ('aria-label="盧卡古城地圖"', 'aria-label="威尼斯地圖"'),
  ('content="盧卡地圖"', 'content="威尼斯地圖"'),
  ('travelplanner-kaili.github.io/lucca/', 'travelplanner-kaili.github.io/venice/'),
  ('travelplanner-kaili.github.io/lucca', 'travelplanner-kaili.github.io/venice'),
  ('「盧卡地圖」圖示', '「威尼斯地圖」圖示'),
  ('Hotel Ilaria', '範例住宿'),
  ('43.8429, 10.5027', '45.4375, 12.3360'),
  ('最後只留城牆、道路和景點', '最後只留運河和景點'),
  ('（只留城牆、主要道路、購物商圈和景點）', '（只留大運河、購物街和景點）'),
  ('只留城牆、道路和景點', '只留運河和景點'),
  ('隱藏底圖：只留城牆、道路和景點', '隱藏底圖：只留運河和景點'),
  ('回到整個古城', '回到整張地圖'),
  ('「星期幾去」（預設是週三）', '「星期幾去」（預設是週五六日）'),
  ('盧卡古城', '威尼斯'),
]
for x, y in rep: out = out.replace(x, y)
for x, y in [('這是作者住的旅館（範例）。', '這是範例位置。'), ('" 是作者住的旅館。', '" 是範例位置。'),
             ('這是作者住的旅館，換成你的旅館', '這是範例位置，換成你的住宿')]:
    assert x in out, x; out = out.replace(x, y)
out = re.sub(r'<div class="eyebrow">[^<]*</div>', '<div class="eyebrow">Venezia · Veneto</div>', out, count=1)
# the location note (build_real.py) also under the drawer's forms (住宿, 自己加的點), which come from this city's own drawer
_lh = re.search(r'<small class="loc-help">.*?</small>', out).group(0)
out, _n = re.subn(r'(placeholder="Google 地圖網址，或 [\d.]+, [\d.]+"></label>)(?!<small class="loc-help">)', lambda m: m.group(1) + _lh, out)
assert out.count('<small class="loc-help">') == 3, out.count('<small class="loc-help">')

# ---- FAQ: Venice's 購物 and 水上巴士 questions join the basics (like Rome) ----
def faq_item(title):
    return re.search(r'<li class="faq-item"><p class="faq-q"><span class="n">Q\d+</span><span>' + re.escape(title) + r'</span>.*?</li>', H, flags=re.S).group(0)
shop_q = faq_item('想逛街買東西要去哪裡？'); vap_q = faq_item('地圖上黃色的 V 是什麼？').replace('地圖上黃色的 V 是什麼？', '地圖上黃色的點線是什麼？')
assert '地圖上橘色的路' in shop_q; shop_q = shop_q.replace('地圖上橘色的路', '地圖上粉紅色的路')
# 2026-11-27: lines 1/2 drawn as dotted lines; no ferry sentence (she: 不用 Q&A 再解釋)
assert '旁邊的數字是停靠的路線' in vap_q and '藍綠色小船則是 €2 的過河渡船（traghetto），兩種不一樣。' in vap_q
vap_q = re.sub(r'是水上巴士（vaporetto）站，旁邊的數字是停靠的路線，例如「1・2」就是 1 號、2 號線都停。點一下', '是水上巴士（vaporetto）的路線：圓點線是 1 號線、虛線是 2 號線、藍色點虛線是 N 號夜間線（深夜約 23:30～04:00），線上寫 1、2、N 的圓圈是停靠站。點線看路線介紹，點站', vap_q); assert '圓點線是 1 號線' in vap_q
vap_q = vap_q.replace('藍綠色小船則是 €2 的過河渡船（traghetto），兩種不一樣。', '')
assert '不想看可以在篩選列關掉「水上巴士站」。' in vap_q; vap_q = vap_q.replace('不想看可以在篩選列關掉「水上巴士站」。', '不想看可以在篩選列關掉「水路交通」（水上巴士和渡船一起關）。')
fi = out.index('<section class="faq"'); fj = out.index('</ol></section>\n</div>', fi) + len('</ol></section>')
faq = out[fi:fj]
num2title = dict(re.findall(r'<span class="n">(Q\d+)</span><span>([^<]*)</span>', faq))
def to_ref(m):
    body = re.sub(r'Q\d+', lambda q: '[[ref:%s]]' % num2title[q.group(0)] if q.group(0) in num2title else q.group(0), m.group(2))
    return m.group(1) + body + m.group(3)
faq = re.sub(r'(<p class="faq-a">)(.*?)(</p>)', to_ref, faq, flags=re.S)
faq = re.sub(r'(<p class="faq-gnote">)(.*?)(</p>)', to_ref, faq, flags=re.S)
anchor = re.search(r'<li class="faq-item"><p class="faq-q"><span class="n">Q\d+</span><span>手機上地圖太小？</span>', faq); assert anchor
faq = faq[:anchor.start()] + shop_q + vap_q + faq[anchor.start():]
k = [0]
def rn(m): k[0] += 1; return '<span class="n">Q%d</span>' % k[0]
faq = re.sub(r'<span class="n">Q\d+</span>', rn, faq)
title2num = {t: n for n, t in re.findall(r'<span class="n">(Q\d+)</span><span>([^<]*)</span>', faq)}
faq = re.sub(r'\[\[ref:([^\]]+)\]\]', lambda m: title2num[m.group(1)], faq)
out = out[:fi] + faq + out[fj:]

# ---- styles: Venice colours, canal, water bus, ferries, shops (Rome's 購物 look) ----
css = '''<style>
/* ===== Venice ===== */
:root { --shop-street: #C8457F; --ferry: #0E7C86; --vap: #E2B007; --vap2: #A86F00; --vapN: #2E4A9E; --vapI: #1E8A5A; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --shop-street: #F08CBA; --ferry: #3FB6C0; --vap: #F2C230; --vap2: #D9962B; --vapN: #9FB4FF; --vapI: #5FD39A; } }
:root[data-theme="dark"] { --shop-street: #F08CBA; --ferry: #3FB6C0; --vap: #F2C230; --vap2: #D9962B; --vapN: #9FB4FF; --vapI: #5FD39A; }
.icon-btn.shop-btn { border-color: var(--shop-street); color: var(--shop-street); }
:root { --carn: #5B3FD0; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --carn: #A898FF; } }
:root[data-theme="dark"] { --carn: #A898FF; }
.icon-btn.carn-btn { border-color: var(--carn); color: var(--carn); }
.icon-btn.carn-btn[aria-pressed="true"] { background: var(--carn); color: var(--paper); }
.spot.carn-dim { opacity: .3; }
.spot.carn-live .tab { border-color: var(--carn); border-width: 3px; }
.spot.carn-live .pin { box-shadow: 0 0 0 3px var(--paper), 0 0 0 6px var(--carn), 0 2px 8px rgba(0,0,0,.45); }
.spot.carn-live .pin::after { content: ""; position: absolute; left: 50%; top: 50%; width: 46px; height: 46px; margin: -23px 0 0 -23px; box-sizing: border-box; border-radius: 50%; border: 3px solid var(--carn); pointer-events: none; animation: pin-glow 1.3s ease-out infinite; }
@media (prefers-reduced-motion: reduce) { .spot.carn-live .pin::after { animation: none; opacity: .8; } }
.spot.carn-soon .pin { box-shadow: 0 0 0 3px var(--paper), 0 0 0 5px color-mix(in srgb, var(--carn) 55%, transparent); }
.carn-pane { position: absolute; left: max(10px, env(safe-area-inset-left, 0px)); top: 10px; z-index: 730; width: min(360px, calc(100% - 80px)); max-height: calc(100% - 90px); overflow: auto; background: var(--paper); color: var(--ink); border: 2px solid var(--carn); border-radius: 12px; box-shadow: 0 4px 16px rgba(0,0,0,.22); font: 14px/1.5 var(--f-body); }
.carn-pane[hidden] { display: none !important; }
.carn-pane .cp-head { display: flex; align-items: center; gap: 8px; padding: 8px 10px; background: color-mix(in srgb, var(--carn) 12%, var(--paper)); position: sticky; top: 0; }
.carn-pane .cp-head b { color: var(--carn); font-size: 15px; white-space: nowrap; }
.carn-pane .cp-range { font-size: 12px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.carn-pane .cp-table { margin-left: auto; font: 700 13px var(--f-body); padding: 4px 10px; border-radius: 999px; border: 2px solid var(--carn); background: var(--paper); color: var(--carn); cursor: pointer; white-space: nowrap; }
.carn-pane .cp-fold { border: 0; background: none; font-size: 16px; color: var(--carn); cursor: pointer; padding: 2px 4px; }
.carn-pane.folded .cp-body { display: none; }
.carn-pane .cp-body { padding: 8px 10px 10px; }
.carn-pane .cp-row { display: flex; gap: 8px; align-items: center; }
.carn-pane .cp-day { flex: 1; font: 600 14px var(--f-body); padding: 5px 6px; border: 1.5px solid var(--line); border-radius: 8px; background: var(--paper); color: var(--ink); }
.carn-pane .cp-now { font: 700 13px var(--f-body); padding: 5px 12px; border-radius: 999px; border: 2px solid var(--carn); background: var(--paper); color: var(--carn); cursor: pointer; }
.carn-pane .cp-now[aria-pressed="true"] { background: var(--carn); color: var(--paper); }
.carn-pane .cp-trow { margin-top: 6px; }
.carn-pane .cp-time { flex: 1; accent-color: var(--carn); }
.carn-pane .cp-tlab { font: 700 18px var(--f-body); color: var(--carn); min-width: 52px; text-align: right; }
.carn-pane .cp-note { margin: 6px 0 0; font-size: 12.5px; color: var(--muted); }
.carn-pane .cp-phase { margin-top: 8px; padding: 6px 8px; border-radius: 8px; background: color-mix(in srgb, var(--carn) 10%, var(--paper)); }
.carn-pane .cp-phase b { display: block; color: var(--carn); }
.carn-pane .cp-phase span { font-size: 13px; }
.carn-pane h5 { margin: 10px 0 4px; font-size: 13px; color: var(--muted); }
.carn-pane ul { list-style: none; margin: 0; padding: 0; }
.carn-pane li { padding: 5px 0; border-bottom: 1px dashed var(--line); }
.carn-pane li.is-live b { color: var(--carn); }
.cp-legs { margin-top: 4px; display: grid; gap: 6px; }
.cp-legrow { border-left: 3px solid var(--carn); padding: 2px 0 2px 8px; }
.cp-legrow > b { display: block; font-size: 13px; color: var(--ink); }
.cp-legrow > b i { font-style: normal; color: var(--carn); margin-left: 6px; }
.cp-legafter { display: block; font-size: 12px; color: var(--muted); margin-top: 1px; }
.cp-legline { display: flex; flex-wrap: wrap; align-items: center; gap: 4px; margin-top: 2px; }
.cp-legline .cp-arrow { font-weight: 800; color: var(--carn); }
.cp-legline small { display: block; width: 100%; color: var(--muted); font-size: 12px; }
.cp-legtxt { font-size: 12.5px; font-weight: 700; color: var(--muted); }
.cp-se { font-size: 11px; font-weight: 800; color: var(--paper); background: var(--carn); border-radius: 4px; padding: 0 4px; margin-right: 3px; align-self: center; }
.cp-enote { display: block; font-size: 12px; color: var(--muted); margin-top: 4px; }
.cp-tent { font-style: normal; font-size: 11px; font-weight: 700; padding: 0 6px; margin-right: 4px; border-radius: 999px; border: 1.5px dashed var(--carn); color: var(--carn); vertical-align: 1px; white-space: nowrap; }
.carn-pane .cp-when { display: block; font-size: 12px; color: var(--muted); }
.carn-pane .cp-where { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 3px; }
.cp-place { font: 600 12.5px var(--f-body); padding: 2px 8px; border-radius: 999px; border: 1.5px solid var(--carn); background: var(--paper); color: var(--carn); cursor: pointer; }
.cp-add { font: 600 12px var(--f-body); padding: 2px 8px; margin-left: 4px; border-radius: 999px; border: 1.5px dashed var(--route, #D97706); background: var(--paper); color: var(--route, #D97706); cursor: pointer; }
.cp-add.on { border-style: solid; background: var(--route, #D97706); color: var(--paper); }
.carn-pane .cp-src, .d-carn .cp-src { margin: 8px 0 0; font-size: 11.5px; color: var(--muted); }
.carn-table { position: fixed; inset: 0; z-index: 3000; background: rgba(0,0,0,.45); display: flex; align-items: flex-start; justify-content: center; overflow: auto; padding: 24px 12px; }
.carn-table[hidden] { display: none !important; }
.carn-table .ct-box { position: relative; background: var(--paper); color: var(--ink); max-width: 760px; width: 100%; border-radius: 14px; border-top: 6px solid var(--carn); padding: 18px 20px 22px; font: 15px/1.6 var(--f-body); }
.carn-table h3 { margin: 0 34px 4px 0; color: var(--carn); }
.carn-table h4 { margin: 18px 0 6px; }
.carn-table .ct-x { position: absolute; right: 10px; top: 8px; width: 36px; height: 36px; border-radius: 50%; border: 2px solid var(--line); background: var(--paper); font-size: 20px; cursor: pointer; color: var(--ink); }
.carn-table .ct-src { font-size: 13px; color: var(--muted); margin: 0; }
.carn-table .ct-phases { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 10px; }
.carn-table .ct-phases section { padding: 8px 10px; border-radius: 10px; background: color-mix(in srgb, var(--carn) 8%, var(--paper)); }
.carn-table .ct-phases b { color: var(--carn); }
.carn-table .ct-phases ul { margin: 4px 0 0; padding-left: 18px; font-size: 14px; }
.carn-table table { width: 100%; border-collapse: collapse; font-size: 14px; }
.carn-table th, .carn-table td { text-align: left; vertical-align: top; padding: 6px 6px; border-bottom: 1px solid var(--line); }
.carn-table td:first-child { white-space: nowrap; font-weight: 700; color: var(--carn); }
.carn-table td small { display: block; color: var(--muted); font-size: 12.5px; }
.carn-table td .cp-place { margin: 2px 2px 2px 0; }
.carn-table .ct-day { font: 600 14px var(--f-body); margin-left: 6px; padding: 3px 6px; border-radius: 8px; border: 1.5px solid var(--line); background: var(--paper); color: var(--ink); }
.carn-table .ct-links a { color: var(--carn); font-weight: 700; }
.d-carn { margin: 0 0 12px; padding: 8px 10px; border-left: 4px solid var(--carn); border-radius: 6px; background: color-mix(in srgb, var(--carn) 8%, var(--paper)); }
.d-carn h4 { margin: 0 0 4px; color: var(--carn); font-size: 14px; }
.d-carn ul { margin: 0; padding-left: 18px; font-size: 14px; }
.d-carn small { display: block; color: var(--muted); }
.fold-blk { margin: 14px 0 4px; border: 1.5px solid var(--line); border-radius: 10px; background: var(--paper); }
.fold-blk > summary { cursor: pointer; padding: 10px 12px; font-weight: 700; color: var(--route, #B5541C); list-style: none; display: flex; justify-content: space-between; gap: 8px; }
.fold-blk > summary::-webkit-details-marker { display: none; }
.fold-blk > summary::after { content: "展開 ▾"; font-size: 12.5px; font-weight: 600; white-space: nowrap; color: var(--muted); }
.fold-blk[open] > summary::after { content: "收起 ▴"; }
.fold-blk .fb-in { padding: 0 12px 12px; font-size: 14.5px; line-height: 1.6; }
.fold-blk p { margin: 0 0 8px; }
.fold-blk .fb-fig { margin: 4px 0 10px; }
.fold-blk .fb-fig img { display: block; width: 100%; max-width: 420px; height: auto; margin: 0 auto; border-radius: 8px; background: #fff; border: 1px solid var(--line); }
.fold-blk .fb-fig figcaption { font-size: 12.5px; color: var(--muted); text-align: center; margin-top: 4px; }
.fold-blk h5 { margin: 14px 0 6px; font-size: 14px; color: var(--ink); border-left: 4px solid var(--route, #B5541C); padding-left: 8px; }
.fold-blk table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
.fold-blk th { text-align: left; font-weight: 700; background: color-mix(in srgb, var(--route, #B5541C) 10%, var(--paper)); padding: 5px 6px; }
.fold-blk td { padding: 5px 6px; border-bottom: 1px solid var(--line); vertical-align: top; }
.fold-blk td:first-child { font-weight: 700; white-space: nowrap; }
.fold-blk td.none { color: var(--muted); text-align: center; }
.fold-blk small { display: block; color: var(--muted); font-size: 12.5px; margin-top: 4px; }
.fold-blk dl { margin: 0; }
#drawer .fold-blk dl { display: block; margin: 0; }
#drawer .fold-blk dt { font: 700 14px/1.5 var(--f-body); color: var(--ink); text-transform: none; letter-spacing: 0; margin: 8px 0 0; }
#drawer .fold-blk dd { font-size: 14px; line-height: 1.55; margin: 1px 0 0; color: var(--ink); }
.fold-blk ol, .fold-blk .fb-ul { margin: 0; padding-left: 20px; }
.fold-blk .fb-ul li { margin: 3px 0; }
.fold-blk .fb-card { border: 1px solid var(--line); border-radius: 8px; padding: 8px 10px; margin: 0 0 8px; }
.fold-blk .fb-card > b { display: block; color: var(--route, #B5541C); margin-bottom: 4px; }
.fold-blk .fb-row { display: grid; grid-template-columns: 3.2em 1fr; gap: 6px; font-size: 14px; line-height: 1.55; padding: 2px 0; }
.fold-blk .fb-row > span:first-child { font-weight: 700; color: var(--muted); }
.fold-blk ol li { margin: 3px 0; }
.mapbox.fs .carn-pane { top: calc(var(--fsbar, 56px) + 6px); max-height: calc(100% - var(--fsbar, 56px) - 80px); }
@media (max-width: 640px) { .carn-pane { width: calc(100% - 20px); max-height: 46%; font-size: 13.5px; } .carn-table { padding: 0; } .carn-table .ct-box { border-radius: 0; min-height: 100%; padding: 14px 14px 22px; } .carn-table th:nth-child(3), .carn-table td:nth-child(3) { min-width: 120px; } }
/* 2026-12-06 her phone screenshot: in three narrow columns the gray notes wrapped one or two characters a line and the table got very long.
   On a phone each row is stacked: time on top, then the activity and its note, then the places — each at full width. */
@media (max-width: 640px) {
  .carn-table thead { display: none; }
  .carn-table table, .carn-table tbody, .carn-table tr, .carn-table td { display: block; width: auto; }
  .carn-table tr { padding: 10px 0; border-bottom: 1px solid var(--line); }
  .carn-table td { border: 0; padding: 0; min-width: 0 !important; }
  .carn-table td:first-child { margin-bottom: 2px; }
  .carn-table td:nth-child(3) { margin-top: 6px; }
}
.icon-btn.shop-btn[aria-pressed="true"] { background: var(--shop-street); color: var(--paper); }
.ic.ic-shop { border-color: var(--shop-street); color: var(--shop-street); }
.spot.shopbox .tab { background: var(--c); }
.spot.shopbox .tab .t-name, .spot.shopbox .tab .t-more { color: var(--paper); }
.leaflet-pane path.street-band.shop-street { stroke: var(--shop-street); stroke-opacity: .5; cursor: pointer; }
#lmap.base-faded .leaflet-pane path.street-band.shop-street { stroke-opacity: .7; }
.street-name.shop-street span { color: var(--shop-street); cursor: pointer; pointer-events: auto; }
.street-name.shop-street span:hover { text-decoration: underline; }
/* the Grand Canal stays clear (she finds her way by the canals): same strength as the Tiber rule */
.leaflet-pane path.ferry-line { stroke: var(--ferry); stroke-width: 3; stroke-dasharray: 5 4; stroke-linecap: round; fill: none; }
.vap-mark .v { position: absolute; left: -18px; top: -18px; width: 36px; height: 36px; border-radius: 50%; cursor: pointer; font-size: 0; }   /* tap area */
/* 2026-11-27 (later): lines 1 and 2 are dotted lines on the water (1 = round dots, 2 = dashes) ; every stop is a numbered circle (1 / 2) on its line(s), above the lines */
.leaflet-pane path.vap-route { fill: none; stroke-linecap: round; stroke-linejoin: round; }
.leaflet-pane path.vap-r1 { stroke: var(--vap); stroke-width: 4.5; stroke-dasharray: 0 8; }
.leaflet-pane path.vap-r2 { stroke: var(--vap2); stroke-width: 3; stroke-dasharray: 9 6; stroke-linecap: butt; }
.leaflet-pane path.vap-rN { stroke: var(--vapN); stroke-width: 3; stroke-dasharray: 10 4 2 4; stroke-linecap: butt; }
.vap-mark .vc { --d: calc(19px * var(--vs, 1)); position: absolute; left: 0; top: 0; width: var(--d); height: var(--d); margin: calc(var(--d) / -2) 0 0 calc(var(--d) / -2); box-sizing: border-box; border-radius: 50%; display: grid; place-items: center; font: 800 calc(11.5px * var(--vs, 1))/1 var(--f-body); border: calc(2px * var(--vs, 1)) solid var(--paper); box-shadow: 0 1px 3px rgba(0,0,0,.4); cursor: pointer; }
.vap-mark .vc1 { background: var(--vap); color: #2A2000; }
.vap-mark .vc2 { background: var(--vap2); color: #fff; }
.vap-mark .vcN { background: var(--vapN); color: #fff; }
.vap-mark .vc0 { --d: calc(14px * var(--vs, 1)); background: var(--paper); border: calc(3.5px * var(--vs, 1)) solid #8A6A00; }
.vap-mark .vl { position: absolute; left: var(--lx, 12px); top: var(--ly, 0px); transform: translateY(-50%); white-space: nowrap; font: 700 12.5px/1.2 var(--f-body); color: var(--ink); background: var(--paper); border: 1.5px solid #8A6A00; border-radius: 999px; padding: 2px 7px; box-shadow: 0 1px 3px rgba(0,0,0,.25); cursor: pointer; }
.vap-mark[data-al="r"] .vl { transform: translate(-100%, -50%); }
.vap-mark[data-al="t"] .vl { transform: translate(-50%, -100%); }
.vap-mark[data-al="b"] .vl { transform: translate(-50%, 0); }
.vap-mark .vl i { font-style: normal; font-weight: 600; font-size: 11px; color: var(--muted); }
.vap-mark .vl b { color: #8A6A00; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .vap-mark .vl b { color: var(--vap); } }
:root[data-theme="dark"] .vap-mark .vl b { color: var(--vap); }
#lmap.vap-small .vap-mark .vl { display: none; }
#lmap.dist .vap-mark, #lmap.planning .vap-mark { opacity: .45; }
.chip.vap-chip .dot { background: linear-gradient(90deg, var(--vap) 50%, var(--ferry) 50%); }
.vap-sub { display: inline-flex; gap: 2px; margin-left: 2px; vertical-align: middle; }
.vap-sub .vsub { font: 600 11.5px/1 var(--f-body); padding: 5px 8px; border-radius: 999px; border: 1px solid var(--line, #ccc); background: var(--paper); color: var(--muted); cursor: pointer; }
.vap-sub .vsub[aria-pressed="true"] { background: color-mix(in srgb, var(--vap) 28%, var(--paper)); color: var(--ink); border-color: #8A6A00; }
.vap-sub .vsub[data-vs="isle"][aria-pressed="true"] { background: color-mix(in srgb, var(--vapI) 25%, var(--paper)); border-color: var(--vapI); }
.vap-sub.off .vsub { opacity: .4; }
.leaflet-pane path.vap-r3 { stroke: var(--vapI); stroke-width: 4; stroke-dasharray: 0 8; }
.leaflet-pane path.vap-r4 { stroke: var(--vapI); stroke-width: 3; stroke-dasharray: 9 6; stroke-linecap: butt; }
.leaflet-pane path.vap-r12 { stroke: var(--vapI); stroke-width: 3; stroke-dasharray: 14 5 3 5; stroke-linecap: butt; }
.leaflet-pane path.vap-rCarn { stroke: var(--carn); stroke-width: 3.5; stroke-dasharray: 9 6; stroke-linecap: butt; }
.isle-mark .d { position: absolute; left: -6px; top: -6px; width: 12px; height: 12px; box-sizing: border-box; border-radius: 50%; background: var(--paper); border: 3px solid var(--vapI); cursor: pointer; }
.isle-mark.carn .d { border-color: var(--carn); }
.isle-mark .n { position: absolute; left: 9px; top: 0; transform: translateY(-50%); white-space: nowrap; font: 700 11.5px/1.2 var(--f-body); color: var(--ink); background: var(--paper); border: 1.5px solid var(--vapI); border-radius: 999px; padding: 1px 6px; cursor: pointer; }
.isle-mark.carn .n { border-color: var(--carn); }
#lmap.vap-small .isle-mark .n { display: none; }
/* traghetto boxes: dashed, lightly teal, so they read as a different set from the places (2026-11-27) */
.spot.is-ferry .tab { border-style: dashed; background: color-mix(in srgb, var(--ferry) 10%, var(--paper)); }
/* the four Grand Canal bridges are drawn as a bridge across the canal instead of a round pin (2026-11-27) */
.bridge-name span { position: absolute; left: 0; top: 0; white-space: nowrap; transform: translate(-50%, -50%) rotate(var(--ta)) translateY(calc(var(--bh, 9px) / 2 + 9px)); font: 700 10px var(--f-body); font-size: clamp(9px, calc(10.5px * var(--ls, 1)), 12px); color: var(--ink); -webkit-text-stroke: 2.5px var(--paper); paint-order: stroke fill; text-shadow: 0 1px 3px rgba(0,0,0,.25); cursor: pointer; }
.spot.nolab .tab, .spot.nolab .leader { display: none; }
#drawer[data-spot^="vline"] .d-plan { display: none; }   /* a boat line is not a place to put in a day */
#lmap.dist .bridge-name, #lmap.planning .bridge-name { opacity: .55; }
#lmap .spot.is-bridge .pin { width: 0; height: 0; left: 0; top: 0; border: 0; background: none; box-shadow: none; }
#lmap .spot.is-bridge .pin::before { content: ""; position: absolute; width: var(--bw, 30px); height: var(--bh, 9px); left: calc(var(--bw, 30px) / -2); top: calc(var(--bh, 9px) / -2);
  box-sizing: border-box; background: var(--paper); border-top: 2.5px solid var(--pc, var(--c)); border-bottom: 2.5px solid var(--pc, var(--c)); border-radius: 1px;
  box-shadow: 0 1px 3px rgba(0,0,0,.35); transform: rotate(var(--ba, 0deg)); }
.tip-map { white-space: nowrap; }
dd.tr h4 { margin: 8px 0 4px; font-size: 13px; }
</style>
'''
out = out.replace('</head>', css + '</head>', 1)
MAP_UPDATED = re.search(r'const MAP_UPDATED = "([^"]+)"', out).group(1)
# the fold-out menu in a restaurant's card (2026-11-27, Al Nono Risorto)
_m = "${s.remind ? `<div><dt>小提醒</dt><dd>${list(s.remind)}</dd></div>` : \"\"}"
assert out.count(_m) == 1, out.count(_m)
out = out.replace(_m, _m + "\n      ${s.menu ? `<div class=\"menu-blk\"><dt>${esc((s.menuTitle || [\"菜單（中英對照）\"])[0])} <span class=\"t-menuic\" title=\"有翻譯菜單\"><svg viewBox='0 0 24 24' width='1em' height='1em' aria-hidden='true' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linejoin='round' stroke-linecap='round'><path d='M6 2.5h8l4.5 4.5v14.5H6z'/><path d='M14 2.5V7h4.5'/><path d='M9 12h6.5M9 15.5h6.5M9 19h4'/></svg></span></dt><dd><details><summary>${esc((s.menuTitle || [0, \"展開菜單（照店家菜單照片翻譯）\"])[1])}</summary>${s.menu.map(([h, rows]) => `<h4>${esc(h)}</h4><ul class=\"menu-list\">${rows.map(([it, en, zh, p]) => `<li>${p ? `<span class=\"mi-p\">€${esc(p)}</span>` : \"\"}<b>${esc(it)}</b>${en ? `<br><span class=\"mi-en\">${esc(en)}</span>` : \"\"}<br>${esc(zh)}</li>`).join(\"\")}</ul>`).join(\"\")}${s.menuNote ? list(s.menuNote) : \"\"}</details></dd></div>` : \"\"}", 1)
_c = 'closest("a, button, input, select, textarea, summary, [role=button]")'
assert out.count(_c) == 1
out = out.replace(_c, 'closest("a, button, input, select, textarea, summary, [role=button], .menu-blk")', 1)   # reading the long menu: a tap there does not close the card
out = out.replace('</head>', '<style>.menu-blk details summary { cursor: pointer; font-weight: 700; color: var(--route, #B5541C); } .menu-blk h4 { margin: 12px 0 4px; } .menu-list { list-style: none; padding: 0; margin: 0; } .menu-list li { padding: 5px 0; border-bottom: 1px dashed var(--line); line-height: 1.45; } .menu-list .mi-p { float: right; font-weight: 700; margin-left: 8px; } .menu-list .mi-en { font-size: .88em; color: var(--muted); font-style: italic; }</style>\n</head>', 1)
open(OUT + 'venice-real.html', 'w').write(out)
open(OUT + 'version.json', 'w').write(json.dumps({'updated': MAP_UPDATED}))
print('ok', len(out), 'spots', len(spots), 'vap', len(VAP), 'ferries', len(FERRY), 'unitM', round(UNIT_M, 3))

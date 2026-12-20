"""Rome real-map version: the Lucca real map (lucca-real.html, freshly built) is the template;
Rome's data, drawer, City Walk and shopping replace the Lucca-only parts."""
import json, re, subprocess, datetime as dt
import numpy as np
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..')); import menu_more as _MM   # 2026-12-05
from ratings import RATING as _RATING, KIND as _KIND   # 2026-12-05 Google 評分

LR = '/home/claude/lucca/real/'
RR = '/home/claude/rome/'
OUT = RR + 'real/'
subprocess.run(['python3', LR + 'build_real.py'], check=True, cwd=LR, capture_output=True)
T = open(LR + 'lucca-real.html').read()
H = open(RR + '羅馬地圖.html').read()
D = json.load(open(RR + 'data.json'))

def jcut(name, nxt):
    i = H.index('const %s = ' % name) + len('const %s = ' % name); j = H.index(';\nconst %s' % nxt, i)
    return json.loads(H[i:j])
SPOTS = jcut('SPOTS', 'ROUTES'); ROUTES = jcut('ROUTES', 'EDGES')
BASEJ = H[H.index('const BASE = ') + 13:H.index(';\n', H.index('const BASE = '))]
BASE = json.loads(BASEJ)

# svg x,y → lat,lng (the drawn map is an exact affine of the real one)
X = np.array([[s['x'], s['y'], 1] for s in D['spots']]); Y = np.array([[s['lat'], s['lon']] for s in D['spots']])
A = np.linalg.lstsq(X, Y, rcond=None)[0]
def ll(p): v = np.array([p[0], p[1], 1]) @ A; return [round(float(v[0]), 6), round(float(v[1]), 6)]
DD = {s['id']: s for s in D['spots']}

LL = {s['id']: [DD[s['id']]['lat'], DD[s['id']]['lon']] for s in SPOTS}
WEEK, WPRE, NODIM, KEEP = {}, {}, [], []
DROP = {'x', 'y', 'lx', 'ly', 'slx', 'sly', 'ux', 'uy', 'nx', 'ny', 'W', 'mapLines', 'fromHotel', 'week'}
# 2026-11-27: shop boxes on the map say what the shop is for (her idea: 「便宜 Venchi」), the name comes small after it
import sys as _sys; _sys.path.insert(0, '/home/claude/travelplanner-kaili.github.io/_src/rome/real'); _sys.path.insert(0, '/home/claude/travelplanner-kaili.github.io/_src/lucca/real')
from menu_armando import MENU as _AR_MENU, MENU_NOTE as _AR_NOTE
from menu_peroni import MENU as _PE_MENU, MENU_NOTE as _PE_NOTE
import menu_blk as _menu_blk
SLOGAN = {'s_sordi': '玻璃頂拱廊商場', 's_sermoneta': '手工皮手套', 's_castroni': '高級食材伴手禮', 's_castroni_ott': '便宜 Venchi',
          's_mercato': '車站美食市集', 's_boccione': '瑞可塔櫻桃派', 's_testaccio_mkt': '在地市場・熟食', 's_pantheonshops': '手工紙品・封蠟', 's_raku': '絕美時鐘', 's_sorpasso': '在地餐酒館・冷盤', 's_miscele': '隱藏版蝦燉飯', 's_pompi': '提拉米蘇老店', 's_armando': '米其林推薦羅馬菜', 's_peroni': '免訂位不午休小酒館'}
# 2026-12-19 she: her own audio guides (SoundOn podcast episodes). A spot with one gets a headphones mark after its name on the map
# and a 「語音導覽」 link in its card (engine.js, last block). Add more as {spot id: [link text, url]}.
# 2026-12-19 she: compact. One play icon plays the mp3 kept on this site (rome/audio/) right in the card; offline listening is left to the
# podcast apps' own download, so the card only links them (small chips). Add more as {spot id: dict(mp3=, len=, apps=[[name, url], ...])}.
# 2026-12-19 she: no in-map player or mp3 on the site any more (listen in the apps: background play, offline download).
# The app buttons open the episode itself, not the show page (share-tracking ?si= left off). SoundOn link dropped.
AUDIO = {'ignazio': dict(len='4:21', apps=[['Spotify', 'https://open.spotify.com/episode/5Jii3bSXVevGLGmGKeZCR0'], ['KKBOX', 'https://podcast.kkbox.com/tw/episode/TYURAMWK1Oeg5kOFq9']]),
         'gesu': dict(len='5:20', apps=[['Spotify', 'https://open.spotify.com/episode/503zjCAyyxCObOXPBTh8OO'], ['KKBOX', 'https://podcast.kkbox.com/tw/episode/HYnqqETqL7KhRL9zvR']]),
         'gioacchino': dict(len='4:03', apps=[['Spotify', 'https://open.spotify.com/episode/0AWhdJdoSy9yQT7PhfqXwh'], ['KKBOX', 'https://podcast.kkbox.com/tw/episode/TaQIbPoabVAuNNtC7e']]),
         'minerva': dict(len='5:21', apps=[['Spotify', 'https://open.spotify.com/episode/3x1lrFYzZZiXDJp3Kw0Eve'], ['KKBOX', 'https://podcast.kkbox.com/tw/episode/Wo5nS2lcTmT4q0tsp5']])}
PART_FREE = {'trevi': '免費（水池區 €2）'}
spots = []
for s in SPOTS:
    w = s.get('week')
    if w:
        WEEK[s['id']] = w['d']
        if w.get('p'): WPRE[s['id']] = w['p']
        if w.get('nodim'): NODIM.append(s['id'])
        if w.get('keep'): KEEP.append(s['id'])
    t = {k: v for k, v in s.items() if k not in DROP}
    if s['id'] in PART_FREE: t['cat'] = 'free'; t['sPrice'] = PART_FREE[s['id']]   # 2026-12-05 her rule: free entry with some paid parts = free sight
    if s['id'] in SLOGAN: t['slogan'] = SLOGAN[s['id']]
    if s['id'] in AUDIO: t['audio'] = AUDIO[s['id']]
    if s['id'] in _RATING: t['rating'] = _RATING[s['id']]
    if s['id'] in _KIND: t['kind'] = _KIND[s['id']]
    _mm = {'s_miscele': (_MM.MISCELE, _MM.NOTE), 's_sorpasso': (_MM.SORPASSO, _MM.SORPASSO_NOTE), 's_pompi': (_MM.POMPI, _MM.NOTE), 's_boccione': (_MM.BOCCIONE, _MM.BOCCIONE_NOTE), 's_mercato': (_MM.MERCATO, _MM.MERCATO_NOTE)}.get(s['id'])
    if _mm: t['menu'], t['menuNote'] = _mm; t['menuTitle'] = ['菜單（中英對照）', '展開菜單（照 Google 地圖菜單翻譯）']
    if s['id'] == 's_peroni': t['menu'] = _PE_MENU; t['menuNote'] = _PE_NOTE; t['menuTitle'] = ['菜單（義中對照）', '展開菜單（照官網菜單翻譯）']
    if s['id'] == 's_armando': t['menu'] = _AR_MENU; t['menuNote'] = _AR_NOTE; t['menuTitle'] = ['菜單（中英對照）', '展開菜單（照官網菜單翻譯）']
    # the hand-drawn map's label spots (top-left corners) for 全覽／簡潔: l = default, u = with 次要 / City Walk, n = 簡潔, sl = name-only, sh = 購物
    lab = {}
    for key, (a, b) in {'l': ('lx', 'ly'), 'u': ('ux', 'uy'), 'n': ('nx', 'ny'), 'sl': ('slx', 'sly'), 'sh': ('shx', 'shy')}.items():
        if s.get(a) is not None and s.get(b) is not None: lab[key] = ll((s[a], s[b]))
    if lab: t['lab'] = lab
    ap = DD[s['id']].get('areaPts')
    if ap: t['area'] = [ll(p) for p in ap]
    spots.append(t)

routes = []
for r in ROUTES:
    t = {k: v for k, v in r.items() if k not in ('pts', 'marks', 'label')}
    t['ll'] = [ll(p) for p in r['pts']]
    t['marks'] = [dict(n=m['n'], name=m['name'], q=m['q'], ll=ll((m['x'], m['y']))) for m in r.get('marks', [])]
    t['pill'] = ll((r['label']['x'], r['label']['y'])); t['pillText'] = r['label']['text']
    routes.append(t)

names = {l['id']: l['name'] for l in BASE.get('shopStreetLabels', [])}
shop_streets = [dict(id=st['id'], name=names.get(st['id'], ''), pts=[ll(p) for p in st['d']], at=0.5, cls='shop-street', minZoom=16.25)
                for st in BASE.get('shopStreets', [])]

CAT = H[H.index('const CAT = {'):H.index('\nconst SPOTS = ')]
GQ = H[H.index('const GQ = '):H.index('\n', H.index('const GQ = '))]

lats = [v[0] for v in LL.values()]; lngs = [v[1] for v in LL.values()]
days = [dict(k='0126', date='1/26', wd=1), dict(k='0127', date='1/27', wd=2), dict(k='0128', date='1/28', wd=3), dict(k='0129', date='1/29', wd=4),
        dict(k='0130', date='1/30', wd=5), dict(k='0131', date='1/31', wd=6), dict(k='0201', date='2/1', wd=0), dict(k='0202', date='2/2', wd=1), dict(k='0203', date='2/3', wd=2)]
import math
_p0, _p1 = ll((0, 0)), ll((1000, 0))
UNIT_M = math.hypot((_p1[0] - _p0[0]) * 111320, (_p1[1] - _p0[1]) * 111320 * math.cos(math.radians(_p0[0]))) / 1000
TIBER = [ll(p) for p in BASE['tiber']]; RIVER_LBL = dict(ll=ll((BASE['river']['x'], BASE['river']['y'])), text=BASE['river']['text'])
CITY = {
  'key': 'rome', 'name': '羅馬', 'title': '羅馬', 'center': [41.8986, 12.4823], 'farKm': 30,
  'bounds': [[41.889, 12.462], [41.910, 12.500]], 'homeSpot': 'pantheon', 'homeZoom': 15.25,
  'unitM': round(UNIT_M, 4), 'river': TIBER, 'riverLabel': RIVER_LBL,
  'wall': None, 'streets': shop_streets, 'days': days,
  'tourSpots': ['pantheon', 'trevi', 'navona', 'spagna', 'colosseo'], 'hideSpot': 'trevi',
  'demo': [dict(id='colosseo', time='08:30', note='先上官網買票'), dict(id='foro', time='11:00', note=''), dict(id='palatino', time='13:00', note='')],
}
city_js = 'const CITY = ' + json.dumps(CITY, ensure_ascii=False) + ';\n'
city_js += '''CITY.unWalk = true;   // 待選景點 lists the City Walks (rome_extra.js); the 我的行程 tour says so
CITY.tourExtra = [
  { sel: ".icon-btn.route", t: "City Walk", x: "推薦的散步路線，沿著真的街道畫出來；點路線或距離膠囊看路線介紹、沿途吃什麼。" },
  { sel: ".icon-btn.shop-btn", t: "購物", x: "地圖上粉紅色的路是購物街，點路名看介紹；按這顆會再加上店家（粉紅色實心框）。" }
];
'''

data = ('<script>\n' + CAT + '\nconst SPOTS = ' + json.dumps(spots, ensure_ascii=False) + ';\nconst ROUTES = ' + json.dumps(routes, ensure_ascii=False)
        + ';\nconst LL = ' + json.dumps(LL) + ';\nconst WEEK_KEEP = new Set(' + json.dumps(KEEP) + ');\n')

out = re.sub(r'<style id="geo-city">.*?</style>\n?', '', T, count=1, flags=re.S)   # Lucca's label sizes, not Rome's
out = re.sub(r'<style id="lucca-only">.*?</style>\n?', '', out, count=1, flags=re.S)
out, _n = re.subn(r'<button class="icon-btn shop-btn lucca-only".*?</button>', '', out, flags=re.S); assert _n == 2   # Rome adds its own 購物 buttons
# ---- data, days table, city ----
i = out.index('<script>\nconst CAT = {'); j = out.index('const DKEY = ', i)
out = out[:i] + data + out[j:]
out = out.replace('const DKEY = "trip-days-lucca"', 'const DKEY = "trip-days-rome"', 1)
# 星期幾去: Rome starts with every day on (spec 2026-11-15; the Lucca template has only 三, which leaked into Rome — fixed 2026-11-27)
out, _n = re.subn(r'(<button class="chip day" type="button" data-day="\d" aria-pressed=")(?:true|false)', r'\1true', out); assert _n == 7, _n
out, n = re.subn(r'const WEEK = \{.*?\}, WEEK_PREFIX = \{.*?\}, WEEK_NODIM = new Set\(\[.*?\]\);',
                 lambda m: 'const WEEK = ' + json.dumps(WEEK, ensure_ascii=False) + ', WEEK_PREFIX = ' + json.dumps(WPRE, ensure_ascii=False) + ', WEEK_NODIM = new Set(' + json.dumps(NODIM) + ');', out, count=1, flags=re.S)
assert n == 1
out, n = re.subn(r'const CITY = \{.*?\n\};\n', lambda m: city_js, out, count=1, flags=re.S); assert n == 1
out, n = re.subn(r'CITY\.unitM = [\d.]+;\n', '', out, count=1); assert n == 1   # Lucca's scale line from the template
out = out.replace('const VKEY = "trip-visited-lucca"', 'const VKEY = "trip-visited-rome"', 1)
out, n = re.subn(r'const GQ = [^\n]*', lambda m: GQ, out, count=1); assert n == 1
out = out.replace('const REPORT_MAP = "盧卡";', 'const REPORT_MAP = "羅馬";', 1)

# ---- drawer: Rome's (City Walk links, links, transport…) with the same real-map patches as Lucca ----
dj = H[H.index('/* ---- Drawer ---- */'):H.index('</script>', H.index('/* ---- Drawer ---- */'))]
dj = re.sub(r'\n\s*\$\{s\.fromHotel \? `<div><dt>從飯店出發</dt>.*?: ""\}', '', dj, count=1)
dj = dj.replace('|| s.fromHotel ', '')
assert 'fromHotel' not in dj
src = open(LR + 'build_real.py').read()
a = src.index('drawer_js = drawer_js.replace(\n'); b = src.index("assert 'planToggle' in drawer_js and 'PDAYS.map' in drawer_js")
ns = {'drawer_js': dj}
exec(src[a:b], ns)
dj = ns['drawer_js']
for k in ('planToggle', 'h-change', 'hotelFromLine', 'bindMineEdit', 'bindHotel'): assert k in dj, k
dj = dj.replace('例如：Hotel Ilaria', '例如：Hotel Nazionale Roma')
# 2026-11-27: she asked to drop 必去指數 from the spot drawer (the stars on the map labels stay)
dj, _n = re.subn(r'\n\s*\$\{s\.stars \? `<p class="stars".*?</p>` : ""\}', '', dj, count=1); assert _n == 1 and '必去指數' not in dj
i = T.index('/* ---- Drawer ---- */'); i = out.index('/* ---- Drawer ---- */'); j = out.index('</script>', i)
extra_js = open(OUT + 'rome_extra.js').read()
out = out[:i] + dj + '\n' + extra_js + out[j:]

# ---- page text ----
rep = [
  ('<title>盧卡古城景點地圖（真地圖版）</title>', '<title>羅馬景點地圖（真地圖版）</title>'),
  ('<h1>盧卡古城景點地圖</h1>', '<h1>羅馬景點地圖</h1>'),
  ('aria-label="盧卡古城地圖"', 'aria-label="羅馬地圖"'),
  ('content="盧卡地圖"', 'content="羅馬地圖"'),
  ('travelplanner-kaili.github.io/lucca/', 'travelplanner-kaili.github.io/rome/'),
  ('travelplanner-kaili.github.io/lucca', 'travelplanner-kaili.github.io/rome'),
  ('「盧卡地圖」圖示', '「羅馬地圖」圖示'),
  ('Hotel Ilaria', 'Hotel Nazionale'),
  ('43.8429, 10.5027', '41.9009, 12.4779'),
  ('最後只留城牆、道路和景點', '最後只留景點和路線'),
  ('（只留城牆、主要道路、購物商圈和景點）', '（只留景點、購物街和路線）'),
  ('只留城牆、道路和景點', '只留景點和路線'),
  ('隱藏底圖：只留城牆、道路和景點', '隱藏底圖：只留景點和路線'),
  ('回到整個古城', '回到整張地圖'),
  ('「星期幾去」（預設是週三）', '「星期幾去」'),
]
for a, b in rep: out = out.replace(a, b)
out = re.sub(r'<div class="eyebrow">[^<]*</div>', '<div class="eyebrow">Roma · Lazio</div>', out, count=1)
# the location note (build_real.py) also under the drawer's forms (住宿, 自己加的點), which come from this city's own drawer
_lh = re.search(r'<small class="loc-help">.*?</small>', out).group(0)
out, _n = re.subn(r'(placeholder="Google 地圖網址，或 [\d.]+, [\d.]+"></label>)(?!<small class="loc-help">)', lambda m: m.group(1) + _lh, out)
assert out.count('<small class="loc-help">') == 3, out.count('<small class="loc-help">')

# ---- City Walk + 購物 buttons (after 距離模式, before ?) and the route picker ----
ic = lambda cls: re.search(r'<button class="icon-btn %s"[^>]*>.*?</button>' % cls, H, flags=re.S).group(0)
walk_btn = re.sub(r' id="f-route"', '', ic('route')); shop_btn = re.sub(r' id="f-shop"', '', ic('shop-btn'))
out, n = re.subn(r'(<button class="icon-btn dist" id="(f-dist|fs-dist-btn)"[^>]*>.*?</button>)',
                 lambda m: m.group(1) + walk_btn.replace('class="icon-btn route"', 'class="icon-btn route"' + (' id="f-route"' if m.group(2) == 'f-dist' else ' id="fs-route-btn"'))
                 + shop_btn.replace('class="icon-btn shop-btn"', 'class="icon-btn shop-btn"' + (' id="f-shop"' if m.group(2) == 'f-dist' else ' id="fs-shop-btn"')), out, flags=re.S)
assert n == 2, n
out = out.replace('    <div class="rad-card"', '    <div class="route-pick" id="route-pick" role="group" aria-label="選擇要顯示的 City Walk" hidden></div>\n    <div class="rad-card"', 1)

# ---- FAQ: Rome's City Walk and 購物 questions join the basics ----
def faq_item(title):
    m = re.search(r'<li class="faq-item"><p class="faq-q"><span class="n">Q\d+</span><span>' + re.escape(title) + r'</span>.*?</li>', H, flags=re.S)
    return m.group(0)
walk_q = faq_item('有推薦的散步路線嗎？'); shop_q = faq_item('想逛街買東西要去哪裡？')
# 2026-11-20: shopping streets are pink on the real map (orange was mixed up with 我的行程 and City Walk)
assert '地圖上橘色的路' in shop_q; shop_q = shop_q.replace('地圖上橘色的路', '地圖上粉紅色的路')
assert '綠色實心框' in shop_q; shop_q = shop_q.replace('綠色實心框', '粉紅色實心框')   # 2026-11-27: shops are pink now
fi = out.index('<section class="faq"'); fj = out.index('</ol></section>\n</div>', fi) + len('</ol></section>')
faq = out[fi:fj]
# 待選景點 also lists the City Walks in Rome (2026-11-27, same as the 我的行程 tour)
_a = '按「＋ 加入」就排進目前選的那一天。'
assert faq.count(_a) == 1; faq = faq.replace(_a, _a + '最下面還有 City Walk，可以整條路線一次加進來。')
# answers point to other questions by number: turn those into the question's title first, renumber, then put numbers back
num2title = dict(re.findall(r'<span class="n">(Q\d+)</span><span>([^<]*)</span>', faq))
def to_ref(m):
    body = re.sub(r'Q\d+', lambda q: '[[ref:%s]]' % num2title[q.group(0)] if q.group(0) in num2title else q.group(0), m.group(2))
    return m.group(1) + body + m.group(3)
faq = re.sub(r'(<p class="faq-a">)(.*?)(</p>)', to_ref, faq, flags=re.S)
faq = re.sub(r'(<p class="faq-gnote">)(.*?)(</p>)', to_ref, faq, flags=re.S)
anchor = re.search(r'<li class="faq-item"><p class="faq-q"><span class="n">Q\d+</span><span>手機上地圖太小？</span>', faq)
assert anchor
faq = faq[:anchor.start()] + walk_q + shop_q + faq[anchor.start():]
k = [0]
def rn(m): k[0] += 1; return '<span class="n">Q%d</span>' % k[0]
faq = re.sub(r'<span class="n">Q\d+</span>', rn, faq)
title2num = {t: n for n, t in re.findall(r'<span class="n">(Q\d+)</span><span>([^<]*)</span>', faq)}
faq = re.sub(r'\[\[ref:([^\]]+)\]\]', lambda m: title2num[m.group(1)], faq)
out = out[:fi] + faq + out[fj:]

# ---- styles ----
css = '''<style>
/* ===== Rome: City Walk, 購物 ===== */
:root { --route-bernini: #1F6FB5; --route-cara: #7B3C8C; --route-michel: #0E7C72;  --shop-street: #C8457F; --walk: #C62828; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --route-bernini: #6FB0EE; --route-cara: #C891DA; --route-michel: #5CCABD; --shop-street: #F08CBA; --walk: #FF6B6B; } }
:root[data-theme="dark"] { --route-bernini: #6FB0EE; --route-cara: #C891DA; --route-michel: #5CCABD; --shop-street: #F08CBA; --walk: #FF6B6B; }
.icon-btn.route { border-color: var(--walk); color: var(--walk); }
.icon-btn.route[aria-pressed="true"] { background: var(--walk); color: var(--paper); }
.icon-btn.shop-btn { border-color: var(--shop-street); color: var(--shop-street); }
.icon-btn.shop-btn[aria-pressed="true"] { background: var(--shop-street); color: var(--paper); }
.ic.ic-walk { border-color: var(--walk); color: var(--walk); }
.ic.ic-shop { border-color: var(--shop-street); color: var(--shop-street); }
.route-pick { position: absolute; left: max(10px, env(safe-area-inset-left, 0px)); top: 10px; z-index: 720; max-width: calc(100% - 80px); display: flex; flex-wrap: wrap; gap: 6px; }
.route-pick button { --rc: var(--walk); font: 700 13px var(--f-body); padding: 5px 11px; border-radius: 999px; border: 2px solid var(--rc); background: var(--paper); color: var(--rc); cursor: pointer; }
.route-pick button[aria-pressed="true"] { background: var(--rc); color: var(--paper); }
.route-pick button.all { --rc: var(--ink); }
.mapbox.fs .route-pick { top: calc(var(--fsbar, 56px) + 6px); }
/* computer: with 我的行程 open, the walk chips sit to the right of the panel (and its tab) instead of over it */
@media (min-width: 641px) { .mapbox:has(.plan:not([hidden])) .route-pick { left: calc(min(372px, 100% - 80px) + 48px); max-width: calc(100% - min(372px, 100% - 80px) - 120px); } }
@media (max-width: 640px) { .route-pick { top: 6px; left: 6px; right: 6px; max-width: none; gap: 4px; flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; padding-bottom: 2px; } .route-pick::-webkit-scrollbar { display: none; } .route-pick button { flex: none; } }
.leaflet-pane path.route-line { stroke: var(--rc, var(--walk)); stroke-width: 3.5; stroke-dasharray: 8 6; stroke-linecap: round; stroke-linejoin: round; fill: none; }
.leaflet-pane path.route-hit { stroke: transparent; stroke-width: 26; fill: none; cursor: pointer; }
.route-end span { position: absolute; left: -13px; top: -13px; width: 26px; height: 26px; border-radius: 50%; background: var(--rc, var(--walk)); color: var(--paper); border: 2.5px solid var(--paper); font: 700 13px/21px var(--f-body); text-align: center; box-shadow: 0 1px 4px rgba(0,0,0,.3); }
.route-mark span { position: absolute; left: -12px; top: -12px; width: 24px; height: 24px; border-radius: 50%; background: var(--paper); color: var(--rc, var(--walk)); border: 2.5px solid var(--rc, var(--walk)); font: 700 12px/19px var(--f-body); text-align: center; cursor: pointer; }
.route-mark span:hover { background: var(--rc, var(--walk)); color: var(--paper); }
.route-pill span { position: absolute; transform: translate(-50%, -50%); white-space: nowrap; background: var(--rc, var(--walk)); color: var(--paper); border: 2px solid var(--paper); border-radius: 999px; padding: 4px 12px; font: 700 13px var(--f-body); cursor: pointer; box-shadow: 0 2px 6px rgba(0,0,0,.25); }
.route-pill span::after { content: "👆"; position: absolute; right: -16px; bottom: -22px; font-size: 24px; pointer-events: none; filter: drop-shadow(0 1px 1px rgba(0,0,0,.35)); }
.spot.off-route { display: none !important; }
#lmap .off-route-area { display: none; }
.leaflet-pane path.street-band.shop-street { stroke: var(--shop-street); stroke-opacity: .5; cursor: pointer; }
#lmap.base-faded .leaflet-pane path.street-band.shop-street { stroke-opacity: .7; }
.street-name.shop-street span { color: var(--shop-street); cursor: pointer; pointer-events: auto; }
.street-name.shop-street span:hover { text-decoration: underline; }
.spot.rush .tab { border-width: 3px; }
.spot .t-rush { display: inline-block; margin-left: 4px; padding: 0 5px; border-radius: 4px; background: var(--paid); color: var(--paper); font: 700 calc(10.5px * var(--ls, 1))/1.5 var(--f-body); vertical-align: 1px; }
.spot.shopbox .tab { background: var(--c); }
.spot.shopbox .tab .t-name, .spot.shopbox .tab .t-more { color: var(--paper); }
ol.stops { margin: 0; padding-left: 1.3em; }
.food-intro { margin: 0 0 18px; line-height: 1.7; }
.food-h { font-size: 13px; letter-spacing: .06em; color: var(--muted); margin: 0 0 10px; }
.food-list { list-style: none; margin: 0 0 22px; padding: 0; display: flex; flex-direction: column; gap: 12px; }
.food { border: 1px solid var(--line); border-left: 4px solid var(--walk); border-radius: 10px; padding: 12px 14px; display: flex; flex-direction: column; gap: 4px; align-items: flex-start; }
.food p { margin: 0; line-height: 1.6; }
.food-where { font-size: 12px; font-weight: 700; color: var(--walk); letter-spacing: .04em; }
.food-name { font: 700 17px var(--f-body); }
.food-kind, .food-hours { font-size: 13px; color: var(--muted); }
.stop-link { font: 700 15px var(--f-body); color: var(--walk); background: none; border: 0; padding: 0; cursor: pointer; text-decoration: underline; text-underline-offset: 3px; }
.walk-link { margin-top: 10px; font: 700 15px var(--f-body); padding: 8px 14px; border-radius: 999px; border: 2px solid var(--walk); background: none; color: var(--walk); cursor: pointer; }
.walk-link:hover { background: var(--walk); color: var(--paper); }
.howto-intro { margin: 0 0 8px; line-height: 1.7; }
.howto { margin: 0; padding-left: 1.3em; display: flex; flex-direction: column; gap: 8px; line-height: 1.65; }
.stars { margin: -8px 0 16px; color: var(--paid); font-size: 17px; letter-spacing: .12em; display: flex; align-items: center; gap: 10px; }
.stars span { font-size: 12px; font-weight: 700; letter-spacing: .1em; color: var(--muted); }
.stars i { font-style: normal; color: var(--line); }
.tip-map { white-space: nowrap; }
dd.tr h4 { margin: 8px 0 4px; font-size: 13px; }
</style>
'''
out = out.replace('</head>', css + '</head>', 1)
out = _menu_blk.apply(out)
MAP_UPDATED = re.search(r'const MAP_UPDATED = "([^"]+)"', out).group(1)
open(OUT + 'rome-real.html', 'w').write(out)
open(OUT + 'version.json', 'w').write(json.dumps({'updated': MAP_UPDATED}))
print('ok', len(out), 'routes', len(routes), 'shop streets', len(shop_streets))

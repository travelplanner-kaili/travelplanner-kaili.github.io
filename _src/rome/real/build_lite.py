"""羅馬語音導覽地圖 (rome-audio/) — 2026-12-23 her ask: a simple map to go with her audio guides.
Purpose (her words): 大家到當地，可以按一下 GPS，快速找到附近有的導覽景點來聽. No 我的行程, no 星期幾去 (「我的行程太複雜了」).
Made from the finished rome-real.html, so run build_rome.py first (deploy.sh rome does both). Only spots with s.audio are kept:
a new episode added to AUDIO in build_rome.py appears here by itself. Look and behaviour of this page: lite.css / lite.js beside this file."""
import json, os, re
USAGE_CODE = ''   # her GoatCounter code (the xxx in xxx.goatcounter.com); empty = no counting
HERE = os.path.dirname(os.path.realpath(__file__)) + '/'
src = open(HERE + 'rome-real.html', encoding='utf8').read()

def sub(old, new, n=1):
    """replace text that must be there, so a change in the big map cannot silently break this one"""
    global src
    assert src.count(old) >= 1, 'build_lite: not found: ' + old[:80]
    src = src.replace(old, new) if n == 0 else src.replace(old, new, n)

def const(name, fn):
    """rewrite a one-line `const NAME = <json>;`"""
    global src
    i = re.search(r'^const ' + name + r' = ', src, re.M).end()
    old, n = json.JSONDecoder().raw_decode(src[i:])
    val = fn(old)
    src = src[:i] + json.dumps(val, ensure_ascii=False) + src[i + n:]
    return val

# ---- data: audio spots only, without anything about the author's own trip ----
TRIP = re.compile(r'(?<![\d/])(?:1/2[5-9]|1/3[01]|2/[1-9])(?![\d/])|旅程|飯店|住宿|你們|City Walk')
def clean(o):
    if isinstance(o, str):
        parts = re.findall(r'[^；。]*[；。]?', o)
        keep = ''.join(p for p in parts if not TRIP.search(p)).strip()
        return re.sub(r'；$', '。', keep)
    if isinstance(o, list): return [y for y in (clean(x) for x in o) if y not in ('', [], None)]
    return o
DROP = {'lab', 'walk', 'kind', 'rating', 'warnJump'}
def spots(all_):
    out = []
    for s in all_:
        if not s.get('audio'): continue
        t = {}
        for k, v in s.items():
            if k in DROP: continue
            v2 = clean(v) if k not in ('id', 'cat', 'name', 'latin', 'tier', 'audio', 'links', 'site') else v
            if v2 != v: print('  text left out:', s['name'], k)
            if v2 not in ('', []): t[k] = v2
        t.pop('sup', None); t['tier'] = '主要'
        out.append(t)
    return out
SPOTS = const('SPOTS', spots)
ids = {s['id'] for s in SPOTS}
assert ids, 'no audio spots'
const('ROUTES', lambda r: [])
LLS = const('LL', lambda d: {k: v for k, v in d.items() if k in ids})
const('WEEK', lambda d: {k: v for k, v in d.items() if k in ids})
const('GQ', lambda d: {k: v for k, v in d.items() if k in ids})
def city(c):
    c.update(key='rome-audio', title='羅馬語音導覽', days=[dict(k='d1', date='', wd=0)], demo=[], tourSpots=[], hideSpot='', homeSpot=SPOTS[0]['id'])
    c['streets'] = [s for s in c.get('streets', []) if 'shop' not in s.get('cls', '')]
    return c
const('CITY', city)

# ---- its own memory in the browser, apart from the big map's ----
for k in ('trip-days-rome', 'trip-visited-rome', 'routeShow-rome'): sub('"' + k + '"', '"' + k + '-audio"', 0)
sub('{ rome: "Roma"', '{ "rome-audio": "Roma"')
sub('"真地圖版 " + MAP_UPDATED', '"語音導覽版 " + MAP_UPDATED')

# ---- switch off what this map does not have ----
sub('HOTEL0.name', '(HOTEL0 || {}).name', 0)
sub('if (!seen) setTimeout(', 'if (false) setTimeout(')                                  # no step-by-step tour
sub('map.on("contextmenu", e => {', 'map.on("contextmenu", e => { return;')              # no own points
sub('const growRad = id => {', 'const growRad = id => { return;')                        # no radius circles
sub('if (!/^#(share|all)=/.test(location.hash)) return;', 'return;')                     # no imported plans
sub('if (matchMedia("(max-width: 640px)").matches) enter();', 'enter();')                # the map always fills the screen
sub('["plan", "route-pick", "shop-pick"]', '["aud-sheet", "plan", "route-pick", "shop-pick"]')
sub('offlineSave({ store:', 'const OFFSAVE = () => offlineSave({ store:')                              # lite.js calls it, after it has made the button
# its own GPS part (lite.js) instead of the big map's
a = src.index('/* ---- 我在哪: blue dot'); b = src.index('/* ---- zoom buttons, full screen')
src = src[:a] + src[b:]
# the page around the map: no 使用方式, no filters text that talks about the plan
a = src.index('<section class="faq" id="faq"'); b = src.index('<div class="scrim"')
src = src[:a] + '</div>\n\n' + src[b:]
a = src.index('<div class="hint">'); b = src.index('</div>', a) + 6
src = src[:a] + src[b:]

sub('<title>羅馬景點地圖（真地圖版）</title>', '<title>羅馬語音導覽地圖</title>')
sub('<h1>羅馬景點地圖</h1>', '<h1>羅馬語音導覽地圖</h1>')
sub('content="羅馬地圖"', 'content="羅馬語音導覽"')
sub('</head>', '<style id="lite">\n' + open(HERE + 'lite.css', encoding='utf8').read() + '</style>\n</head>')
i = src.index('</script>', src.index('const SPOTS = '))
src = src[:i] + '\nconst USAGE_CODE = ' + json.dumps(USAGE_CODE) + ';\n' + open(HERE + 'lite.js', encoding='utf8').read() + src[i:]

OUT = os.path.normpath(HERE + '../../../rome-audio') + '/'
os.makedirs(OUT, exist_ok=True)
open(OUT + 'index.html', 'w', encoding='utf8').write(src)
upd = re.search(r'const MAP_UPDATED = "([^"]+)"', src).group(1)
open(OUT + 'version.json', 'w').write(json.dumps({'updated': upd}))
ROME = os.path.normpath(HERE + '../../../rome') + '/'
for f in ('apple-touch-icon.png', 'favicon.ico', 'favicon.png', 'icon-192.png', 'icon-512.png'):
    open(OUT + f, 'wb').write(open(ROME + f, 'rb').read())
mf = json.load(open(ROME + 'manifest.webmanifest', encoding='utf8')); mf.update(name='羅馬語音導覽地圖', short_name='羅馬語音導覽')
json.dump(mf, open(OUT + 'manifest.webmanifest', 'w', encoding='utf8'), ensure_ascii=False, indent=2)
# offline copy: a name of its own that does not start with "rome-", or the big map's clean-up would delete it
sw = open(ROME + 'sw.js', encoding='utf8').read()
assert '"rome-v2"' in sw and 'k.startsWith("rome-")' in sw
sw = sw.replace('"rome-v2"', '"audiorome-v2"').replace('k.startsWith("rome-")', 'k.startsWith("audiorome-")').replace('羅馬地圖 offline', '羅馬語音導覽地圖 offline')
open(OUT + 'sw.js', 'w', encoding='utf8').write(sw)
# the guides as plain data, apart from the page (for a later app)
json.dump([dict(id=s['id'], name=s['name'], latin=s['latin'], ll=LLS[s['id']], audio=s['audio']) for s in SPOTS], open(OUT + 'guides.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
os.makedirs(OUT + 'stats', exist_ok=True)
st = open(HERE + 'lite_stats.html', encoding='utf8').read().replace('/*DATA*/', 'const USAGE_CODE = %s, SPOTS = %s;' % (json.dumps(USAGE_CODE), json.dumps([[s['id'], s['name']] for s in SPOTS], ensure_ascii=False)))
open(OUT + 'stats/index.html', 'w', encoding='utf8').write(st)
print('rome-audio ok', len(src), 'spots', [s['name'] for s in SPOTS])

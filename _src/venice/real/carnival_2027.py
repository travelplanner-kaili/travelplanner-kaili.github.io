# 2027-01-01 her ask: the official 2027 Carnival programme replaces the December estimates. Source: carnevale.venezia.it,
# the day pages /eventi/2027-MM-DD/ and every event page (the overview page leaves items out), read 2027-01-01.
# slots: [start, end, minutes]. end None = the site gives only a start; "minutes" is then just how long the map keeps it lit.
# off=True: not on the main island (Mestre/mainland, Lido, Pellestrina, Burano): no pin, listed apart (she asked to mark these).
def _d(s):
    out = []
    for x in s.split():
        m, d = x.split('/'); out.append('2027-%02d-%02d' % (int(m), int(d)))
    return out
EV = []
def add(title, days, times, where=(), at='', star=False, fee=False, off=False, note='', every=False, lit=90):
    slots = []
    for t in times.split():
        a, _, b = t.partition('-'); slots.append([a, b] if b else [a, None, lit])
    EV.append(dict(id='e%d' % len(EV), title=title, days=_d(days), slots=slots, where=list(where), at=at, star=star, fee=fee, off=off, note=note, every=every, tba=not slots))

ALLD = ' '.join(['1/%d' % d for d in range(23, 32)] + ['2/%d' % d for d in range(1, 10)])
SIX = ['margherita', 'c_giacomo', 'geremia', 'c_cassiano', 'formosa', 'c_garibaldi']
TON, CAN, HSN = 'Toniolo 劇院（梅斯特雷）', 'Candiani 文化中心（梅斯特雷）', 'The Human Safety Net 之家，在廣場北側的舊行政官邸大樓'
MF, JU, PA = 'Piazza Ferretto', 'Largo Divisione Julia', 'Via Palazzo'

# --- St Mark's: stage and main events
for d, t, n in [
    ('1/23', '17:30-20:30', '開幕活動：面具大舞會（Gran Ballo in Maschera）'),
    ('1/24', '11:00-19:00', '11:00 玻利維亞代表團；11:45、16:30 SHAMBALA 預演'),
    ('1/29 2/1 2/2 2/3', '15:00-18:00', ''),
    ('1/30', '11:00-20:00', '11:30 Vaprio 嘉年華團體；16:00 起瑪麗亞抵達與介紹、古裝隊伍；16:30 巴西代表團；17:00 斯洛維尼亞代表團'),
    ('1/31', '11:00-19:00', '11:00–12:20 歷史服裝社團輪流登台；11:50 泰國舞蹈；15:30 普利亞團體；16:30 大加那利島代表團'),
    ('2/4', '11:00-21:00', '11:00 小學生遊行與舞蹈'),
    ('2/5', '11:00-20:00', '11:15、16:30 愛爾蘭代表團；11:30、17:30 夏威夷呼拉舞；17:00 農曆新年表演'),
    ('2/6', '11:00-20:30', '12:00 農曆新年表演；15:00 斯里蘭卡代表團；16:20 薩伏依貴族古裝與杜林傳統面具人物；17:30 墨西哥代表團'),
    ('2/7', '11:00-20:30', '11:00–12:20 歷史服裝社團輪流登台；15:00 菲律賓代表團；15:45 Caterina Cornaro 宮廷舞；16:30 歷史舞蹈'),
    ('2/8', '11:00-18:00', '11:30 弄臣 Nespolo'),
    ('2/9', '11:00-20:00', '11:15 歷史舞蹈團 Compañia de Danza Histórica')]:
    add('聖馬可廣場舞台', d, t, ['piazza'], note=n)
add('威尼斯節：水上遊行', '1/24', '11:00-12:30', ['dogana', 'rialto'], star=True, note='約一百艘裝飾過的划槳船，從海關角沿大運河划到里亞托橋。')
add('瑪麗亞節：水上遊行', '1/30', '15:00-16:30', ['c_piazzetta'], star=True, note='12 位瑪麗亞搭貢多拉，從 Santa Sofia 沿大運河到聖馬可小廣場上岸；約 16:00 在廣場舞台登場。')
for d, t in [('1/24', '12:10 16:00 17:00'), ('1/30 2/4 2/5', '12:00 16:00 18:00'), ('1/31', '16:00 17:00'), ('2/6', '11:30 16:00 18:00')]:
    add('最美面具比賽', d, t, ['piazza'], star=True, lit=30)
add('最美面具決賽', '2/7', '17:15', ['piazza'], star=True, lit=45, note='官網兩頁寫的時間不同：比賽頁 17:15，舞台節目表 17:30。')
add('最美面具遊行（不計分）', '2/8', '12:00 17:30', ['piazza'], star=True, lit=30)
add('最美面具遊行（不計分）', '2/9', '11:45 17:30', ['piazza'], star=True, lit=30)
add('斬牛頭儀式', '2/4', '17:30-18:00', ['piazza'], star=True, note='重演中世紀威尼斯戰勝阿奎萊亞宗主教的慶祝儀式。')
add('傳統嘉年華', '2/8', '15:30-17:30', ['piazza'], star=True, note='義大利各地的嘉年華團體登台。')
add('尼科洛蒂的瑪麗亞：12 位瑪麗亞登台', '2/9', '14:30-15:00', ['c_giacomo'], star=True)
add('尼科洛蒂的瑪麗亞：水上遊行', '2/9', '15:00-16:00', ['c_giacomo', 'c_piazzetta'], star=True, note='從聖雅各伯廣場上船，沿大運河到聖馬可廣場。')
add('年度瑪麗亞公布', '2/9', '16:00', ['piazza'], star=True, lit=30, note='在聖馬可廣場舞台。')
add('12 位瑪麗亞選拔', '1/25', '15:00-19:00', ['c_evang'], star=True)

# --- water show
WATER = '1/29 1/30 1/31 2/4 2/5 2/6 2/7 2/8 2/9'
add('兵工廠水上表演（第一場）', WATER, '18:30-19:10', ['c_darsena', 'c_bacini'], star=True, fee=True, note='對號入座，現場不賣票。搭水上巴士 4.1／4.2／5.1／5.2 到 Bacini 站，不要在「Arsenale」站下。')
add('兵工廠水上表演（第二場）', WATER, '21:00-21:40', ['c_darsena', 'c_bacini'], star=True, fee=True, note='對號入座，現場不賣票。搭水上巴士 4.1／4.2／5.1／5.2 到 Bacini 站，不要在「Arsenale」站下。')

# --- street shows, main island
ST = '街頭表演'
add('街頭表演預告', '1/24', '11:00', ['piazza'], note='在聖馬可廣場舞台。')
add(ST, '1/30', '11:00-20:00', ['piazza'])
add(ST, '1/31 2/8', '11:00-12:30 15:00-19:00', ['piazza'])
add(ST, '2/4 2/6 2/9', '11:00-12:30 15:00-20:00', ['piazza'])
add(ST, '1/30 1/31 2/4 2/5 2/6 2/7 2/8 2/9', '13:00-17:00', ['c_piazzetta'])
add(ST, '1/30 1/31 2/6 2/8 2/9', '11:00-12:30 14:30-18:00', SIX)
add(ST, '2/4 2/5', '14:30-18:30', SIX)
add(ST, '2/7', '11:00-12:30 14:30-18:00', ['c_cassiano'])
add(ST, '1/30 2/4 2/5 2/7 2/8 2/9', '11:00-13:00 14:00-17:30', ['stefano'])
add(ST, '1/31', '11:00-13:00 15:30-19:00', ['stefano'])
add(ST, '2/6', '11:00-13:00 14:00-17:00', ['stefano'])
add(ST, '2/7', '', at="聖海倫娜 Sant'Elena（本島最東邊）")

# --- theatres, music, talks on the main island
for d, t in [('1/30 2/2 2/3 2/4 2/5 2/9', '19:00'), ('1/31 2/6', '15:30')]: add('蝴蝶夫人（歌劇）', d, t, ['fenice'], fee=True, lit=150)
add('蝴蝶夫人（歌劇）', '2/7', '17:00', ['fenice'], fee=True, lit=150, note='演出後另有 Carnival Cocktail，在劇院的 Apollinee 廳。')
add('戀人們 Gli Innamorati（哥爾多尼喜劇）', '1/23', '19:00', ['c_goldoni'], fee=True); add('戀人們 Gli Innamorati（哥爾多尼喜劇）', '1/24', '16:00', ['c_goldoni'], fee=True)
for d, t in [('1/29', '19:30'), ('1/30', '19:00'), ('1/31', '16:00')]: add('Historia del amor（單人戲劇）', d, t, ['c_goldoni'], fee=True)
add('愛與自由', '2/3', '19:00', ['c_goldoni'], fee=True)
for d, t in [('2/4 2/8', '19:00'), ('2/5', '20:00'), ('2/6 2/7 2/9', '16:00')]: add('Arlecchino Marchese（即興喜劇）', d, t, ['c_goldoni'], fee=True)
for d, t, n in [('1/29', '19:30', 'Safety Last!'), ('1/30', '19:30', '卓別林 Easy Street、The Vagabond'), ('1/31', '17:00', '基頓 Sherlock Jr.'), ('1/31', '19:00', '基頓 Cops、The High Sign')]:
    add('Comici ritrovati（默片＋現場鋼琴）', d, t, ['c_bruzane'], fee=True, note=n)
add('音樂會 Incroci：東方與西方之間', '1/23', '17:30', ['c_albrizzi'], fee=True); add('音樂會 Incroci：巴黎生活', '1/30', '17:30', ['c_albrizzi'], fee=True)
add('Mondo（兒童劇，5 歲以上）', '1/24', '16:30', ['c_groggia'], fee=True, note='Mondo 是主角小男孩的名字。')
add('小王子與小公主（兒童劇，3 歲以上）', '1/26', '10:00', ['c_groggia'], fee=True)
add('官方晚宴秀 Carnevalarium', '1/30 1/31 2/4 2/5 2/6 2/7 2/8 2/9', '21:00-24:00', ['c_casino'], fee=True, note='到隔天 01:00。')
for d, t, n in [('1/23', '15:00', '神奇的動物在哪裡'), ('1/29', '20:00', '總督背後的女人'), ('2/5', '20:00', '透過瑪利亞的眼睛'), ('2/6', '15:00', '白與黑的教堂')]:
    add('大殿主題導覽：' + n, d, t, ['zanipolo'], note='要先預約。')
add('威尼斯，一座城裡的世界（講座）', '2/3', '18:00', ['piazza'], note='地點：' + HSN + '。')
add('蟬與螞蟻之舞（說故事＋現場音樂）', '2/4', '17:10', ['piazza'], lit=60, note='地點：' + HSN + '。')
add('Arlecchino & Felicity（喜劇）', '2/5', '18:00', ['piazza'], note='地點：' + HSN + '。')
add('杜絲的一夜（戲劇）', '2/4', '18:00 20:00', ['c_laneri'])
add('Cefala Cefania 的冒險：水下嘉年華（音樂劇場）', '2/5 2/6', '18:00', ['c_evang'])
add('卡薩諾瓦：時光嘉年華（互動演出）', ALLD, '10:30-19:30', ['c_soranzo'], fee=True, every=True)
add('嘉年華的歷史（講座）', '2/3', '', ['c_ateneo'])
add('Carnivalia：從蒙特維多到威尼斯（攝影展）', '2/2 2/3 2/4 2/5 2/6 2/7 2/8 2/9', '', ['c_ateneo'], every=True, note='2/2～2/9 每天。')
add('國際兒童嘉年華', '2/1 2/2 2/3 2/4 2/5 2/6 2/7', '', at="Ca' Giustinian（San Marco 1364/a）", every=True, note='2/1～2/7 每天；免費，要先預約。')
add('歷年嘉年華展覽海報展', ALLD, '', at='Fabbrica del Vedere（Calle del Forno 3857）', every=True, note='免費。')

# --- not on the main island
def off(*a, **k): add(*a, off=True, **k)
off('街頭表演預告', '1/23', '15:00', at='梅斯特雷 Piazza Ferretto'); off('街頭表演預告', '1/24', '11:00', at='梅斯特雷 Piazza Ferretto')
off('Non ti pago（戲劇）', '1/23', '19:30', at=TON, fee=True); off('Non ti pago（戲劇）', '1/24', '16:30', at=TON, fee=True)
off('我與紅髮女郎：向 Milva 致敬', '1/26', '19:30', at=TON, fee=True)
off('Carlo & Giorgio：Serenissimi（喜劇）', '1/29 1/30', '21:00', at=TON, fee=True)
for d, t in [('2/2 2/3 2/4 2/6', '19:30'), ('2/5', '21:00'), ('2/7', '16:30')]: off('情感教育（獨角戲）', d, t, at=TON, fee=True)
off('Carnival Pawa（音樂會）', '2/3', '18:00', at=CAN); off('蟬與螞蟻之舞（說故事＋現場音樂）', '2/5', '17:30', at=CAN)
off('面具、比良西科與嘉年華之歌（文藝復興聲樂）', '2/6', '18:00', at=CAN); off('Mi no me movo（戲劇）', '2/8', '18:00', at=CAN)
for d, t, a in [('1/31', '15:00-18:00', '基里尼亞戈 Chirignago'), ('2/4', '15:00-18:30', '佩萊斯特里納島 Pellestrina'), ('2/5', '17:00-19:00', '麗都島 Gran Viale'), ('2/6', '15:00-18:00', '馬爾蓋拉 Marghera'),
                ('2/7', '14:30-20:00', '坎帕爾托 Campalto'), ('2/8', '15:30-17:00', '梅斯特雷（Via Piave 出發，到 Via San Pio X）'), ('2/9', '14:30-17:00', '澤拉里諾 Zelarino')]: off('花車遊行', d, t, at=a)
off(ST, '1/30 1/31 2/6 2/9', '11:00-13:00', at=f'梅斯特雷 {MF}、{JU}、{PA}'); off(ST, '2/7', '11:00-13:00', at=f'梅斯特雷 {MF}、{JU}')
off(ST, '1/30 1/31 2/6 2/9', '15:30-18:30', at=f'梅斯特雷 {JU}、{PA}'); off(ST, '2/5 2/7', '15:30-18:30', at=f'梅斯特雷 {JU}')
off(ST, '1/30 2/6 2/9', '15:30-20:00', at=f'梅斯特雷 {MF}'); off(ST, '1/31', '14:00-19:00', at=f'梅斯特雷 {MF}'); off(ST, '2/7 2/8', '15:30-19:00', at=f'梅斯特雷 {MF}')
MM = '梅斯特雷 Piazzetta Matter、Piazzetta C. Battisti、'
off(ST + '（巡迴）', '1/30', '', at=MM + 'Via Poerio、M9 迴廊')
off(ST, '1/31', '', at=MM + 'M9 迴廊；澤拉里諾、基里尼亞戈'); off(ST, '2/4', '', at='布拉諾島、基里尼亞戈'); off(ST, '2/6', '', at=MM + 'Via Poerio、M9 迴廊')
off(ST, '2/7', '', at='馬爾蓋拉'); off(ST, '2/9', '', at=MM + 'Via Poerio、M9 迴廊；馬爾蓋拉、佩萊斯特里納島、布拉諾島')
# general habit, not in the official programme (her December research)
EV.insert(0, dict(id='dawn', title='華服面具玩家拍照', days=None, slots=[['07:00', '09:30']], where=['piazza', 'ducale', 'c_piazzetta', 'c_paglia'], at='', star=False, fee=False, off=False, every=True, tba=False,
                  note='一般情況，不在官方節目裡。天剛亮、觀光客還沒進島時最多。'))

SPOTS_ = [
  ('c_giacomo', '聖雅各伯廣場', "Campo San Giacomo dell'Orio", [45.440042, 12.327757], '聖十字區的安靜廣場，周圍多是在地人。面具節期間有街頭表演；2/9 尼科洛蒂的瑪麗亞從這裡登台、上船。'),
  ('c_garibaldi', '加里波底大道', 'Via Garibaldi', [45.432260, 12.353118], '城堡區最寬的街，往東走就離開主要觀光區。面具節期間的街頭表演在街上的半圓形廣場（Esedra）。'),
  ('c_goldoni', '哥爾多尼劇院', 'Teatro Goldoni', [45.436346, 12.335219], '里亞托橋附近的劇院，面具節期間演出戲劇，要買票。'),
  ('c_evang', '聖若望福音大會堂', 'Scuola Grande San Giovanni Evangelista', [45.438146, 12.326099], '中世紀兄弟會的會館。面具節期間 1/25 選出 12 位瑪麗亞，2/5、2/6 有音樂劇場。'),
  ('c_bruzane', 'Bru Zane 宮', 'Palazzetto Bru Zane', [45.438751, 12.326676], '推廣法國浪漫派音樂的小型音樂廳。面具節期間放默片，配現場鋼琴，要買票。'),
  ('c_casino', "Ca' Vendramin Calergi", "Ca' Vendramin Calergi", [45.442690, 12.330121], '大運河旁的文藝復興宮殿。面具節的官方晚宴秀在這裡，21:00 開始，到隔天 01:00，要買票。'),
  ('c_ateneo', '威尼斯文藝學院', 'Ateneo Veneto', [45.434052, 12.333917], '鳳凰歌劇院旁的學術機構。面具節期間有攝影展和講座，官網沒寫開放時間。'),
  ('c_groggia', 'Groggia 小劇場', 'Teatrino Groggia', [45.447743, 12.327476], '坎納雷吉歐區公園裡的小劇場，面具節期間演兒童劇，要買票。'),
  ('c_soranzo', '索蘭佐宮', 'Palazzo Soranzo', [45.437697, 12.330371], '聖保羅廣場旁的宮殿。面具節期間每天 10:30–19:30 有卡薩諾瓦主題的互動演出，要買票。'),
  ('c_albrizzi', 'Albrizzi-Capello 宮', 'Palazzo Albrizzi-Capello', [45.442576, 12.335954], '坎納雷吉歐區的宮殿（Cannaregio 4118），面具節期間有兩場音樂會，要買票。'),
  ('c_laneri', 'Laneri 小會堂', 'Scoletta dei Laneri', [45.436596, 12.322910], '聖十字區的小會堂（Salizada San Pantalon 131/A），2/4 有兩場戲劇演出。'),
]
LABEL = {'formosa': '聖瑪利亞福摩薩廣場', 'geremia': '聖耶肋米亞廣場', 'dogana': '海關角', 'rialto': '里亞托橋'}

# 2027-01-01 her ask: in this mode, the areas with a free event on at the chosen moment are purple (main island only).
# free = open-air events in public squares and on the canal. Indoor things are never marked free unless the site says so.
_FREE = ('聖馬可廣場舞台', '街頭表演', '最美面具', '威尼斯節', '瑪麗亞節', '斬牛頭', '傳統嘉年華', '尼科洛蒂', '年度瑪麗亞公布', '華服面具玩家')
for _e in EV: _e['free'] = not _e['off'] and not _e['fee'] and not _e['tba'] and _e['title'].startswith(_FREE)
# outlines: OpenStreetMap squares (Nominatim, simplified); San Cassiano has no outline there, so a small circle
def _strip(line, m=7):
    """a street as an area: its line, m metres to each side"""
    a, b = [], []
    for i, p in enumerate(line):
        q, r = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        dy, dx = (r[0] - q[0]) * 111200, (r[1] - q[1]) * 78050; l = (dx * dx + dy * dy) ** .5
        oy, ox = dx / l * m / 111200, -dy / l * m / 78050
        a.append([round(p[0] + oy, 6), round(p[1] + ox, 6)]); b.append([round(p[0] - oy, 6), round(p[1] - ox, 6)])
    return a + b[::-1]
AREAS = {
  'piazza': [[45.43393,12.33715],[45.43344,12.33741],[45.43393,12.33919],[45.43400,12.33915],[45.43396,12.33900],[45.43407,12.33894],[45.43415,12.33921],[45.43425,12.33943],[45.43470,12.33924],[45.43481,12.33963],[45.43488,12.33984],[45.43509,12.33974],[45.43500,12.33956],[45.43480,12.33911],[45.43465,12.33884]],
  'c_piazzetta': [[45.43399,12.33915],[45.43322,12.33958],[45.43336,12.34007],[45.43417,12.33975],[45.43424,12.33979],[45.43430,12.33969],[45.43425,12.33943],[45.43415,12.33921],[45.43402,12.33927]],
  'margherita': [[45.43367,12.32260],[45.43360,12.32271],[45.43376,12.32340],[45.43384,12.32379],[45.43456,12.32412],[45.43492,12.32430],[45.43501,12.32390],[45.43491,12.32385],[45.43448,12.32356],[45.43424,12.32340],[45.43392,12.32300],[45.43373,12.32273]],
  'c_giacomo': [[45.43989,12.32698],[45.43989,12.32713],[45.43969,12.32715],[45.43968,12.32702],[45.43962,12.32701],[45.43972,12.32742],[45.43982,12.32774],[45.44006,12.32791],[45.44042,12.32815],[45.44046,12.32800],[45.44046,12.32773],[45.44036,12.32765],[45.44023,12.32762],[45.44015,12.32767],[45.44005,12.32762],[45.43996,12.32755],[45.44002,12.32729],[45.43997,12.32728],[45.43998,12.32702]],
  'geremia': [[45.44313,12.32454],[45.44299,12.32474],[45.44284,12.32454],[45.44269,12.32473],[45.44275,12.32490],[45.44284,12.32518],[45.44288,12.32536],[45.44318,12.32512],[45.44339,12.32493],[45.44335,12.32484],[45.44332,12.32487]],
  'formosa': [[45.43759,12.34044],[45.43728,12.34072],[45.43718,12.34073],[45.43721,12.34084],[45.43712,12.34086],[45.43717,12.34116],[45.43700,12.34126],[45.43691,12.34126],[45.43689,12.34113],[45.43673,12.34130],[45.43701,12.34163],[45.43744,12.34121],[45.43786,12.34076]],
  'stefano': [[45.43259,12.32946],[45.43244,12.33013],[45.43254,12.33017],[45.43252,12.33027],[45.43262,12.33030],[45.43264,12.33021],[45.43291,12.33036],[45.43285,12.33059],[45.43319,12.33075],[45.43358,12.33097],[45.43369,12.33071],[45.43375,12.33064],[45.43366,12.33052],[45.43316,12.33000],[45.43308,12.33018],[45.43262,12.32972],[45.43265,12.32954]],
  'c_garibaldi': _strip([[45.43196,12.350723],[45.432044,12.351396],[45.432122,12.352014],[45.43226,12.353122],[45.432341,12.353768],[45.432388,12.354139],[45.432443,12.354901],[45.432487,12.355521]]),
  'c_cassiano': dict(c=[45.4396017, 12.3319135], r=16),
}
# water parades: the stretch of the Grand Canal (points of canal.json, last point = the Piazzetta landing)
for _e in EV:
    if _e['title'] == '威尼斯節：水上遊行': _e['canal'] = [17, 29]
    elif _e['title'] == '瑪麗亞節：水上遊行': _e['canal'] = [14, 31]
    elif _e['title'] == '尼科洛蒂的瑪麗亞：水上遊行': _e['canal'] = [9, 31]

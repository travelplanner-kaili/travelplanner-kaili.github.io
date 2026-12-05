# 2026-12-05 her rule: every eating place gets a translated menu. Read from each shop's Google Maps 菜單 tab (2026-12-05).
# Rows: [original, English (if different), 中文, price]
def _e(rows): return [[en, '', zh, p] for en, zh, p in rows]
VAGONE = [
 ['陸上前菜 Land starters', _e([('Tomato and basil bruschetta', '番茄羅勒烤麵包', '8.00'), ('Mixed bruschetta (mozzarella, zucchini, tomato)', '綜合烤麵包', '10.00'),
   ('Caprese', '番茄莫札瑞拉', '12.00'), ('Beef carpaccio with rucola and grana', '生牛肉薄片配芝麻葉起司', '15.00'), ('Selection of cured meats / cheeses', '冷肉拼盤／起司拼盤', '18.00')])],
 ['海鮮前菜 Seafood starters', _e([('Marinara mussels', '番茄淡菜', '15.00'), ('Sardines and shrimps in saor', '威尼斯醋漬沙丁魚和蝦', '16.00'),
   ('Creamed cod and polenta', '鱈魚泥配玉米糕（威尼斯菜）', '18.00'), ('Octopus and soft potatoes', '章魚馬鈴薯', '18.00'), ('Scallops au gratin', '焗烤扇貝', '18.00'), ('Tuna tartare', '鮪魚韃靼', '18.00')])],
 ['海鮮麵 First sea courses', _e([('Tagliolini with cuttlefish ink', '墨魚汁細麵', '18.00'), ('Spaghetti with clams', '蛤蜊麵', '18.00'),
   ('Tagliatelle with prawns and red orange', '血橙鮮蝦寬麵', '18.00'), ('Spaghetti seafood', '海鮮麵', '21.00'), ('Risotto with shrimps and zucchini', '鮮蝦櫛瓜燉飯', '21.00'), ('Tagliolini with lobster', '龍蝦細麵', '28.00')])],
 ['陸上麵 Primi di terra', _e([('Spaghetti with tomato sauce and basil', '番茄羅勒麵', '12.00'), ('Ravioli with sage butter', '鼠尾草奶油義大利餃', '14.00'),
   ('Tagliatelle bolognese', '波隆那肉醬寬麵', '16.00'), ('Fettuccine Alfredo (chicken, cream, mushrooms)', '雞肉蘑菇奶油寬麵', '16.00')])],
 ['海鮮主菜 Secondi mare', _e([('Fried calamari', '炸魷魚', '22.00'), ('Grilled calamari', '烤魷魚', '24.00'), ('Cuttlefish in black, Venetian style', '威尼斯墨汁燉墨魚', '24.00'),
   ('Grilled prawns', '烤大蝦', '30.00'), ('Mixed fried fish', '綜合炸海鮮', '30.00'), ('Baked sea bass', '烤鱸魚', '35.00'), ('Mixed grill fish', '綜合烤海鮮', '45.00')])],
 ['肉類主菜 Secondi terra', _e([('Veal escalopes', '小牛肉片', '22.00'), ('Venetian liver', '威尼斯洋蔥炒肝', '22.00'), ('Sliced Black Angus', '安格斯牛肉片', '26.00'),
   ('Beef fillet in red port wine / with green pepper', '牛菲力（波特酒醬／綠胡椒醬）', '28.00')])],
 ['沙拉 Salads（每種）', _e([('McLaren: grilled chicken, corn, red onion', '烤雞玉米沙拉', '15.00'), ('Porsche: shrimps, zucchini, rucola', '鮮蝦櫛瓜沙拉', '15.00'),
   ('Ferrari: tuna, grana, tomato, rucola', '鮪魚起司沙拉', '15.00'), ('Bugatti: smoked salmon, zucchini, rucola', '煙燻鮭魚沙拉', '15.00')])],
 ['甜點、飲料 Dolci · Drinks', _e([('Tiramisù with honey / Pistachio semifreddo / Lemon cake / Panna cotta', '蜂蜜提拉米蘇／開心果冰淇淋蛋糕／檸檬蛋糕／奶酪（每樣）', '8.00'),
   ('Spritz / Bellini', '開胃酒', '6.00'), ('Coffee / Cappuccino', '濃縮咖啡／卡布奇諾', '2.00 / 3.00'), ('Water', '水', '3.00')])],
]
NOTE = ['價格照 Google 地圖菜單（2026-12 查），現場為準。']

def _i(rows): return [[it, '', zh, p] for it, zh, p in rows]
OPPA = [
 ['前菜 Antipasti', _i([('Ravioli al vapore (6 pz): gamberetti / pollo / maiale / verdure', '蒸餃 6 顆（蝦、雞肉、豬肉、蔬菜）', '6.00'), ('Ravioli fritti (6 pz)', '煎餃 6 顆（同上口味）', '6.00'),
   ('Frittella di frutti di mare', '海鮮煎餅', '8.00'), ('Frittelle di verdure', '蔬菜煎餅', '8.00'), ('Tonkatsu', '炸豬排', '12.00'), ('Cotoletta di pollo', '炸雞排', '13.00'),
   ('Cosce di pollo fritte', '韓式炸雞腿', '15.00'), ('Patate fritte', '薯條', '5.00')])],
 ['飯麵 Primi', _i([('Bibimbap', '石鍋拌飯', '12.00'), ('Gnocchi di riso piccanti coreani', '辣炒年糕', '12.00'), ('… al formaggio', '起司辣炒年糕', '15.00'),
   ('Gnocchi di riso coreani con manzo', '牛肉炒年糕', '13.00'), ('Spaghetti di soia coreani con manzo / frutti di mare', '韓式炒冬粉（牛肉／海鮮）', '13.00'),
   ('… con verdure', '蔬菜炒冬粉', '10.00'), ('Tagliatelle istantanee saltate', '炒泡麵', '12.00'), ('Riso con gamberi fritti', '炸蝦飯', '10.00')])],
 ['湯 Zuppe', _i([('Noodles istantanei coreani', '韓式泡麵', '10.00'), ('Zuppa di kimchi', '泡菜鍋', '13.00'), ('Zuppa di tofu ai frutti di mare', '海鮮豆腐鍋', '15.00'),
   ('Zuppa di ravioli di riso con gnocchi', '餃子年糕湯', '12.00'), ('Zuppa di manzo con ravanello bianco', '牛肉蘿蔔湯', '12.00'), ('Zuppa di costolette', '排骨湯', '18.00'),
   ("Zuppa dell'esercito coreano", '部隊鍋', '20.00')])],
 ['主菜 Secondi', _i([('Maiale in agrodolce', '糖醋豬肉', '15.00'), ('Maiale alla piastra piccante', '辣炒豬肉', '15.00'), ('Manzo alla piastra', '鐵板牛肉（烤肉）', '15.00'),
   ('Barbecue coreano maiale / manzo', '韓式烤肉（豬／牛）', '25.00')])],
]

SARACENO = [
 ['前菜 Antipasti', [['Ostriche di Caorle', 'Caorle oysters (each)', '卡奧萊生蠔（一顆）', '7.00'], ['Capesante alla Saraceno', 'Scallops', '扇貝（一顆）', '7.00'],
   ['Sarde in saór', 'Venetian marinated sardines', '威尼斯醋漬沙丁魚', '19.00'], ['Baccalà mantecato', 'Creamed salt cod', '鱈魚泥', '23.00'], ['Sauté di cozze', 'Mussels', '炒淡菜', '22.00'],
   ['Caprese di burrata', 'Burrata, cherry tomatoes', '布拉塔起司番茄', '26.00'], ['Insalata di polpo e avocado', 'Octopus & avocado', '章魚酪梨沙拉', '32.00'],
   ['Carpaccio di manzo', 'Beef carpaccio, truffle cream', '松露生牛肉薄片', '34.00']]],
 ['麵和燉飯 Primi', [['Pennette al pesto', 'Genovese pesto', '青醬筆管麵', '21.00'], ['Tagliatelle alla bolognese', 'Bolognese', '肉醬寬麵', '22.00'],
   ['Lasagna alla bolognese', 'Lasagna', '千層麵', '23.00'], ['Spaghetti alla carbonara', 'Carbonara', '培根蛋麵', '26.00'],
   ['Spaghetti alle vongole veraci', 'Chioggia clams', '蛤蜊麵', '28.00'], ['Spaghetti ai frutti di mare', 'Local seafood', '海鮮麵', '28.00'],
   ['Spaghetti al nero di seppia', 'Cuttlefish ink', '墨魚汁麵', '29.00'], ['Zuppa di pesce', 'Fish soup', '海鮮湯', '30.00'],
   ['Risotto crema di scampi', 'Creamy scampi risotto', '海螯蝦奶油燉飯', '37.00'], ["Linguine all'astice", 'Adriatic lobster', '龍蝦扁麵', '52.00'],
   ['Risotto ai frutti di mare (2 人份)', 'Seafood risotto for two', '海鮮燉飯（兩人份）', '70.00']]],
 ['主菜 Secondi', [['Seppie alla veneziana', 'Venetian cuttlefish', '威尼斯墨汁燉墨魚', '28.00'], ['Gran fritto misto', 'Mixed fried fish', '綜合炸海鮮', '33.00'],
   ['Salmone al pepe rosa', 'Salmon, pink pepper', '粉紅胡椒鮭魚', '32.00'], ['Polpo alla griglia', 'Grilled octopus', '烤章魚', '38.00'],
   ['Filetto di branzino', 'Sea bass fillet', '烤鱸魚排', '42.00'], ['Fegato alla veneziana', 'Venetian liver', '威尼斯洋蔥炒肝', '37.00'],
   ['Milanese di pollo', 'Chicken milanese', '米蘭炸雞排', '27.00'], ['Costolette di agnello', 'Lamb chops', '小羊排', '42.00'], ['Filetto di manzo', 'Beef fillet', '牛菲力', '48.00']]],
 ['披薩 Pizze', [['Margherita', 'Tomato, mozzarella', '瑪格麗特', '18.00'], ['Napoletana e la sua bufala', 'Buffalo mozzarella', '水牛起司披薩', '20.00'],
   ['Ortolana', 'Vegetables', '蔬菜披薩', '20.00'], ['La Friulana', 'San Daniele ham, burrata, pistachio pesto', '火腿布拉塔開心果', '26.00'],
   ['Tartufata Saraceno', 'Smoked salmon, black truffle', '煙燻鮭魚黑松露', '32.00']]],
 ['沙拉、配菜 Insalate · Contorni', [['Insalata Caesar', 'Caesar salad', '凱撒沙拉', '27.00'], ['Mediterranea', 'Cheese & olives', '地中海沙拉', '22.00'],
   ['Patate al forno o fritte', 'Roast or fried potatoes', '烤馬鈴薯／薯條', '10.00'], ['Verdure grigliate', 'Grilled vegetables', '烤蔬菜', '12.00']]],
]
SARACENO_NOTE = ['價格照 Google 地圖菜單（2026-12 查），運河邊觀光區價位偏高；丁骨牛排、整條魚按重量計價。現場為準。']

ZEMEI = [
 ['威尼斯小點 Cicchetti', [['Cicchetti', 'Small bites on bread', '一般小點（麵包上放料）', '2.50'], ['Cicchetti di pesce', 'Fish cicchetti', '海鮮小點（例如鱈魚泥、醋漬沙丁魚）', '3.00'],
   ['Paninetti', 'Mini sandwiches', '迷你三明治', '3.00'], ['Polpette', 'Meatballs', '炸肉丸', '2.50'], ['Cicchetti su disponibilità', 'Specials of the day', '當天特別款，看櫃檯', '']]],
 ['杯裝酒 Vino al bicchiere', [['Prosecco DOCG', 'Prosecco', '普羅賽克氣泡酒', '5.00'], ['Vino col fondo', 'Unfiltered sparkling', '瓶中發酵氣泡酒', '4.00'],
   ['Bianchi (Soave, Pinot Grigio, Friulano…)', 'White wines', '白酒（每杯）', '3.00–5.00'], ['Franciacorta / Alta Langa', 'Classic-method sparkling', '傳統法氣泡酒', '7.00']]],
]

BISTROT = [
 ['生食 I crudi di mare', [['Ostrica Gillardeau (al pezzo)', 'Gillardeau oyster, each', '法國 Gillardeau 生蠔（一顆）', '10.00'], ['Carabineros (al pezzo)', 'Galician red prawn, each', '西班牙胭脂蝦（一隻）', '55.00'],
   ['Gran crudo di pesce e crostacei', 'Raw seafood platter', '綜合生海鮮盤', '60.00'], ['Caviale Asetra 18 g', 'Oscietra caviar with blinis', '魚子醬 18 克配小煎餅', '90.00']]],
 ['前菜 Antipasti', [['"Chic-etti" – antipasti di pesce', 'Prawn in saor, creamed cod, sturgeon, seared scallop', '海鮮小點拼盤（醋漬蝦、鱈魚泥、鱘魚、煎扇貝）', '45.00'],
   ['Caprese gourmet', 'Buffalo mozzarella mousse, San Marzano tomato', '創意番茄水牛起司', '28.00'], ['Confit byaldi (vegano)', 'Ratatouille, sweet pepper cream', '普羅旺斯燉菜（純素）', '28.00']]],
 ['麵 Primi', [['Lasagnetta al ragout di manzo', 'Beef ragù lasagna', '牛肉醬千層麵', '28.00'], ['Spaghetti con le seppie in "nero"', '19th-century Venetian cuttlefish-ink spaghetti', '十九世紀威尼斯古法墨魚麵', ''],
   ['Fusilloni "Oro & Oro" (vegano)', 'Yellow tomato cream, 24k gold dust', '黃番茄螺旋麵撒金箔（純素）', '34.00']]],
 ['主菜 Secondi', [['Fegato alla veneziana', 'Calf liver, onion, polenta (19th c.)', '威尼斯洋蔥炒肝配玉米糕（十九世紀古法）', '32.00'],
   ['Faraona in salsa "pevarada"', 'Guinea fowl, 16th-century pepper sauce', '珍珠雞配十六世紀胡椒醬', '36.00'], ['Giardino di stagione (vegano)', 'Hummus & seasonal vegetables', '季節蔬菜配鷹嘴豆泥（純素）', '30.00']]],
 ['甜點 Desserts', [['Tiramisù', 'Reinterpreted Treviso tiramisù', '創意提拉米蘇', '16.00'], ['Crema "Rosada"', 'Old Venetian orange crème brûlée', '威尼斯古法柳橙烤布蕾', '16.00'], ['Torta "Biancha Reale"', 'Ginger cheesecake rose, lemon, raspberry', '薑味起司蛋糕玫瑰', '']]],
 ['套餐 Menu', [['Menù romantico veneziano', '3 courses, Prosecco, dessert; drinks, tax & service extra', '浪漫晚餐：三道菜、氣泡酒、甜點（不含酒水、稅和服務費）', '150.00 / 人']]],
]
BISTROT_NOTE = ['價格照 Google 地圖菜單（2026-12 查），另有「威尼斯歷史菜」和純素品嚐套餐，價格看現場。一人約 €100 以上。']

def _n(rows): return [[it, en, zh, ''] for it, en, zh in rows]
PONTINI = [
 ['前菜 Antipasti', _n([('Sarde in saor', 'Sardines, sweet onion, raisins, pine nuts', '威尼斯醋漬沙丁魚'), ('Alici marinate', 'Marinated anchovies', '醃鯷魚'),
   ('Baccalà mantecato', 'Creamed cod', '鱈魚泥'), ('Cocktail di gamberi', 'Shrimp cocktail', '鮮蝦雞尾酒杯'), ('Affettati misti / Formaggi', 'Cold cuts / cheeses', '冷肉／起司'), ('Caprese', 'Tomato & mozzarella', '番茄莫札瑞拉')])],
 ['海鮮麵 Primi di pesce', _n([('Spaghetti allo scoglio', 'Mussels, clams, prawns', '海鮮麵'), ('Spaghetti con seppie in umido', 'Cuttlefish in black sauce', '墨魚汁麵'),
   ('Gnocchi con rucola e gamberi', 'Rocket & shrimp', '芝麻葉鮮蝦麵疙瘩'), ('Tagliatelle con capesante e porcini', 'Scallops & porcini', '扇貝牛肝菌寬麵'), ('Pennette al salmone', 'Salmon', '鮭魚筆管麵'), ('Ravioli di pesce al pomodoro', 'Fish ravioli', '魚肉義大利餃')])],
 ['陸上麵 Primi di carne', _n([('Lasagne della casa', 'Homemade lasagne', '自家千層麵'), ('Spaghetti al ragù', 'Bolognese', '肉醬麵'), ("Pasta all'amatriciana", 'Tomato, bacon, onion', '阿瑪翠斯麵'),
   ('Gnocchi al ragù / pomodoro / gorgonzola', 'Potato gnocchi', '馬鈴薯麵疙瘩（肉醬／番茄／藍紋起司）')])],
 ['主菜 Secondi', _n([('Frittura mista', 'Fried squid & prawns', '綜合炸海鮮'), ('Seppie in nero', 'Cuttlefish in ink', '墨汁燉墨魚'), ('Baccalà alla vicentina', 'Vicenza-style salt cod', '維琴察燉鱈魚'),
   ('Fegato alla veneziana (solo inverno)', 'Venetian liver, winter only', '威尼斯洋蔥炒肝（只有冬天）'), ('Filetto di manzo all\'aceto balsamico', 'Beef fillet, balsamic', '巴薩米克醋牛菲力'),
   ('Cotoletta alla milanese', 'Breaded pork cutlet', '米蘭炸豬排'), ('Parmigiana di melanzane e zucchine', 'Eggplant & zucchini parmigiana', '焗烤茄子櫛瓜')])],
 ['配菜、甜點 Contorni · Dolci', _n([('Verdure ai ferri', 'Grilled vegetables', '烤蔬菜'), ('Patatine fritte', 'Fries', '薯條'), ('Tiramisù della casa (per due)', 'Homemade tiramisù for two', '自家提拉米蘇（兩人份）')])],
]
PONTINI_NOTE = ['Google 地圖菜單沒有標價格（網誌寫的價格見介紹）；以現場為準。']

FARINI = [
 ['披薩片 Pizze（每片）', _i([('Margherita', '瑪格麗特', '5.40'), ('Speck e brie', '煙燻火腿布里起司', '5.40'), ('Salame piccante', '辣味臘腸', '5.40'), ('Quattro formaggi', '四起司', '5.40'),
   ('Verdure miste / Zucchine', '綜合蔬菜／櫛瓜', '5.40'), ('Cotto e crescenza', '火腿軟起司', '5.40'), ('Prosciutto e funghi', '火腿蘑菇', '5.40'), ('Speciale', '今日特製', '5.40')])],
 ['佛卡夏 Focacce', _i([('Focaccia condita', '佛卡夏（有調味）', '3.80'), ('Focaccia farcita', '夾餡佛卡夏', '8.50')])],
 ['甜點 Dolci', _i([('Croissant', '可頌', '1.80'), ('Cookies / Muffin', '餅乾／馬芬', '4.10'), ('Plum cake', '磅蛋糕', '4.60'), ('Tiramisù', '提拉米蘇', '5.10'), ('Crostata', '果醬塔', '')])],
 ['咖啡、早餐 Caffetteria', _i([('Espresso', '濃縮咖啡', '1.50'), ('Cappuccino', '卡布奇諾', '2.20'), ('Latte macchiato', '拿鐵瑪奇朵', '2.60'), ('Americano', '美式咖啡', '2.80'),
   ('Marocchino', '摩洛哥咖啡（可可加奶泡）', '2.80'), ('Cioccolata', '熱巧克力', '5.60'), ('Tea', '茶', '3.60'), ('Spremuta', '現榨柳橙汁', '5.50'), ('Granola', '優格穀片', '6.50'), ('Macedonia', '水果杯', '5.00')])],
]

NATURA = [['Google 地圖熱門品項（沒有價目表）', _i([('Gelato cioccolato e pistacchio', '巧克力開心果冰淇淋', ''), ('Cioccolato di Dubai', '杜拜巧克力口味', ''),
   ('Mochi al pistacchio / al matcha', '開心果／抹茶冰淇淋麻糬', ''), ('Mochi mango e cioccolato', '芒果巧克力冰淇淋麻糬', '')])]]
NATURA_NOTE = ['Google 地圖只有熱門品項、沒有價格；一球約 €2–3（推薦文資料）。']
AMORINO = [
 ['冰淇淋 Gelato', _i([('Gelato (玫瑰花造型，依杯子／甜筒大小，口味不限)', '冰淇淋，Google 標起價', '1.30'), ('Alternative vegetali', '植物奶加價', '+1.00'),
   ('Gianduiotto (fondente / latte / bianco)', '巧克力殼冰淇淋（黑巧＋巧克力、牛奶巧＋榛果、白巧＋開心果）', '1.90')])],
 ['冰淇淋馬卡龍 Macaron al gelato', _i([('Macaron classico', '冰淇淋馬卡龍（覆盆子、巧克力、香草、開心果、鹹焦糖、提拉米蘇、荔枝玫瑰）', '1.90'),
   ('Macaron grandioso', '大顆的', '4.90'), ('12 macaron take away', '12 顆外帶盒', '23.00')])],
 ['可麗餅、鬆餅 Crêpes · Waffles', _i([('Crêpe zucchero', '糖可麗餅', '4.50'), ('Crêpe con topping', '可麗餅加醬（榛果巧克力、焦糖、開心果）', '5.50'),
   ('Crêpe con gelato (2 gusti)', '可麗餅加 2 種冰淇淋', '6.50'), ('Waffle sticks', '鬆餅棒加 1 種醬', '6.00'), ('La Perfetta', '3 種冰淇淋＋醬＋鮮奶油', '8.50')])],
 ['飲料 Caffetteria · Latte', _i([('Caffè espresso', '濃縮咖啡', '1.20'), ('Cappuccino', '卡布奇諾', '2.70'), ('Latte pistacchio / gianduja / caramello', '開心果／榛果巧克力／焦糖拿鐵', '5.00')])],
]

GROM = [
 ['外帶冰淇淋 Gelato（Google 只列外帶品項）', _i([('Barattolo pistacchio 430 ml', '開心果冰淇淋盒（無麩質）', '8.50'), ('Barattolo caramello salato 430 ml', '鹹焦糖冰淇淋盒（無麩質）', '8.50')])],
 ['可麗餅、甜甜圈 Crêpes · Bomboloni', _i([('Crêpe gianduia con gelato', '榛果巧克力可麗餅加 1 球冰淇淋（無麩質）', '10.00'), ('Crêpe pistacchio', '開心果醬可麗餅（無麩質）', '8.00'),
   ('Bombolone gianduia / pistacchio', '夾餡甜甜圈（榛果巧克力／開心果）', '3.00'), ('Bombolone semplice', '原味甜甜圈', '2.50'), ('Croissant alla gianduia', '榛果巧克力可頌', '2.50')])],
]
GROM_NOTE = ['Google 地圖菜單是外送平台的品項；店裡甜筒、杯裝冰淇淋看現場價目板（冰淇淋全部無麩質）。']

# ---- 2026-12-05 new: venicetraveltips best pastry shops ----
ROSASALVA = [['糕點、輕食 Pasticceria · Gastronomia', _i([('Pasticceria al pezzo', '單個糕點（泡芙 bignè、千層、迷你提拉米蘇等）', '1.80'), ('Croissant / farcito', '可頌／夾餡可頌', '1.80 / 2.00'),
   ('Croissant mignon', '迷你可頌', '1.30'), ('Croissant salato', '鹹可頌', '2.30'), ('Ciacina', '小披薩餅', '4.00'), ('Tramezzino', '三角三明治', '2.40'), ('Pizzetta', '小披薩', '2.80'),
   ('Toast / farcito', '烤吐司／夾餡', '4.20 / 5.20'), ('Torta salata', '鹹派', '3.50'), ('Primo / Secondo / Piatto unico', '午餐：麵／主菜／一盤餐', '8.00 / 9.00 / 10.00')])]]
TONOLO = [
 ['糕點 Pasticceria', _i([('Paste al pezzo', '單個糕點（招牌奶油泡芙 bignè、水果塔、可頌、嘉年華炸球 frittelle）', '1.60'), ('Salatini / pizzette', '鹹點／小披薩', '1.80'),
   ('Torte salate (al pezzo)', '鹹派一塊', '1.80'), ('Pasticcini (al kg)', '小糕點秤重（每公斤）', '30.00'), ('Focaccia veneziana (al kg)', '威尼斯甜麵包（每公斤）', '28.00')])],
 ['咖啡 Caffè', _i([('Caffè espresso', '濃縮咖啡', '1.30'), ('Cappuccino', '卡布奇諾', '1.80'), ('Macchiatone', '大杯瑪奇朵', '1.60'), ('Marocchino', '摩洛哥咖啡', '2.00'),
   ('Caffè latte', '咖啡拿鐵', '2.00'), ('Cioccolata / con panna', '熱巧克力／加鮮奶油', '3.00 / 3.50'), ('Spremuta', '現榨柳橙汁', '3.50'), ('Spritz con prosecco', '開胃酒', '4.00')])],
]
TONOLO_NOTE = ['價格照 Google 地圖菜單（2026-12 查），站在櫃檯吃的價格；現場為準。']
DALMAS = [['Google 地圖菜單（沒有標價格）', _i([('Brioches / con pistacchio', '可頌／開心果可頌', ''), ('Pastine', '小糕點', ''), ('Operà', '歐培拉蛋糕', ''), ('Cannolo alla siciliana', '西西里捲', ''),
   ('Dolci della tradizione (/100 g)', '傳統甜點（秤重）', ''), ('Pizzette di sfoglia', '酥皮小披薩', ''), ('Panettone salato', '鹹潘妮朵妮', ''),
   ('Cappuccino · Marocchino · Cioccolata in tazza · Cold brew', '卡布奇諾、摩洛哥咖啡、熱巧克力、冷萃', ''), ('Spritz · Calice prosecco', '開胃酒、氣泡酒', '')])]]
RIZZARDINI = [['Google 地圖熱門品項（沒有價目表）', _i([('Frittelle con crema', '奶油炸球（嘉年華甜點，很多威尼斯人說是全城最好吃）', ''), ('Tiramisù', '提拉米蘇', ''), ('Sfogliatine', '千層酥', ''),
   ('Pasta di mandorle', '杏仁小點', ''), ('Krapfen alla crema', '奶油甜甜圈', ''), ('Biscotti al cioccolato', '巧克力餅乾', ''), ('Fetta di pan di Spagna', '海綿蛋糕', ''), ('Caffè · Cappuccino · Cioccolata calda', '咖啡、卡布奇諾、熱巧克力', '')])]]
COLUSSI = [['Google 地圖品項（沒有價目表）', _i([('Focaccia veneziana', '威尼斯甜麵包（招牌）', ''), ('Kipfel', '杏仁膏可頌', ''), ('Biscottini / biscotti decorati', '小餅乾／糖霜餅乾', ''),
   ('Tortina alle mandorle', '杏仁小塔', ''), ('Cannolo siciliano', '西西里捲', ''), ('Brioche salate', '鹹麵包', ''), ('San Martino', '聖馬丁餅（11 月節慶）', '')])]]
BONIFACIO = [['Google 地圖熱門品項（沒有價目表）', _i([('Baci in gondola', '「貢多拉之吻」小餅乾', ''), ('Bignè alla crema', '奶油泡芙', ''), ('Croissant / sfoglie', '可頌／酥皮點心', ''),
   ('Frittelle al pistacchio', '開心果炸球（嘉年華）', ''), ('Zaeti al cioccolato', '巧克力玉米粉小餅', ''), ('Crostata di pistacchio / di mele', '開心果塔／蘋果塔', ''), ('Torta di riso e latte', '米布丁蛋糕', ''), ('Meringa', '蛋白霜', '')])]]
BALLARIN = [
 ['糕點、輕食 Pasticceria dolce e salata', _i([('Pasticceria (al pezzo)', '單個糕點（可頌、塔、泡芙）', '3.50'), ('Pizzetta', '小披薩', '2.50'), ('Tramezzino', '三角三明治', '3.00'), ('Schiacciata', '夾餡扁麵包', '3.00'),
   ('Panino imbottito / farcito', '帕尼尼', '3.50 / 4.50'), ('Piadina', '義式薄餅捲', '4.00'), ('Toast / farcito', '烤吐司', '3.50 / 4.50')])],
 ['冰淇淋、咖啡 Gelati · Caffè', _i([('Cono (1 pallina)', '甜筒 1 球', '2.50'), ('Coppa', '杯裝', '3.50'), ('Caffè espresso', '濃縮咖啡', '2.50'), ('Cappuccino', '卡布奇諾', '3.00'),
   ('Caffèlatte', '咖啡拿鐵', '3.50'), ('Cioccolata', '熱巧克力', '4.50'), ('Tè', '茶', '3.50')])],
]
# ---- 2026-12-05 new: venicetraveltips hidden restaurants ----
CICHETO = [
 ['前菜 Appetizers', _e([('House selected cicheti', '綜合威尼斯小點', '18.00'), ('Cicheto (each)', '單點小點（一個）', '3.00'), ('Fried vegetables, cod & stuffed zucchini flower', '炸蔬菜、鱈魚、鑲櫛瓜花', '15.00'),
   ('Octopus, creamed stockfish & sardines in saor', '章魚、鱈魚泥、醋漬沙丁魚', '18.00'), ('Tuna tartare with orange & olives', '鮪魚韃靼', '18.00'), ('Beef tartare', '牛肉韃靼', '18.00'), ('Burrata, anchovies & tomato', '布拉塔起司配鯷魚番茄', '14.00')])],
 ['麵 First courses', _e([('Bigoli in traditional Venice style', '威尼斯粗麵（洋蔥鯷魚醬）', '16.00'), ('Bigoli with duck sauce', '鴨肉醬粗麵', '16.00'), ('Spaghetti with cuttlefish ink', '墨魚汁麵', '18.00'),
   ('Spaghetti with clams', '蛤蜊麵', '18.00'), ('Bigoli with lamb sauce', '羊肉醬粗麵', '16.00'), ('Tagliatelle, basil, burrata, olives', '羅勒布拉塔寬麵', '16.00')])],
 ['主菜 Main courses', _e([('Cuttlefish Venice style with polenta', '墨汁燉墨魚配玉米糕', '18.00'), ('Stuffed squids', '鑲魷魚', '18.00'), ('Traditional mixed fried fish', '綜合炸海鮮', '25.00'),
   ('Stockfish in 3 traditional styles with polenta', '三種傳統鱈魚配玉米糕', '20.00'), ('Veal liver with figs, old Venice style', '威尼斯古法無花果小牛肝', '18.00'), ('Braised pork cheek', '燉豬頰肉', '19.00'),
   ('Vegetable side dish', '配菜蔬菜', '6.00'), ('Dessert', '甜點', '6.00')])],
 ['飲料 Beverages', _e([('Wine by the bottle', '整瓶葡萄酒起', '20.00'), ('Venice craft beer 0.5 l', '威尼斯精釀啤酒', '8.50'), ('Espresso / Cappuccino', '濃縮咖啡／卡布奇諾', '2.00 / 4.00')])],
]
CORTE = [
 ['前菜 Antipasti', _e([('Adriatic tuna carpaccio, balsamic', '亞得里亞海鮪魚薄片', '24.00'), ('Sautè of clams', '炒蛤蜊', '24.00'), ('Steamed seafood, Venetian style', '威尼斯式清蒸海鮮', '26.00'),
   ('Sardines in saor & creamed cod', '醋漬沙丁魚＋鱈魚泥', '20.00'), ('Mantis shrimps, steamed or grilled', '蝦蛄（蒸或烤）', '24.00'), ('Steamed spider crab', '清蒸蜘蛛蟹', '26.00'), ('Beef tartare', '牛肉韃靼', '25.00')])],
 ['麵 Pasta', _e([('Spaghetti with black-ink cuttlefish sauce', '墨魚汁麵', '22.00'), ('Tagliolini with scallops & mushrooms', '扇貝蘑菇細麵', '22.00'), ('Maccheroni alla Norma', '茄子起司通心麵', '24.00'), ('Tagliolini with beef ragù', '牛肉醬細麵', '24.00')])],
 ['主菜 Main courses', _e([('Grilled red mullet', '烤紅鯔魚', '28.00'), ('Grilled octopus', '烤章魚', '28.00'), ('Venetian lagoon duck breast', '潟湖鴨胸', '28.00'), ('Mixed fried fish', '綜合炸海鮮', '30.00'), ('Tofu with vegetable demi-glace', '豆腐配蔬菜醬（素）', '24.00')])],
 ['甜點、配菜 Dessert · Sides', _e([('Tiramisù', '提拉米蘇', '12.00'), ('Zabaione mousse, Venetian biscuits', '沙巴雍慕斯配威尼斯餅乾', '10.00'), ('Artisanal ice creams & sorbets', '自製冰淇淋、雪酪', '6.00'),
   ('Artichoke hearts / grilled vegetables', '朝鮮薊心／烤蔬菜', '8.00')])],
 ['套餐 Set menus', _e([('Lunch set menu', '午間套餐：鮪魚薄片、墨魚麵或扇貝麵、提拉米蘇、一杯白酒', '50.00'), ('Appetiser tasting menu (dinner, whole table)', '前菜品嚐套餐（晚餐、全桌都要點）', '55.00')])],
]
CORTE_NOTE = ['價格照 Google 地圖菜單（2026-12 查），現場為準。']
FRASCA = [['Google 地圖菜單（沒有標價格）', _e([('Venetian-style whipped cod with polenta', '威尼斯鱈魚泥配玉米糕', ''), ('Grilled octopus with Chioggia potato sauce', '烤章魚配馬鈴薯醬', ''), ('Scallops with spinach', '扇貝菠菜', ''),
   ('Raw seafood of the day', '當日生海鮮', ''), ('Tagliolini with fresh seafood', '海鮮細麵', ''), ('Gnocchetti with rockfish', '岩魚小麵疙瘩', ''), ('Calamarata with sardine sauce', '沙丁魚醬圈圈麵', ''),
   ('Ravioli with radicchio & calamari', '紅菊苣魷魚義大利餃', ''), ('Mixed grilled fish & crustaceans', '綜合烤海鮮', '')])]]
MARISA = [['套餐 Menù turistico（Google 地圖只列套餐組成，沒有價格；菜色每天換）', _i([('I piatto', '第一道（麵或湯）', ''), ('II piatto + contorno', '第二道主菜＋配菜', ''), ('1/4 vino · 1/2 acqua · caffè', '四分之一瓶酒、半瓶水、咖啡', '')])]]
MARISA_NOTE = ['推薦文說份量很大、家常威尼斯菜、價位 €；菜色每天由店家決定，沒有固定菜單。']

# ---- 2026-12-05 new: venicetraveltips cicchetti + must-eat ----
ALMERCA = [['杯裝酒 Vino al bicchiere（Google 地圖只列酒單；小點和迷你三明治看櫃檯）', _i([('Prosecco brut "Col San Giacomo"', '普羅賽克氣泡酒', '3.00'),
   ('Prosecco sur-lie', '瓶中發酵氣泡酒', '3.50'), ('Franciacorta', '傳統法氣泡酒', '6.00')])]]
DOMORI = [['杯裝白酒 Vini bianchi（Google 地圖只列酒單；小點看櫃檯）', _i([('Prosecco', '普羅賽克氣泡酒', '4.50'), ('Soave · Custoza · Garganega · Lugana · Pinot grigio', '威尼托一帶的白酒', '5.50'),
   ('Ribolla · Moscato giallo · Gewürztraminer', '白酒（香氣型）', '7.00'), ('Cartizze', '頂級普羅賽克', '7.00'), ('Riesling', '麗絲玲', '8.00')])]]
BANCOGIRO = [
 ['今日菜 Piatti del giorno · Primi', _i([("Tagliatelle al tartufo bianco d'Alba", '白松露寬麵（季節）', '34.80'), ('Le telle nere', '墨魚寬麵配辣淡菜、烏魚子', ''), ('I bigoli al pesto', '青醬粗麵配鹹瑞可塔', '')])],
 ['飲料 Bar', _i([('Spritz · Bellini · Negroni', '開胃酒、貝里尼、內格羅尼', ''), ('Caffè · Cappuccino', '咖啡、卡布奇諾', '')])],
]
BANCOGIRO_NOTE = ['Google 地圖菜單只有部分價格；小點每天現做，看櫃檯。']
ALLARCO = [
 ['夾餡麵包 Le nostre schiacciate', _i([('William: what are you doing?', '煙燻火腿、焦糖洋蔥、奶油起司絲、開心果', '13.00'), ('La Buriana', '豬頸肉、布里起司、芝麻葉、焦糖洋蔥', '13.00'),
   ('Il Magnifico', '火腿、美乃滋、焦糖洋蔥、生菜', '10.00'), ('Venezia', '生火腿、鱈魚泥、芝麻葉、焦糖洋蔥', '14.00'), ('Bufalo Bill', '臘腸、瑞可塔、芝麻葉、核桃', '11.00'), ('Verdi', '肉腸、青醬、番茄、莫札瑞拉', '12.00')])],
 ['杯裝酒 Vino', _i([('Prosecco DOCG', '普羅賽克氣泡酒', '3.50'), ('Garganega · Malvasia · Fiano', '白酒', '4.00'), ('Chiaretto', '粉紅酒', '4.00')])],
]
ALLARCO_NOTE = ['推薦文推的鱈魚泥小點（baccalà mantecato）和醋漬沙丁魚（sarde in saor）在櫃檯，價格看現場。']
GISLON = [['Google 地圖熱門品項（沒有價目表）', _i([('Mozzarella in carrozza (acciuga / prosciutto)', '炸莫札瑞拉三明治（鯷魚／火腿）', ''), ('Frittura mista di pesce', '綜合炸海鮮', ''), ('Arancini', '炸飯糰', ''),
   ('Lasagna di pesce', '海鮮千層麵', ''), ('Seppie alla veneziana con polenta', '墨汁燉墨魚配玉米糕', ''), ('Spaghetti al nero di seppia', '墨魚汁麵', ''), ('Bigoli in salsa', '洋蔥鯷魚粗麵', ''),
   ('Baccalà mantecato / alla vicentina', '鱈魚泥／維琴察燉鱈魚', ''), ('Insalata di piovra', '章魚沙拉', ''), ('Tiramisù', '提拉米蘇', '')])]]
SCHIAVI = [['小點、咖啡 Cicchetti · Caffè', _i([('Cicchetti al pezzo', '小點（一個）', '1.60'), ('Panini con affettati o formaggi', '冷肉或起司小三明治', '4.00'), ('Panini con pesce', '海鮮小三明治', '5.50'),
   ('Aggiunte sui panini', '加料', '1.00'), ('Caffè', '濃縮咖啡', '1.40'), ('Cappuccino', '卡布奇諾', '1.80'), ('Caffelatte', '咖啡拿鐵', '3.00')])]]
TIMON = [['杯裝酒 Vini al calice', _i([('Bio Soave', '有機索阿維白酒', '4.50'), ('Friulano · Arneis · Albana', '白酒', '5.00'), ('Rosé', '粉紅酒', '5.00'), ('Franciacorta / Trento DOC', '傳統法氣泡酒', '8.00'),
   ('Champagne grand cru', '香檳', '14.00'), ('Recioto (vino dolce)', '甜酒', '6.00'), ('Lilo: aperitivo Timon', '店家開胃酒', '5.00')])]]
TIMON_NOTE = ['Google 地圖只有酒單；小點、牛排看現場。']
LELE = [['Google 地圖品項（沒有價目表）', _i([('Panino con prosciutto crudo', '生火腿小三明治（招牌，一個 €1 多）', ''), ('Ombra di vino bianco', '一小杯白酒', ''), ('Cappuccino', '卡布奇諾', '')])]]
LELE_NOTE = ['價格看現場，推薦文說是威尼斯最便宜的小酒館之一。']
RICCIO = [['Google 地圖熱門品項（沒有價目表）', _i([('Panino scrocchio', '招牌：大蒜奶油鹹可頌夾臘腸醬（推薦文推）', ''), ('Cicchetti', '威尼斯小點', ''), ('Mozzarella in carrozza', '炸莫札瑞拉三明治', ''),
   ('Polpette', '炸肉丸', ''), ('Moscardini al pomodoro e polenta', '番茄小章魚配玉米糕', ''), ('Tiramisù alla veneziana', '威尼斯提拉米蘇', ''), ('Aperol spritz', '開胃酒', '')])]]
VEDOVA = [
 ['前菜、小點 Antipasti · Cicchetti', _e([('La polpetta della Vedova', '招牌炸肉丸（一顆）', '2.50'), ('Baccalà mantecato con polenta', '鱈魚泥配玉米糕', '16.00'), ('Sarde e gamberi in saor', '醋漬沙丁魚和蝦', '17.00'),
   ('Selezione mista di pesce', '綜合海鮮前菜', '25.00'), ('Selezione di verdure di stagione', '季節蔬菜', '12.00')])],
 ['麵 Primi', _e([("Tagliolini al ragù d'anatra", '鴨肉醬細麵', '19.00'), ('Spaghetti alla busara', '番茄辣蝦麵', '18.00'), ('Spaghetti alle vongole', '蛤蜊麵', '18.00'), ('Bavette al nero di seppia', '墨魚汁麵', '18.00'),
   ('Bigoli in salsa', '洋蔥鯷魚粗麵', '18.00'), ("Bucatini all'amatriciana", '阿瑪翠斯麵', '17.00'), ('Bavette al pesto', '青醬麵', '17.00')])],
 ['主菜 Secondi', _e([('Frittura mista della casa', '綜合炸海鮮', '23.00'), ('Polpette in umido con polenta', '番茄燉肉丸配玉米糕', '19.00'), ('Seppie alla veneziana', '墨汁燉墨魚', '19.00'),
   ('Fegato alla veneziana', '威尼斯洋蔥炒肝', '21.00'), ('Moscardini in umido', '燉小章魚', '22.00')])],
 ['甜點 Dessert', _e([('Tiramisù', '提拉米蘇', '7.00'), ('Biscotti e vin santo', '杏仁餅配甜酒', '7.00'), ('Strudel di mele', '蘋果捲', '7.00'), ('Pannacotta ai frutti di bosco', '莓果奶酪', '6.50')])],
]
DIAVOLO = [
 ['小點拼盤 Le nostre proposte', _i([('Cichetti misti', '綜合小點', '15.00'), ('Cichetti di mare', '海鮮小點', '20.00')])],
 ['麵 Primi', _i([('Lasagna gamberi e rucola', '鮮蝦芝麻葉千層麵', '18.00'), ('Risotto capesante e radicchio', '扇貝紅菊苣燉飯', '18.00'), ('Pappardelle ragù bianco e funghi', '白醬肉末蘑菇寬麵', '18.00'), ('Gnocchi salmone e zucchine', '鮭魚櫛瓜麵疙瘩', '18.00')])],
 ['主菜 Secondi', _i([('Seppie in nero con polenta', '墨汁燉墨魚配玉米糕', '20.00'), ('Fegato alla veneziana', '威尼斯洋蔥炒肝', '22.00'), ("Fritto misto dell'Adriatico", '綜合炸海鮮', '22.00'),
   ('Pesce alla griglia', '烤魚（鯛魚、鱸魚、鰈魚或鮟鱇）', '22.00'), ('Ossobuco con piselli', '燉小牛膝配豌豆', '18.00'), ('Bollito della casa', '綜合燉雜肉（牛頭肉、牛肚、豬嘴）', '20.00'),
   ('Tagliata di filetto di manzo', '牛菲力切片', '28.00'), ('Grigliata di pesce (min. 2 persone)', '綜合烤海鮮（兩人起）', '45.00')])],
 ['配菜 Contorni', _i([('Verdure di stagione / Insalata mista / Patate fritte', '季節蔬菜／沙拉／薯條', '8.00')])],
]
DIAVOLO_NOTE = ['推薦文推「炸莫札瑞拉三明治」（mozzarella in carrozza，夾鯷魚或火腿），在小點櫃檯，價格看現場。']

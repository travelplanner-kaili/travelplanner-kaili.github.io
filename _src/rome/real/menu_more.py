# 2026-12-05 her rule: every eating place gets a translated menu. Read from each shop's Google Maps 菜單 tab (2026-12-05).
# Rows: [Italian, English, 中文, price]
MISCELE = [
 ['前菜 Antipasti', [
  ['Bruschetta al pomodoro (2 pz)', 'Toasted bread, fresh tomatoes', '番茄烤麵包（2 片）', '6.00'],
  ['Bruschetta pomodoro e bufala (2 pz)', 'With buffalo mozzarella', '番茄水牛起司烤麵包', '6.00'],
  ['Supplì classico romano', 'Rice ball, tomato & mozzarella', '羅馬炸飯球', '3.00'],
  ['Tortino crema di patate cacio e pepe e guanciale', 'Potato cream tart, cacio e pepe, guanciale', '馬鈴薯塔配起司胡椒、豬頰肉', '11.00'],
  ['Tagliere Miscele e Fuoco', 'Salami & cheese board', '冷肉起司拼盤', '22.00'],
  ['Burrata e speck', 'Burrata & speck', '布拉塔起司配煙燻火腿', '13.00'],
  ['Prosciutto crudo e melone', 'Cured ham & melon', '生火腿哈密瓜', '13.00'],
  ['Caprese', 'Buffalo mozzarella & tomato', '番茄水牛起司', '13.00'],
  ['Gamberi in tempura (4 pz)', 'Prawn tempura', '天婦羅炸蝦（4 隻）', '22.00'],
  ['Polpo croccante su crema di patate', 'Crispy octopus on potato cream', '脆章魚配馬鈴薯泥', '20.00'],
  ['Sautè di cozze', 'Sautéed mussels', '炒淡菜', '16.00']]],
 ['羅馬麵 Roman style', [
  ['Carbonara', 'Tonnarelli, egg, guanciale, pecorino', '培根蛋麵（羅馬原版）', '12.00'],
  ['Amatriciana', 'Guanciale, tomato, pecorino', '阿瑪翠斯番茄豬頰肉麵', '12.00'],
  ['Cacio e pepe', 'Black pepper & pecorino', '起司胡椒麵', '12.00'],
  ['Gricia', 'Guanciale, pepper, pecorino', '豬頰肉起司麵', '12.00'],
  ['Tonnarelli con polpette', 'With beef meatballs', '肉丸番茄麵', '15.00'],
  ['Gnocchi alla sorrentina', 'Potato gnocchi, tomato, mozzarella', '番茄起司馬鈴薯麵疙瘩', '13.00'],
  ['Melanzane alla parmigiana', 'Eggplant parmigiana', '焗烤茄子', '13.00']]],
 ['麵 Primi', [
  ['Fettuccine al tartufo', 'Truffle cream', '松露奶油寬麵', '18.00'],
  ['Lasagna al ragù', 'Meat lasagna', '肉醬千層麵', '14.00'],
  ['Ravioli burrata e speck', 'Ravioli, burrata, speck', '布拉塔火腿義大利餃', '16.00'],
  ['Ravioli ai 4 formaggi', 'Four-cheese ravioli', '四起司義大利餃', '14.00'],
  ['Fettuccine alla bolognese', 'Meat sauce', '波隆那肉醬寬麵', '14.00'],
  ['Paccheri con gamberi e pesto', 'Shrimp & pesto', '鮮蝦青醬大水管麵', '20.00'],
  ['Tonnarelli allo scoglio', 'Mixed seafood', '海鮮麵', '22.00'],
  ['Risotto alla pescatora', 'Seafood risotto', '海鮮燉飯（她推的蝦燉飯要現場另外問）', '20.00'],
  ['Zuppa di verdure', 'Vegetable soup', '蔬菜湯', '11.00']]],
 ['羅馬披薩 Pizza romana', [
  ['Margherita', 'Tomato, mozzarella', '瑪格麗特', '9.00'], ['Margherita DOC con bufala', 'With buffalo mozzarella', '水牛起司瑪格麗特', '12.00'],
  ['Funghi', 'Mushrooms', '蘑菇', '10.00'], ['Diavola', 'Spicy salami', '辣味臘腸', '13.00'],
  ['Capricciosa', 'Ham, mushrooms, olives, artichokes', '綜合（火腿、蘑菇、橄欖、朝鮮薊）', '14.00'],
  ['Amatriciana', 'Guanciale, onion, pecorino', '阿瑪翠斯', '12.00'], ['4 formaggi', 'Four cheeses', '四起司', '13.00'],
  ['Imperiale', 'Cherry tomato, cured ham, rocket', '生火腿芝麻葉', '16.00'], ['Calzone', 'Folded pizza (3 kinds)', '披薩餃（3 種）', '13.00']]],
 ['主菜 Secondi', [
  ['Saltimbocca alla romana', 'Veal, cured ham, sage', '羅馬式火腿鼠尾草小牛肉', '16.00'],
  ['Abbacchio al forno', 'Roast lamb', '烤羔羊', '21.00'], ['Polpette al sugo', 'Meatballs in sauce', '番茄燉肉丸', '16.00'],
  ['Bistecca alla griglia', 'Grilled steak', '烤牛排', '24.00'], ['Filetto al tartufo nero', 'Black-truffle fillet', '黑松露菲力', '34.00'],
  ['Fiorentina (min. 700 g)', 'T-bone, per 100 g', '佛羅倫斯丁骨牛排（每 100 克，至少 700 克）', '8.00'],
  ['Pollo alla romana', 'Chicken with tomato & peppers', '羅馬式甜椒燉雞', '15.00'],
  ['Frittura calamari e gamberi', 'Fried squid & shrimp', '炸魷魚和蝦', '22.00'],
  ['Orata / Spigola alla griglia', 'Grilled sea bream / sea bass', '烤鯛魚／鱸魚', '24.00']]],
 ['配菜、甜點 Contorni · Dolci', [
  ['Patate al forno / fritte', 'Roast potatoes / fries', '烤馬鈴薯／薯條', '6.00'], ['Cicoria ripassata', 'Sautéed chicory', '炒菊苣', '7.00'],
  ['Verdure grigliate', 'Grilled vegetables', '烤蔬菜', '8.00'],
  ['Tiramisù · Cheesecake · Panna cotta · Maritozzo · Cannolo', 'Desserts', '提拉米蘇、起司蛋糕、奶酪、鮮奶油麵包、西西里捲（每樣）', '7.00']]],
]
SORPASSO = [
 ['廚房 Dalla cucina', [
  ['Pane, olio nostro & pomodoro strofinato', 'Bread, house olive oil, rubbed tomato', '麵包配自家橄欖油和番茄', '4.00'],
  ['Parmigiana al forno di melanzane e zucchine con bufala', 'Baked eggplant & zucchini parmigiana (not fried)', '焗烤茄子櫛瓜（不油炸）配水牛起司', '12.00'],
  ['Tomino piemontese caldo', 'Warm Piedmont cheese, lardo, radicchio', '熱皮埃蒙特小起司配豬背脂、紅菊苣', '12.00'],
  ['Tagliere', 'Cured meats & cheese', '冷肉起司盤（他們的招牌，價格看現場）', '']]],
 ['麵 Primi', [
  ['Pasta e ceci con maltagliati', 'Pasta & chickpeas', '鷹嘴豆麵湯', '11.00'],
  ['Tortellini in brodo', 'Tortellini in beef broth', '牛肉清湯餃', '15.00'],
  ['Tagliolini al burro e alici del Cantabrico', 'Butter & Cantabrian anchovies', '奶油鯷魚細麵', '15.00'],
  ['Pappardelle con ragù', 'Ragù pappardelle', '肉醬寬麵', '14.00–15.00'],
  ['Orecchiette con broccolo, alici e pecorino', 'Broccoli, anchovy, pecorino', '綠花椰鯷魚貓耳朵麵', '14.00'],
  ['Spaghettoni con alici fresche', 'Fresh anchovies, datterini tomatoes', '新鮮鯷魚番茄粗麵', '18.00']]],
 ['主菜 Secondi', [
  ['Tartare di filetto di manzo scottata', 'Seared beef fillet tartare', '炙燒牛菲力韃靼', '14.00'],
  ['Pollo bio all\'ubriaca', 'Organic chicken in wine', '紅酒燉有機雞', '19.50'],
  ['Er Sor Kebbabb alla brace', 'Grilled house kebab', '炭烤招牌烤肉', '19.00'],
  ['Guancia di iberico con verdure', 'Iberian pork cheek, roast roots', '伊比利豬頰肉配烤根莖蔬菜', '23.00'],
  ['Filetto di manzo con patate', 'Beef fillet, potatoes, eggplant', '牛菲力配馬鈴薯、烤茄子', '26.00–27.00']]],
 ['沙拉 Insalate', [
  ['Insalata, avocado & pachino', 'Avocado, cherry tomato', '酪梨番茄沙拉', '11.00'],
  ['Insalata, pere, noci & gorgonzola', 'Pear, walnut, gorgonzola', '洋梨核桃藍紋起司沙拉', '13.00'],
  ['Insalata special', 'Tomato, chicken, avocado, parmesan, croutons', '特製沙拉（雞肉、酪梨）', '14.00']]],
 ['自家甜點 Dolci', [
  ['Il cannolo siciliano espresso', 'Freshly filled cannolo', '現填西西里捲', '4.50'],
  ['Il tiramifoglie', 'Tiramisù-style pastry, strawberries', '草莓千層提拉米蘇', '6.50'],
  ['Cheesecake con pere al Calvados', 'Pear & Calvados cheesecake', '蘋果白蘭地洋梨起司蛋糕', '7.50'],
  ['Croccante all\'amarena', 'Sour cherry, sheep ricotta crumble', '酸櫻桃羊奶瑞可塔酥', '7.00'],
  ['Granita di caffè con panna', 'Coffee granita, unsweetened cream', '咖啡冰沙加鮮奶油', '5.00'],
  ['Sorpassino', 'Coffee granita, rum, zabaione, cream', '招牌：咖啡冰沙、蘭姆酒、沙巴雍', '5.00']]],
]
NOTE = ['價格照 Google 地圖菜單（2026-12 查），菜色會隨季節換，以現場為準。']
SORPASSO_NOTE = ['照 Google 地圖菜單整理（2026-12 查）；這家菜單常換季，只列常見的幾道，以現場為準。']

POMPI = [
 ['提拉米蘇 Tiramisù（一盒）', [
  ['Classico', 'Classic', '原味（推薦）', '6.00'], ['Pistacchio', 'Pistachio', '開心果（推薦）', '6.00'], ['Fragola', 'Strawberry', '草莓', '6.00'],
  ['Nocciola', 'Hazelnut', '榛果', '6.00'], ['Banana e cioccolato', 'Banana & chocolate', '香蕉巧克力', '6.00'], ['Sale e caramello', 'Salted caramel', '鹽味焦糖', '6.00'],
  ['Senza glutine', 'Gluten & lactose free', '無麩質無乳糖', '6.00'], ['Cocco e ananas / Mango e pesca', 'Summer limited', '椰子鳳梨／芒果水蜜桃（夏季限定）', '6.00']]],
 ['糕點 Pasticceria', [
  ['Biscomisù', 'Tiramisù biscuit cup', '提拉米蘇餅乾杯', '4.50'], ['Cannolo siciliano', 'Sicilian cannolo', '西西里捲', '2.50'],
  ['Maritozzo con la panna', 'Cream bun', '羅馬鮮奶油麵包', '5.00'], ['Panna cotta', 'Panna cotta', '義式奶酪', '4.50'],
  ['Cornetto / farcito', 'Croissant / filled (pistachio, chocolate)', '可頌／夾餡可頌（開心果、巧克力）', '2.50 / 3.50'], ['Fetta di torta', 'Slice of cake', '蛋糕一片', '3.50']]],
 ['冰淇淋 Gelato', [['Coni e coppette', 'Cone or cup (S → XXL)', '甜筒或杯，最小份起', '3.50'], ['Frappè', 'Milkshake', '奶昔', '4.00'], ['Affogato', 'Gelato in espresso', '冰淇淋淋濃縮咖啡', '3.50']]],
 ['咖啡 Caffetteria', [
  ['Espresso', 'Espresso', '濃縮咖啡', '1.50'], ['Cappuccino', 'Cappuccino', '卡布奇諾', '2.50'], ['Caffè americano', 'Americano', '美式咖啡', '3.00'],
  ['Latte macchiato', 'Latte macchiato', '拿鐵瑪奇朵', '2.50'], ['Cioccolata calda con panna', 'Hot chocolate & cream', '熱巧克力加鮮奶油', '5.00'],
  ['Cold brew / Ice americano', 'Cold brew / iced americano', '冷萃／冰美式', '4.00 / 5.00'], ['Crema di caffè', 'Whipped iced coffee cream', '咖啡冰沙奶霜', '3.50']]],
 ['飲料 Bevande', [['Acqua 1/2 l', 'Water', '水', '1.50'], ['Soft drinks', 'Soft drinks', '汽水', '3.00'], ['Spremuta', 'Fresh orange juice', '現榨柳橙汁', '4.00']]],
]

BOCCIONE = [
 ['猶太傳統糕點（照 Google 地圖菜單；大多秤重或看現場價）', [
  ['Crostata ricotta e visciole', 'Ricotta & sour cherry tart', '招牌：瑞可塔起司酸櫻桃派', ''],
  ['Crostata ricotta e cioccolato', 'Ricotta & chocolate tart', '瑞可塔起司巧克力派', ''],
  ['Pizza (pizza ebraica)', 'Jewish "pizza": dense cake with dried fruit, nuts, candied fruit', '猶太「披薩」：果乾、堅果、蜜餞做的硬烤糕（常烤到焦黑，正常）', ''],
  ['Crostate semplici / alle mandorle', 'Jam tart / almond tart', '果醬塔／杏仁塔', ''],
  ['Amaretti', 'Almond cookies', '杏仁小餅', ''], ['Mostaccioli duri', 'Hard spiced cookies', '香料硬餅乾', ''],
  ['Bucotini alla cannella', 'Cinnamon ring cookies', '肉桂圈餅', ''], ['Deliziose', 'Almond-paste pastries', '杏仁膏小點', ''],
  ['Strudel', 'Strudel', '蘋果捲', ''], ['Ginetti', 'Lemon-scented biscuits', '檸檬香小餅乾（Google 標一個 €4.20、夾餡 €1.40）', '']]],
]
BOCCIONE_NOTE = ['Google 地圖菜單只有品名、幾乎沒有價格；店裡秤重或看現場標價。']

MERCATO = [
 ['手工麵攤 Pasta', [
  ['Tonnarello cacio e pepe', 'Black pepper, pecorino', '起司胡椒麵', '11.00'], ['Tonnarello alla gricia', 'Pepper, pecorino, guanciale', '豬頰肉起司麵', '11.00'],
  ['Mezza manica all\'amatriciana', 'Tomato, pecorino, guanciale', '阿瑪翠斯番茄豬頰肉麵', '11.00'], ['Mezza manica alla carbonara', 'Egg yolk, pecorino, guanciale', '培根蛋麵', '11.00'],
  ['Fusillone al pesto', 'Basil pesto', '青醬螺旋麵', '11.00'], ['Pappardella alla bolognese', 'Beef ragù', '肉醬寬麵', '12.00'],
  ['Tonnarello con datterino e stracciatella', 'Tomato, stracciatella, basil', '番茄奶油起司絲麵', '12.50'], ['Cavatelli con ragù bianco', 'White beef & pork ragù', '白醬肉末貝殼麵', '12.50']]],
 ['Trapizzino（三角披薩口袋）', [
  ['Pollo alla cacciatora', 'Hunter-style chicken', '獵人燉雞', '6.00'], ['Polpetta al sugo', 'Meatball in tomato', '番茄肉丸', '6.00'],
  ['Parmigiana di melanzane', 'Eggplant parmigiana', '焗烤茄子', '6.00'], ['Doppia panna', 'Double cream cheese', '雙倍奶油起司', '6.00'], ['Lingua in salsa verde', 'Tongue in green sauce', '牛舌配青醬', '6.00']]],
 ['炸物 A tutto fritto', [
  ['Supplizio', 'Mix of supplì', '綜合炸飯球（經典、番茄起司、起司胡椒、阿瑪翠斯、培根蛋、炸馬鈴薯球）', ''],
  ['Pollo', 'Double-breaded chicken, potatoes', '炸雞配馬鈴薯', '6.00'], ['Panino con pollo', 'Fried chicken sandwich', '炸雞三明治', '6.00'],
  ['Provola affumicata', 'Fried smoked provola', '炸煙燻起司', '7.00'], ['French fries / Chips', 'Fries / crisps', '薯條／洋芋片', '4.00 / 3.50'],
  ['Crocchetta di patate', 'Potato croquette', '炸馬鈴薯球', '2.00'], ['Pasta fritta cacio e pepe', 'Fried cacio e pepe bucatini', '炸起司胡椒麵塊', '2.00']]],
 ['開胃酒套餐 Aperitivo', [['L\'aperitivo degli artigiani', 'Appetizer + drink (premium drink +€3)', '小點＋一杯飲料（升級飲料加 €3）', '12.00']]],
]
MERCATO_NOTE = ['這裡是好幾個攤位的美食市集，Google 地圖菜單只列了部分攤位；價格 2026-12 查，現場為準。']

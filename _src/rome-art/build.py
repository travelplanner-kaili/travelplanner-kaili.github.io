import json, datetime, os, hashlib
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.system("python3 -I parse2.py rome_art.md > /dev/null")
t=open('template.html',encoding='utf-8').read()
t=t.replace('/*QA*/[]',open('qa2.json',encoding='utf-8').read())
t=t.replace('/*SPOTS*/{}',open('spots.json',encoding='utf-8').read())
built=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M')
t=t.replace('/*CONTENT*/',open('content.js',encoding='utf-8').read()+'\nconst BUILT = "'+built+'";')
t=t.replace('<script src="app.js"></script>','<script>\n'+open('../shared/offline.js',encoding='utf-8').read()+open('../shared/gps.js',encoding='utf-8').read()+open('app.js',encoding='utf-8').read().replace('/*OFFVER*/',hashlib.md5(open('../../rome/offline-map.json','rb').read()).hexdigest()[:8])+'</script>')
LF='../lucca/real/node_modules/leaflet/dist/'
t=t.replace('/*LEAFLET_CSS*/',open(LF+'leaflet.css',encoding='utf-8').read()).replace('/*LEAFLET_JS*/',open(LF+'leaflet.js',encoding='utf-8').read())  # 2026-12-10 景點對照地圖（setup.sh 會 npm install）
open('../../rome-art/index.html','w',encoding='utf-8').write(t)
open('../../rome-art/version.json','w').write(json.dumps({'built': datetime.datetime.now().isoformat(timespec='seconds')}))
import shutil; shutil.copy('rome_art.md','../../rome-art/rome_art.md')
print('built', built, len(t))

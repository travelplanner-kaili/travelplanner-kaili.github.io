#!/usr/bin/env python3
"""梵蒂岡博物館導覽：_src/vatican/vatican.html（在 claude.ai 預覽用的單一檔案）→ vatican/index.html
加上網頁 App 用的 manifest、圖示、service worker 註冊。照片已經用 base64 內嵌在頁面裡，所以離線也看得到。"""
import os, json, datetime
UPD=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=8)).strftime('%Y-%m-%d %H:%M')   # 台北時間
here=os.path.dirname(os.path.abspath(__file__)); repo=os.path.dirname(os.path.dirname(here))
s=open(os.path.join(here,'vatican.html'),encoding='utf-8').read()
s=s.replace('<title>梵蒂岡博物館 館內導覽</title>','<title>梵蒂岡博物館 館內導覽</title>\n<link rel="icon" href="favicon.png" type="image/png">\n<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<meta name="theme-color" content="#9B2C35">\n<script>window.MAP_UPDATED="'+UPD+'";</script>',1)
import json, datetime
UPDJS='''<style>.upd-bar{position:fixed;left:50%;top:calc(10px + env(safe-area-inset-top,0px));transform:translateX(-50%);z-index:3000;display:flex;align-items:center;gap:10px;max-width:min(94vw,520px);background:#222;color:#fff;padding:8px 10px 8px 14px;border-radius:999px;font:600 13.5px system-ui,sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.3)}
.upd-bar button{border:0;border-radius:999px;padding:5px 12px;font:700 13px system-ui,sans-serif;cursor:pointer;background:#9B2C35;color:#fff}.upd-bar .upd-x{background:transparent;color:#fff;padding:4px 6px}.upd-bar small{font-size:11.5px;font-weight:500;opacity:.85}
.upd-foot{text-align:center;font-size:12px;color:#888;margin:4px 0 18px}</style>
<script>
const MAP_UPDATED=window.MAP_UPDATED;
if(/[?&]v=/.test(location.search)) history.replaceState(null,"",location.pathname+location.hash);
(()=>{ if(location.protocol!=="https:") return; let shown=false;
  const check=()=>{ if(shown||document.hidden) return;
    fetch("version.json?t="+Date.now(),{cache:"no-store"}).then(r=>r.ok?r.json():null).then(v=>{
      if(!v||!v.updated||v.updated<=MAP_UPDATED||shown) return; shown=true;
      const bar=document.createElement("div"); bar.className="upd-bar"; bar.setAttribute("role","status");
      bar.innerHTML='<span>導覽有新版</span><button type="button" class="upd-go">更新</button><button type="button" class="upd-x" aria-label="先不要">×</button>';
      bar.querySelector(".upd-go").onclick=()=>location.replace(location.pathname+"?v="+encodeURIComponent(v.updated)+location.hash);
      bar.querySelector(".upd-x").onclick=()=>bar.remove(); document.body.append(bar);
    }).catch(()=>{}); };
  document.addEventListener("visibilitychange",check); setInterval(check,30*60*1000); setTimeout(check,5000);
})();
</script>
'''
s=s.replace('</body>',UPDJS+'</body>',1)
open(os.path.join(repo,'vatican','version.json'),'w').write(json.dumps({'updated':UPD}))
s=s.replace('</body>','<script>if("serviceWorker" in navigator && location.protocol==="https:") navigator.serviceWorker.register("sw.js").catch(()=>{});</script>\n</body>',1)
open(os.path.join(repo,'vatican','index.html'),'w',encoding='utf-8').write(s)
print('vatican/index.html written')

# 2026-12-12 她要：同時產生純文字版 vatican/vatican_guide.md（給 ChatGPT 讀），內容直接從剛建好的頁面資料讀
import subprocess
NP=next((d for d in ['/opt/node-tools/node_modules','/opt/npm-tools/node_modules'] if os.path.isdir(os.path.join(d,'playwright'))),None)
if NP: subprocess.run(['node',os.path.join(here,'make_md.js'),repo],env={**os.environ,'NODE_PATH':NP},check=True)
else: print('!! 找不到 playwright，vatican_guide.md 沒有更新')

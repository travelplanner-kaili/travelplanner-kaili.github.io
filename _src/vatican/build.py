#!/usr/bin/env python3
"""梵蒂岡博物館導覽：_src/vatican/vatican.html（在 claude.ai 預覽用的單一檔案）→ vatican/index.html
加上網頁 App 用的 manifest、圖示、service worker 註冊。照片已經用 base64 內嵌在頁面裡，所以離線也看得到。"""
import os
here=os.path.dirname(os.path.abspath(__file__)); repo=os.path.dirname(os.path.dirname(here))
s=open(os.path.join(here,'vatican.html'),encoding='utf-8').read()
s=s.replace('<title>梵蒂岡博物館 館內導覽</title>','<title>梵蒂岡博物館 館內導覽</title>\n<link rel="icon" href="favicon.png" type="image/png">\n<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<meta name="theme-color" content="#9B2C35">',1)
s=s.replace('</body>','<script>if("serviceWorker" in navigator && location.protocol==="https:") navigator.serviceWorker.register("sw.js").catch(()=>{});</script>\n</body>',1)
open(os.path.join(repo,'vatican','index.html'),'w',encoding='utf-8').write(s)
print('vatican/index.html written')

/* 有網路拿最新的，沒網路用存下來的那份 */
const C="forum-v2";
self.addEventListener("install",e=>e.waitUntil(caches.open(C).then(c=>c.addAll(["./","./manifest.webmanifest","./icon-192.png","./icon-512.png"])).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith("forum-")&&n!==C).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener("fetch",e=>{const r=e.request;if(r.method!=="GET"||new URL(r.url).origin!==location.origin||/version\.json$/.test(new URL(r.url).pathname))return;
 e.respondWith(fetch(r,{cache:"no-cache"}).then(a=>{if(a.ok){const b=a.clone();caches.open(C).then(c=>c.put(r.url.split("?")[0],b))}return a}).catch(()=>caches.match(r,{ignoreSearch:true}).then(a=>a||caches.match("./"))))});

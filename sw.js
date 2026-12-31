// offline: the page and fonts at install, the posters of the bank quietly afterwards (the page sends their names)
const SHELL='shell-0a1b6593',ART='posters-1';
const FILES=["./", "index.html", "manifest.webmanifest", "episodes.json", "links.json", "ideas.json", "debates.json", "links.js", "paintings.js", "icons/icon-192.png", "fonts/bellefair-hebrew-400-normal.woff2", "fonts/bellefair-latin-400-normal.woff2", "fonts/frank-ruhl-libre-hebrew-900-normal.woff2", "fonts/frank-ruhl-libre-latin-900-normal.woff2", "fonts/heebo-hebrew-400-normal.woff2", "fonts/heebo-hebrew-500-normal.woff2", "fonts/heebo-hebrew-600-normal.woff2", "fonts/heebo-hebrew-700-normal.woff2", "fonts/heebo-latin-400-normal.woff2", "fonts/heebo-latin-500-normal.woff2", "fonts/heebo-latin-600-normal.woff2", "fonts/heebo-latin-700-normal.woff2", "fonts/karantina-hebrew-700-normal.woff2", "fonts/karantina-latin-700-normal.woff2", "fonts/suez-one-hebrew-400-normal.woff2", "fonts/suez-one-latin-400-normal.woff2"];
addEventListener('install',e=>e.waitUntil(caches.open(SHELL).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n!==SHELL&&n!==ART).map(n=>caches.delete(n)))).then(()=>clients.claim())));
addEventListener('message',e=>{const l=e.data?.posters;if(Array.isArray(l))e.waitUntil((async()=>{const c=await caches.open(ART);for(const p of l)if(/^art\/[\w-]+\.webp$/.test(p)&&!await c.match(p))try{await c.add(p)}catch{return}})())});
const fresh=(r,ms)=>new Promise((ok,no)=>{setTimeout(no,ms);fetch(r).then(ok,no)});
addEventListener('fetch',e=>{
  const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
  if(u.pathname.includes('/art/')||u.pathname.includes('/fonts/')||u.pathname.includes('/icons/'))return e.respondWith((async()=>{const hit=await caches.match(e.request);if(hit)return hit;const r=await fetch(e.request);if(r.ok)(await caches.open(u.pathname.includes('/art/')?ART:SHELL)).put(e.request,r.clone());return r})());
  // the page and the bank: newest when there is a connection, the last copy when there is not
  e.respondWith((async()=>{const key=e.request.mode==='navigate'?'./':e.request;try{const r=await fresh(e.request,4000);if(r.ok)(await caches.open(SHELL)).put(key,r.clone());return r}catch{return await caches.match(key,{ignoreSearch:true})||fetch(e.request)}})());
});

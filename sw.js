// tiene la mappa sul telefono: funziona anche senza rete
const V='piste-b56c51ee3f',F=["./", "bosco.png", "c/bosco.png", "c/dati.json", "c/luoghi.json", "c/piste.jpg", "c/quote.json", "c/terreno.jpg", "dati.json", "icona-180.png", "icona-192.png", "icona-512.png", "index.html", "lib/barlow-latin-400-normal.woff2", "lib/barlow-latin-500-normal.woff2", "lib/barlow-latin-600-normal.woff2", "lib/barlow-semi-condensed-latin-500-normal.woff2", "lib/barlow-semi-condensed-latin-600-normal.woff2", "lib/barlow-semi-condensed-latin-700-normal.woff2", "lib/lines/Line2.js", "lib/lines/LineGeometry.js", "lib/lines/LineMaterial.js", "lib/lines/LineSegments2.js", "lib/lines/LineSegmentsGeometry.js", "lib/three.js", "luoghi.json", "manifest.webmanifest", "piste.jpg", "quote.json", "terreno.jpg"];
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('piste-')&&x!=V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{if(e.request.method!='GET')return;const u=new URL(e.request.url);
 // stato di piste e impianti: prima la rete, poi l'ultimo salvato
 if(u.pathname.endsWith('/stato.json')){const k=u.origin+u.pathname;e.respondWith(fetch(e.request).then(r=>{if(r.ok){const c=r.clone();caches.open('stato').then(x=>x.put(k,c))}return r}).catch(()=>caches.match(k).then(r=>r||Response.error())));return}
 if(u.origin!=location.origin)return;
 e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});

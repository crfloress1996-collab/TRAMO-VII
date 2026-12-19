// Reporte diario Tramo VII — funciona sin señal (guarda la app en la tablet)
const C='rd-t7-v1';
const ARCH=['./','index.html','manifest.json','logo_cvp.png','logo_casa.png','icon-192.png','icon-512.png','vendor/jspdf.umd.min.js','vendor/jspdf.plugin.autotable.min.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(ARCH)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin)return;
  if(!u.pathname.includes('/reporte/'))return; // el tablero (../index.html) siempre va a la red
  // primero la red (para recibir actualizaciones); si no hay señal, lo guardado
  e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request,{ignoreSearch:true})));
});

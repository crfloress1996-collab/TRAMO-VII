"""Parche 05/12 — Mapa, «Frentes de hoy»:
1) los carteles de los frentes (Base, Cunetas, Micropavimento…) van por encima de los símbolos de acopios,
   canteras y equipos (antes quedaban tapados);
2) los carteles de los frentes ya no se ocultan cuando se cruzan con otro cartel (el de Alcantarillas va
   debajo de la vía para no taparse con el de Base);
3) se agrega el frente de Alcantarillas: marca las estructuras trabajadas en el último día con parte
   (del cuadro de la semana del F-11) y el cartel va sobre la primera de ellas.
Se aplica sobre tablero.html (funciones frHoy y drawV del mapa)."""
from pathlib import Path

MARCA = '/*fh-v1*/'
ALC = (
    "{const fa=(EST.frentes||[]).find(x=>x.id==='alcantarillas'),G=(fa&&fa.prod&&fa.prod.grid&&fa.prod.grid.filas)||[],KM={};"
    "(fa&&fa.oa_lista||[]).forEach(q=>{if(q.km!=null)KM[q.cod]=q.km});"
    "let k=null;G.forEach(r=>Object.keys(r.dias||{}).forEach(d=>{if(!k||d>k)k=d}));"
    "if(k&&!(co&&days(D(k),co)>4)){const S=G.filter(r=>r.dias&&r.dias[k]&&KM[r.est]!=null);"
    "if(S.length){const ks=S.map(r=>KM[r.est]);"
    "o.push({id:'alcantarillas',act:'alc',nom:'Alcantarillas',c:MACT.alc[1],f:k,a:Math.min(...ks),b:Math.max(...ks),lk:ks[0],"
    "rs:ks.map(x=>[x-35,x+35]),txt:S.map(r=>r.est+' · '+r.dias[k].map(z=>z.el+(z.ok?' vaciado':' en proceso')).join(', '))})}}}"
)
CSS = '<style>' + MARCA + '.mp-fr-b span{transform:translate(-50%,45%)!important}</style>'
REEMPLAZOS = [
    ("rs,txt:x[k]})});return o}", "rs,txt:x[k]})});" + MARCA + ALC + "return o}"),
    ("LY.addLayer(L.marker(kLL((h.a+h.b)/2),{icon:L.divIcon({className:'mp-fr',",
     "LY.addLayer(L.marker(kLL(h.lk!=null?h.lk:(h.a+h.b)/2),{zIndexOffset:20000,icon:L.divIcon({className:h.id==='alcantarillas'?'mp-fr mp-fr-b':'mp-fr',"),
    ("['.mp-fr span',1,0],", ""),   # los carteles de frentes ya no se ocultan al cruzarse con otro cartel
]


def patch_html(h):
    if MARCA in h:
        return h
    if any(a not in h for a, _ in REEMPLAZOS):
        return h          # el mapa cambió: no se toca
    for a, b in REEMPLAZOS:
        h = h.replace(a, b, 1)
    return h.replace('</body>', CSS + '</body>', 1) if '</body>' in h else h + CSS


def aplicar(motor):
    f = Path(motor) / 'tablero.html'
    if not f.exists():
        return []
    a = f.read_text(encoding='utf8')
    b = patch_html(a)
    if b == a:
        return []
    f.write_text(b, encoding='utf8')
    return ['tablero.html (frentes de hoy: carteles arriba y alcantarillas)']

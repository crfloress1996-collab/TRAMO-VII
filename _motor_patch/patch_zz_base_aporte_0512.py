"""Parche 05/12 — Mapa, capa Base: muestra el material APORTADO que todavía no está terminado (aporte colocado menos
terminado/refine, del cuadro de la semana del CF de base) con línea de puntos marrón y un cartel «Aportado · N m».
Al tocarlo sale de qué km a qué km y la longitud (pedido de Crhistian: ver hasta dónde está aportado y cuántos metros).
Se aplica sobre tablero.html (drawV del mapa)."""
from pathlib import Path

MARCA = '/*ba-ap-v1*/'
JS = (MARCA +
      "{const fb=EST.frentes.find(x=>x.id==='base'),FS=(fb&&fb.mapa_sem&&fb.mapa_sem.filas)||[],"
      "g=n=>((FS.find(r=>String(r.capa||'').startsWith(n))||{}).tramos)||[],"
      "U=iv=>{const s=iv.map(t=>[Math.min(t[0],t[1]),Math.max(t[0],t[1])]).sort((x,y)=>x[0]-y[0]),o=[];"
      "s.forEach(([a,b])=>{if(o.length&&a<=o[o.length-1][1]+5)o[o.length-1][1]=Math.max(o[o.length-1][1],b);else o.push([a,b])});return o};"
      "const T=U(g('Terminado')),A=U(g('Aporte'));"
      "A.forEach(([a,b])=>gaps(a,b,T).forEach(([x,y])=>{const L0=Math.round(y-x),"
      "pop='<b>Base · aportado, falta terminar</b>km '+km(x)+' → '+km(y)+prow('Longitud',fmt(L0)+' m');"
      "seg('base',x,y,'lado','#92400E',pop,0);"
      "LY.addLayer(L.marker(kLL((x+y)/2),{icon:L.divIcon({className:'mp-cyr',html:'<span style=\"--c:#FDE68A\">Aportado · '+fmt(L0)+' m</span>',iconSize:null}),zIndexOffset:450}).bindPopup('<div class=\"mp-pop\">'+pop+'</div>'));"
      "B.push(x,y)}))}"
)
REEMPLAZOS = [
    ("if(MSEL.has('base'))drawCapa('base',capa('Base'),'base',null,B,R);",
     "if(MSEL.has('base')){drawCapa('base',capa('Base'),'base',null,B,R);" + JS + "}"),
]
# por si el parche del cartel de corte y reemplazo no está: estilo del cartel chico
CSS = ('<style>' + MARCA + '.mp-cyr{width:0!important;height:0!important}'
       '.mp-cyr span{position:absolute;left:0;top:0;transform:translate(-50%,-50%);white-space:nowrap;background:var(--c);'
       'color:#111621;font:700 9.5px/1.2 var(--f-body,sans-serif);padding:1px 6px;border-radius:9px;border:1.5px solid #111621;'
       'box-shadow:0 1px 3px rgba(0,0,0,.45);cursor:pointer}</style>')


def patch_html(h):
    if MARCA in h:
        return h
    if any(a not in h for a, _ in REEMPLAZOS):
        return h          # el mapa cambió: no se toca
    for a, b in REEMPLAZOS:
        h = h.replace(a, b, 1)
    if '/*cyr-v1*/' not in h:
        h = h.rstrip() + '\n' + CSS + '\n'
    return h


def aplicar(motor):
    f = Path(motor) / 'tablero.html'
    if not f.exists():
        return []
    a = f.read_text(encoding='utf8')
    b = patch_html(a)
    if b == a:
        return []
    f.write_text(b, encoding='utf8')
    return ['tablero.html (base: tramo aportado sin terminar)']

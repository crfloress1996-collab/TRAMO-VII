"""Parche 05/12 — Mapa, cartel de «Corte y reemplazo 18 cm» (Chilques y zona urbana de Puquio): solo dice «Corte y reemplazo · longitud»
(el volumen sale al tocarlo), letra más pequeña y el cartel se corre al costado de la vía para no tapar el trazo ni las progresivas (pedido de Crhistian).
Se aplica sobre tablero.html (dibujo del corte en drawV y el acomodo de carteles mpDc)."""
from pathlib import Path

MARCA = '/*cyr-v1*/'
CSS = ('<style>' + MARCA + '.mp-cyr{width:0!important;height:0!important}'
       '.mp-cyr span{position:absolute;left:0;top:0;transform:translate(-50%,-50%);white-space:nowrap;background:var(--c);'
       'color:#111621;font:700 9.5px/1.2 var(--f-body,sans-serif);padding:1px 6px;border-radius:9px;border:1.5px solid #111621;'
       'box-shadow:0 1px 3px rgba(0,0,0,.45);cursor:pointer}</style>')
REEMPLAZOS = [
    ("{icon:L.divIcon({className:'mp-vl',html:'<span style=\"--c:#FECDD3\">Corte y reemplazo 18 cm · '+fmt(L0)+' m · '+fmt(z.cor)+' m³</span>'",
     "{icon:L.divIcon({className:'mp-cyr',html:'<span style=\"--c:#FECDD3\">Corte y reemplazo · '+fmt(L0)+' m</span>'"),
    ("['.mp-vl span',1,0],", "['.mp-vl span',1,0],['.mp-cyr span',0,2],"),
]


def patch_html(h):
    if MARCA in h:
        return h
    if any(a not in h for a, _ in REEMPLAZOS):
        return h          # el mapa cambió: no se toca
    for a, b in REEMPLAZOS:
        h = h.replace(a, b, 1)
    return h.rstrip() + '\n' + CSS + '\n'


def aplicar(motor):
    f = Path(motor) / 'tablero.html'
    if not f.exists():
        return []
    a = f.read_text(encoding='utf8')
    b = patch_html(a)
    if b == a:
        return []
    f.write_text(b, encoding='utf8')
    return ['tablero.html (cartel de corte y reemplazo más chico y al costado)']

"""Parche 06/12 — Materiales críticos sin «por pedir / ya pedido / pedido» (pedido de Crhistian: él solicita así).
Las llegadas de la semana se ven todas iguales, sin leyenda; textos «pedido/pedir» → «llegadas/solicitar».
Se aplica sobre tablero.html."""
from pathlib import Path

MARCA = '/*sin-ped-v1*/'
REEMPLAZOS = [
    ("lg.innerHTML='<span><i class=\"p\"></i>por pedir</span><span><i class=\"q\"></i>ya pedido</span>';b2.append(lg);", MARCA),
    ("add(Q,'q');add(P,'p');", "add(Q,'q');add(P,'q');"),
    ("'Stock, consumo y pedido'", "'Stock, consumo y llegadas'"),
    ("'Copiar pedido'", "'Copiar solicitud'"),
    ("'Pedido de materiales críticos · Tramo VII'", "'Solicitud de materiales críticos · Tramo VII'"),
    ("'Sin pedidos para esta semana.'", "'Sin llegadas esta semana.'"),
    ("row('Ya pedido',", "row('Llegadas',"),
    ("'Pedido para la semana'", "'Llegadas para la semana'"),
    ("'no hace falta pedir'", "'no hace falta'"),
    ("'pedir ya':'pedir antes del '", "'solicitar ya':'solicitar antes del '"),
    ("x.frente||x.nombre,'pedir '+(p.env?", "x.frente||x.nombre,'solicitar '+(p.env?"),
]


def patch_html(h):
    if MARCA in h or REEMPLAZOS[0][0] not in h:
        return h
    for a, b in REEMPLAZOS:
        h = h.replace(a, b)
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
    return ['tablero.html (materiales: sin «por pedir / ya pedido»)']

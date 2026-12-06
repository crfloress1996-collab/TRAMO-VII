"""Parche 06/12 — Producción del día: cuando un frente no tiene parte ese día ya no dice «Sin parte / No hay parte de
este día en el Excel del frente», sino «Frente no activo» (pedido de Crhistian). Se aplica sobre tablero.html."""
from pathlib import Path

MARCA = '/*no-act-v1*/'
REEMPLAZOS = [
    ("(dt.getDay()===0?'Domingo · sin parte':'Sin parte')", "(dt.getDay()===0?'Domingo · no activo':'Frente no activo')"),
    ("'No hay parte de este día en el Excel del frente.'", "'Sin trabajos en este día.'" + MARCA),
    ("c4.append(el('small',null,'Sin parte'))", "c4.append(el('small',null,'Frente no activo'))"),
    ("Domingo y días sin parte no cuentan como incumplimiento.", "Domingo y días con el frente no activo no cuentan como incumplimiento."),
]


def patch_html(h):
    if MARCA in h:
        return h
    if REEMPLAZOS[1][0] not in h:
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
    return ['tablero.html (producción del día: «Frente no activo»)']

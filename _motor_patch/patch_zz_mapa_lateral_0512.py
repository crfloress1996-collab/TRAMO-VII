"""Parche 05/12 (v2) — Mapa en «Pantalla completa»: los botones «Ver», «Fondo / Ir al km» y la leyenda van en una
columna a la izquierda y el mapa ocupa todo el alto de la pantalla. La vista normal del mapa queda como antes
(Crhistian, 05/12: «estaba bien así, solo quería las leyendas al costado en pantalla completa»).
Agrega un bloque <style> al final de tablero.html y quita el de la v1 (que cambiaba también la vista normal)."""
import re
from pathlib import Path

MARCA = '/*mp-lat-v2*/'
CSS = MARCA + """
@media (min-width:900px){
.mp-card.mp-full{display:grid!important;grid-template-columns:300px minmax(0,1fr);grid-template-rows:auto auto auto 1fr;height:100vh;overflow:hidden;align-items:start}
.mp-card.mp-full>.mp-bar:nth-of-type(2){grid-column:1;grid-row:1;border-bottom:1px solid var(--line2)}
.mp-card.mp-full>.mp-bar:nth-of-type(3){grid-column:1;grid-row:2;border-bottom:1px solid var(--line2)}
.mp-card.mp-full>.mp-note{grid-column:1;grid-row:3}
.mp-card.mp-full>.mp-leg{grid-column:1;grid-row:4;align-self:stretch;flex-direction:column;flex-wrap:nowrap;gap:7px;border-top:0;padding:12px 16px;overflow:auto}
.mp-card.mp-full>#mp-map{grid-column:2;grid-row:1/5;align-self:stretch;height:100vh!important;min-height:0!important;border-left:1px solid var(--line2)}
.mp-card.mp-full .mp-bar .mp-go{margin-left:0;width:100%;flex-wrap:wrap}
.mp-card.mp-full .mp-bar .mp-go input{flex:1 1 120px;width:auto;min-width:0}
}"""


def patch_html(h):
    if MARCA in h:
        return h
    h = re.sub(r'\n?<style>/\*mp-lat-v1\*/.*?</style>\n?', '\n', h, flags=re.S)
    return h.rstrip() + '\n<style>' + CSS + '</style>\n'


def aplicar(motor):
    f = Path(motor) / 'tablero.html'
    if not f.exists():
        return []
    a = f.read_text(encoding='utf8')
    b = patch_html(a)
    if b == a:
        return []
    f.write_text(b, encoding='utf8')
    return ['tablero.html (mapa: columna lateral solo en pantalla completa)']

"""Parche 05/12 — Mapa: en pantallas anchas (≥ 1000 px) los botones «Ver», «Fondo / Ir al km» y la leyenda pasan a una
columna a la izquierda y el mapa ocupa el resto, con más altura (pedido de Crhistian: el tramo es largo y vertical).
En «Pantalla completa» el mapa toma todo el alto de la pantalla. En celular queda como antes (todo arriba).
Solo agrega un bloque <style> al final de tablero.html (va después de los estilos del mapa, así que manda)."""
from pathlib import Path

MARCA = '/*mp-lat-v1*/'
CSS = MARCA + """
@media (min-width:1000px){
.mp-card{display:grid!important;grid-template-columns:300px minmax(0,1fr);grid-template-rows:auto auto auto auto 1fr auto auto;align-items:start}
.mp-card>.card-h{grid-column:1/-1;grid-row:1}
.mp-card>.mp-bar:nth-of-type(2){grid-column:1;grid-row:2}
.mp-card>.mp-bar:nth-of-type(3){grid-column:1;grid-row:3}
.mp-card>.mp-note{grid-column:1;grid-row:4}
.mp-card>.mp-leg{grid-column:1;grid-row:5;align-self:stretch;flex-direction:column;flex-wrap:nowrap;gap:7px;border-top:0;padding:12px 16px}
.mp-card>#mp-map{grid-column:2;grid-row:2/6;align-self:stretch;height:calc(100vh - 150px)!important;min-height:620px!important;border-left:1px solid var(--line2)}
.mp-card>.mp-int{grid-column:1/-1;grid-row:6}
.mp-card>.mp-list{grid-column:1/-1;grid-row:7}
.mp-card>.mp-bar{border-bottom:1px solid var(--line2)}
.mp-card .mp-bar .mp-go{margin-left:0;width:100%;flex-wrap:wrap}
.mp-card .mp-bar .mp-go input{flex:1 1 120px;width:auto;min-width:0}
.mp-card.mp-full{display:grid!important;grid-template-rows:auto auto auto 1fr;height:100vh;overflow:auto}
.mp-card.mp-full>.mp-bar:nth-of-type(2){grid-row:1}
.mp-card.mp-full>.mp-bar:nth-of-type(3){grid-row:2}
.mp-card.mp-full>.mp-note{grid-row:3}
.mp-card.mp-full>.mp-leg{grid-row:4}
.mp-card.mp-full>#mp-map{grid-row:1/5;height:100vh!important;min-height:0!important}
}"""


def patch_html(h):
    if MARCA in h:
        return h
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
    return ['tablero.html (mapa con columna lateral)']

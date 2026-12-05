"""Parche 05/12 (v2) — Mapa en «Pantalla completa»: la columna de la izquierda (Ver, Fondo, leyenda) se puede ocultar
y volver a mostrar con un botón sobre el mapa («◀ Ocultar menú» / «☰ Menú»).
v2 (pedido de Crhistian: «que no se achique»): el mapa ocupa SIEMPRE toda la pantalla y el menú se abre ENCIMA del
mapa, como un panel; al mostrarlo u ocultarlo el mapa no cambia de tamaño ni se mueve.
Solo aplica a la pantalla completa del mapa en pantallas de 900 px o más. Quita el bloque de la v1."""
import re
from pathlib import Path

MARCA = '/*mp-menu-v2*/'
BLOQUE = """<style>/*mp-menu-v2*/
.mp-tg{display:none}
@media (min-width:900px){
.mp-card.mp-full>#mp-map{grid-column:1/3!important;grid-row:1/5!important;border-left:0!important;position:relative;z-index:0}
.mp-card.mp-full>.mp-bar,.mp-card.mp-full>.mp-note,.mp-card.mp-full>.mp-leg{position:relative;z-index:2;background:var(--panel,#fff)}
.mp-card.mp-full>.mp-leg{box-shadow:2px 0 0 var(--line2,#ddd)}
.mp-card.mp-full>.mp-bar,.mp-card.mp-full>.mp-note{box-shadow:2px 0 0 var(--line2,#ddd)}
.mp-card.mp-full:not(.mp-sideoff) #mp-map .leaflet-top.leaflet-left{left:300px}
.mp-card.mp-full>.mp-tg{display:inline-flex;align-items:center;gap:6px;position:absolute;top:92px;left:310px;z-index:3;font:inherit;font-size:13px;font-weight:700;padding:7px 12px;min-height:34px;border-radius:8px;border:1px solid rgba(0,0,0,.25);background:#fff;color:var(--navy,#1F3864);box-shadow:0 1px 5px rgba(0,0,0,.35);cursor:pointer}
.mp-card.mp-full.mp-sideoff>.mp-bar,.mp-card.mp-full.mp-sideoff>.mp-note,.mp-card.mp-full.mp-sideoff>.mp-leg{display:none!important}
.mp-card.mp-full.mp-sideoff>.mp-tg{left:10px}
}
@media print{.mp-tg{display:none!important}}
</style>
<script>/*mp-menu-v2*/(function(){
  let off=false;try{off=localStorage.getItem('mpSideOff')==='1'}catch(e){}
  const lbl=b=>{b.textContent=off?'☰ Menú':'◀ Ocultar menú';b.title=off?'Mostrar los botones y la leyenda':'Ocultar los botones y la leyenda'};
  const fix=()=>{document.querySelectorAll('.mp-card').forEach(c=>{
    let b=c.querySelector(':scope>.mp-tg');
    if(!b){b=document.createElement('button');b.type='button';b.className='mp-tg';
      b.onclick=()=>{off=!off;try{localStorage.setItem('mpSideOff',off?'1':'0')}catch(e){}
        document.querySelectorAll('.mp-card').forEach(x=>x.classList.toggle('mp-sideoff',off));document.querySelectorAll('.mp-tg').forEach(lbl)};
      c.append(b)}
    lbl(b);if(c.classList.contains('mp-sideoff')!==off)c.classList.toggle('mp-sideoff',off)})};
  new MutationObserver(()=>{if(document.querySelector('.mp-card:not(:has(>.mp-tg))'))fix()}).observe(document.body,{childList:true,subtree:true});
  fix();
})();</script>
"""


def patch_html(h):
    if MARCA in h:
        return h
    h = re.sub(r'\n?<style>/\*mp-menu-v1\*/.*?</style>\n?<script>/\*mp-menu-v1\*/.*?</script>\n?', '\n', h, flags=re.S)
    return h.rstrip() + '\n' + BLOQUE


def aplicar(motor):
    f = Path(motor) / 'tablero.html'
    if not f.exists():
        return []
    a = f.read_text(encoding='utf8')
    b = patch_html(a)
    if b == a:
        return []
    f.write_text(b, encoding='utf8')
    return ['tablero.html (mapa: menú lateral encima del mapa)']

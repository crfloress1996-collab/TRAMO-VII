"""Parche 05/12 — Mapa en «Pantalla completa»: la columna de la izquierda (Ver, Fondo, leyenda) se puede ocultar
y volver a mostrar con un botón sobre el mapa («◀ Ocultar menú» / «☰ Menú»). Con el menú oculto el mapa ocupa todo
el ancho. Solo aplica a la pantalla completa del mapa en pantallas de 900 px o más (la columna lateral de mp-lat-v2).
Agrega un bloque <style> + <script> al final de tablero.html."""
from pathlib import Path

MARCA = '/*mp-menu-v1*/'
BLOQUE = """<style>/*mp-menu-v1*/
.mp-tg{display:none}
@media (min-width:900px){
.mp-card.mp-full>.mp-tg{display:inline-flex;align-items:center;gap:6px;position:absolute;top:92px;left:310px;z-index:1200;font:inherit;font-size:13px;font-weight:700;padding:7px 12px;min-height:34px;border-radius:8px;border:1px solid rgba(0,0,0,.25);background:#fff;color:var(--navy,#1F3864);box-shadow:0 1px 5px rgba(0,0,0,.35);cursor:pointer}
.mp-card.mp-full.mp-sideoff{grid-template-columns:0 minmax(0,1fr)!important}
.mp-card.mp-full.mp-sideoff>.mp-bar,.mp-card.mp-full.mp-sideoff>.mp-note,.mp-card.mp-full.mp-sideoff>.mp-leg{display:none!important}
.mp-card.mp-full.mp-sideoff>#mp-map{grid-column:1/3!important;border-left:0!important}
.mp-card.mp-full.mp-sideoff>.mp-tg{left:10px}
}
@media print{.mp-tg{display:none!important}}
</style>
<script>/*mp-menu-v1*/(function(){
  let off=false;try{off=localStorage.getItem('mpSideOff')==='1'}catch(e){}
  const lbl=b=>{b.textContent=off?'☰ Menú':'◀ Ocultar menú';b.title=off?'Mostrar los botones y la leyenda':'Ocultar los botones y la leyenda: el mapa usa todo el ancho'};
  const fix=()=>{document.querySelectorAll('.mp-card').forEach(c=>{
    let b=c.querySelector(':scope>.mp-tg');
    if(!b){b=document.createElement('button');b.type='button';b.className='mp-tg';
      b.onclick=()=>{off=!off;try{localStorage.setItem('mpSideOff',off?'1':'0')}catch(e){}
        document.querySelectorAll('.mp-card').forEach(x=>x.classList.toggle('mp-sideoff',off));
        document.querySelectorAll('.mp-tg').forEach(lbl);setTimeout(()=>window.dispatchEvent(new Event('resize')),60)};
      c.append(b)}
    lbl(b);if(c.classList.contains('mp-sideoff')!==off)c.classList.toggle('mp-sideoff',off)})};
  new MutationObserver(()=>{if(document.querySelector('.mp-card:not(:has(>.mp-tg))'))fix()}).observe(document.body,{childList:true,subtree:true});
  fix();
})();</script>
"""


def patch_html(h):
    if MARCA in h:
        return h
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
    return ['tablero.html (mapa: menú lateral desplegable)']

"""Parche 05/12 — Botón «Pantalla completa» para todo el tablero (para exponer). Va en el membrete, debajo de la línea
«Semana · Datos al…». Usa la pantalla completa del navegador (como F11): se sale con el mismo botón o con Esc.
Si el navegador no la permite (por ejemplo dentro de otra página), muestra «Presiona F11»."""
from pathlib import Path

MARCA = '/*fs-v1*/'
BLOQUE = """<style>/*fs-v1*/
.fs-btn{margin-top:8px;font:inherit;font-size:13px;font-weight:600;padding:6px 12px;min-height:32px;border-radius:999px;border:1px solid var(--line);background:var(--panel);color:var(--navy);cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.fs-btn:hover{border-color:var(--navy)}
.fs-btn.on{background:var(--navy);border-color:var(--navy);color:#fff}
.fs-tip{margin-left:10px;font-size:12px;color:var(--muted)}
:fullscreen{overflow:auto;background:var(--bg)}
@media print{.fs-btn,.fs-tip{display:none}}
</style>
<script>/*fs-v1*/(function(){
  const host=document.querySelector('header.mast .mast-c');
  if(!host||document.getElementById('fs-btn'))return;
  const b=document.createElement('button');b.id='fs-btn';b.type='button';b.className='fs-btn';
  const tip=document.createElement('span');tip.className='fs-tip';tip.hidden=true;
  const D=document,E=D.documentElement;
  const isFs=()=>!!(D.fullscreenElement||D.webkitFullscreenElement);
  const upd=()=>{const on=isFs();b.textContent=on?'✕ Salir de pantalla completa':'⤢ Pantalla completa';b.classList.toggle('on',on);b.title=on?'También se sale con Esc':'Para exponer: todo el tablero en pantalla completa'};
  const aviso=()=>{tip.hidden=false;tip.textContent='Presiona F11 en el teclado para pantalla completa';setTimeout(()=>{tip.hidden=true},6000)};
  b.onclick=async()=>{try{
      if(isFs()){await (D.exitFullscreen||D.webkitExitFullscreen).call(D)}
      else{const f=E.requestFullscreen||E.webkitRequestFullscreen;if(!f||D.fullscreenEnabled===false){aviso();return}await f.call(E)}
    }catch(e){aviso()}};
  D.addEventListener('fullscreenchange',upd);D.addEventListener('webkitfullscreenchange',upd);
  const w=document.createElement('div');w.append(b,tip);host.append(w);upd();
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
    return ['tablero.html (botón pantalla completa)']

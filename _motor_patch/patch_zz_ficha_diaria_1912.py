"""Parche 19/12 — Botón «Ficha diaria» en el tablero: abre la app de reporte diario de producción
(reporte/), que arma un PDF con una ficha por frente (avance, equipos, personal, materiales,
restricciones, plan y fotos) para enviarlo a la ingeniera al final de la jornada.
Se aplica sobre tablero.html (se agrega al final, no toca el resto)."""
from pathlib import Path

MARCA = '/*ficha-dia-v1*/'
BLOQUE = r"""<style>/*ficha-dia-v1*/
#fd-btn{position:fixed;right:18px;bottom:70px;z-index:1200;border:0;border-radius:999px;padding:11px 18px;font:600 14px/1 inherit;font-family:inherit;background:#C55A11;color:#fff;box-shadow:0 4px 14px rgba(0,0,0,.22);cursor:pointer;text-decoration:none}
#fd-btn:hover{background:#a84b0d}
@media print{#fd-btn{display:none!important}}
</style>
<script>/*ficha-dia-v1*/
(function(){
  function init(){
    if(document.getElementById('fd-btn'))return;
    const a=document.createElement('a');a.id='fd-btn';a.textContent='Ficha diaria';a.target='_blank';a.rel='noopener';
    a.href=/github\.io$/.test(location.hostname)?'reporte/':'https://crfloress1996-collab.github.io/TRAMO-VII/reporte/';
    a.title='Reporte diario de producción por frente (PDF con fotos)';
    document.body.append(a);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>"""


def patch_html(h):
    if MARCA in h:
        return h
    while '<style>/*ficha-dia-v' in h:  # quita la versión anterior
        i = h.index('<style>/*ficha-dia-v')
        j = h.index('</script>', h.index('<script>/*ficha-dia-v', i)) + len('</script>')
        h = h[:i] + h[j:]
    i = h.rfind('</body>')
    return h[:i] + BLOQUE + h[i:] if i >= 0 else h + BLOQUE


def aplicar(motor):
    f = Path(motor) / 'tablero.html'
    if not f.exists():
        return []
    a = f.read_text(encoding='utf8')
    b = patch_html(a)
    if b == a:
        return []
    f.write_text(b, encoding='utf8')
    return ['tablero.html (botón «Ficha diaria»)']


if __name__ == '__main__':
    import sys
    p = Path(sys.argv[1] if len(sys.argv) > 1 else 'index.html')
    p.write_text(patch_html(p.read_text(encoding='utf8')), encoding='utf8')
    print('ok', p)

"""Parche 04/12 — Cunetas, «Tramos de cuneta por km»: dentro de cada sector solo se abren los km que se están
ejecutando (algún tramo EN PROCESO). Los demás km quedan como una fila de resumen («▸ Km 256 · ejecutado …») que
se toca para desglosar sus tramos. Se aplica sobre tablero.html (lo genera cunetasCard)."""
from pathlib import Path

MARCA = '/*cu-km-v1*/'
REEMPLAZOS = [
    ("const CU_OPEN={};", "const CU_OPEN={},KM_OPEN={};"),
    ("const rows=[];let kk=null;", "const rows=[];let kk=null,curK=null;"),
    ("kr.append(kd);if(!CU_OPEN[sec])kr.style.display='none';rows.push(kr);tb.append(kr)}",
     MARCA + "const kkey=sec+'|'+kmn;if(!(kkey in KM_OPEN))KM_OPEN[kkey]=K.some(x=>String(x.estado||'').toUpperCase().includes('PROCESO'));"
     "const ktg=el('span','tg',KM_OPEN[kkey]?'▾':'▸');ktg.style.marginRight='6px';kd.prepend(ktg);kr.style.cursor='pointer';"
     "kr.title='Tocar para ver u ocultar los tramos del km';"
     "kr.onclick=()=>{KM_OPEN[kkey]=!KM_OPEN[kkey];ktg.textContent=KM_OPEN[kkey]?'▾':'▸';rows.forEach(z=>{if(z._km===kkey)z.style.display=KM_OPEN[kkey]?'':'none'})};"
     "curK=kkey;kr.append(kd);if(!CU_OPEN[sec])kr.style.display='none';rows.push(kr);tb.append(kr)}"),
    ("if(!CU_OPEN[sec])r.style.display='none';rows.push(r);tb.append(r)});",
     "r._km=curK;if(!CU_OPEN[sec]||(curK&&!KM_OPEN[curK]))r.style.display='none';rows.push(r);tb.append(r)});"),
    ("rows.forEach(r=>r.style.display=CU_OPEN[sec]?'':'none')",
     "rows.forEach(r=>r.style.display=CU_OPEN[sec]&&(!r._km||KM_OPEN[r._km])?'':'none')"),
]


def patch_html(h):
    if MARCA in h:
        return h
    if any(a not in h for a, _ in REEMPLAZOS):
        return h          # la tabla de cunetas cambió: no se toca
    for a, b in REEMPLAZOS:
        h = h.replace(a, b, 1)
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
    return ['tablero.html (cunetas por km)']

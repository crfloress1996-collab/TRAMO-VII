"""Parche 13/12 — Gráfico de producción por día: el texto debajo de cada barra (jaladas, apertura/empalme…) se parte en
líneas en cada « · » y el gráfico crece hacia abajo lo necesario, para que los textos no se monten entre días.
Se aplica sobre tablero.html."""
from pathlib import Path

MARCA = '/*sb-lin-v2*/'
R = [
    ("function prodChart(ss,P){\n  const dd=ss[0].dias", "function prodChart(ss,P){" + MARCA + "\n  let dd=ss[0].dias"),
    ("hasSub=ss.some(x=>x.dias.some(d=>d.sub));",
     "hasSub=ss.some(x=>x.dias.some(d=>d.sub));const NL=Math.max(1,...dd.map((_,i)=>String(ss.map(x=>x.dias[i].sub).find(Boolean)||'').split(' · ').length));H+=(NL-1)*12;B+=(NL-1)*12;"),
    ("const sb=ss.map(x=>x.dias[i].sub).find(Boolean);if(sb)s.append(sv('text',{x:cx,y:H-B+29,'text-anchor':'middle',class:'sb'},sb))",
     "const sb=ss.map(x=>x.dias[i].sub).find(Boolean);if(sb)String(sb).split(' · ').forEach((t,j)=>s.append(sv('text',{x:cx,y:H-B+29+12*j,'text-anchor':'middle',class:'sb'+(j?' sb2':'')},t)))"),
    (".sb{font-family:var(--f-mono);font-size:10.5px;fill:var(--navy);font-weight:600}",
     ".sb{font-family:var(--f-mono);font-size:10.5px;fill:var(--navy);font-weight:600}.wk .sb{font-size:9.5px;letter-spacing:-.3px}.wk .sb.sb2{font-size:9px;font-weight:500;fill:#475569}"),
]


def patch_html(h):
    if '/*sb-lin-v1*/' in h:  # v1 -> v2: letra más chica
        return h.replace('/*sb-lin-v1*/', MARCA, 1).replace('.sb2{font-size:9.5px;font-weight:500;fill:var(--ink2,#475569)}', '.wk .sb{font-size:9.5px;letter-spacing:-.3px}.wk .sb.sb2{font-size:9px;font-weight:500;fill:#475569}', 1)
    if MARCA in h or any(a not in h for a, _ in R):
        return h
    for a, b in R:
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
    return ['tablero.html (textos bajo las barras en varias líneas)']

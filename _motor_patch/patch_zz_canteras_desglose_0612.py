"""Parche 06/12 — Canteras desglosado por material (pedido de Crhistian).
1) dash_data.py: la producción de la semana de Canteras lleva, además del agregado de micropavimento de San Pedro,
   la serie «San Pedro · base chancada (día + noche)» (hoja PROD_BASE, ya leída en SP_B) y la marca desg=1.
2) tablero.html: en «Programado vs ejecutado» de la semana, los frentes con desg=1 tienen el botón «▸ por material»
   que abre una fila por cada material (día a día, programado si tiene meta, ejecutado y ratio)."""
from pathlib import Path

MARCA = '/*cant-desg-v1*/'
# --- dash_data.py
DD_A = "dias=[round(SP_MN.get(k, 0), 1) for k in DIAS])])]),"
DD_B = ("dias=[round(SP_MN.get(k, 0), 1) for k in DIAS])]), "
        "serie('San Pedro · base chancada (día + noche)', 'm³', SP_B, None, False, g='spb')], desg=1),  # cant-desg-v1")
# --- tablero.html
H_A = "r.append(c1,c2,c3,c4,c5,c6);tb.append(r);"
H_B = H_A + MARCA + (
    "{const P=f.prod||{};if(P.desg&&(P.series||[]).length>1){const subs=[];"
    "P.series.forEach(s=>{const rr=el('tr','mr');rr.style.display='none';rr.style.background='var(--bg2,#f7f8fa)';rr.onclick=()=>go(f.id);"
    "const a1=el('td','fn');a1.append(el('small',null,'· '+String(s.nombre).replace(/^San Pedro · /,'').replace(/ \\(día \\+ noche\\)/,'')));"
    "const a2=el('td');const w2=el('div','wkd');"
    "s.dias.forEach((d,i)=>{if(i===6&&!(d.v>0))return;const q=s.meta?(d.v||0)/s.meta:0;"
    "const sp=el('span','wd '+(d.futuro?'fu':!(d.v>0)?'np':s.meta?(q>=1?'ok':q>=.8?'warn':'bad'):'ok'),dl[i]);"
    "sp.title=fd(d.fecha)+': '+(d.futuro?'por venir':fmtU(d.v||0,s.und));w2.append(sp)});a2.append(w2);"
    "const npp=s.dias.filter((d,i)=>i<6&&!d.futuro).length,pg=s.meta?s.meta*npp:null,pp=pg?(s.real||0)/pg:null;"
    "const a3=el('td','r');a3.append(el('span','mono',pg?fmtU(pg,s.und):'—'));"
    "const a4=el('td','r');a4.append(el('span','mono',fmtU(s.real||0,s.und)));"
    "const a5=el('td','r');a5.append(el('span','mono',fmtU(s.ratio||0,s.und)+'/día'));"
    "const a6=el('td');if(pp!=null){const sm2=pp>=1?'ok':pp>=.8?'warn':'bad';const ab2=el('div','ab');const t2=el('div','tr');const i2=el('i');"
    "i2.style.width=Math.min(100,pp*100)+'%';i2.style.background='var(--'+sm2+')';t2.append(i2);ab2.append(t2,el('b',null,Math.round(pp*100)+' %'));a6.append(ab2)}"
    "else a6.append(el('small',null,'sin meta'));"
    "rr.append(a1,a2,a3,a4,a5,a6);tb.append(rr);subs.push(rr)});"
    "const tg=el('button','lnk','▸ por material');tg.style.display='block';tg.style.fontSize='12px';"
    "tg.onclick=e=>{e.stopPropagation();const o=subs[0].style.display==='none';subs.forEach(z=>z.style.display=o?'':'none');tg.textContent=(o?'▾':'▸')+' por material'};"
    "c1.append(tg)}}"
)


def patch_html(h):
    if MARCA in h or H_A not in h:
        return h
    return h.replace(H_A, H_B, 1)


def patch_dd(s):
    if 'cant-desg-v1' in s or DD_A not in s:
        return s
    return s.replace(DD_A, DD_B, 1)


def aplicar(motor):
    hechos = []
    for nom, fn in (('tablero.html', patch_html), ('dash_data.py', patch_dd)):
        f = Path(motor) / nom
        if not f.exists():
            continue
        a = f.read_text(encoding='utf8')
        b = fn(a)
        if b != a:
            f.write_text(b, encoding='utf8')
            hechos.append(nom)
    return [f"{', '.join(hechos)} (canteras por material)"] if hechos else []

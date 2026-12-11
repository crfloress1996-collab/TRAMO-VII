"""Parche 09/12 (v3 11/12: micro con apertura/empalme por tramo y total del día) — Botón «Reporte del día»: arma el reporte diario de base y micropavimento para el grupo
(administración y gerencia) con los partes del tablero, listo para copiar en WhatsApp.
Se aplica sobre tablero.html (se agrega al final, no toca el resto)."""
from pathlib import Path

MARCA = '/*rep-dia-v3*/'
BLOQUE = r"""<style>/*rep-dia-v3*/
#rd-btn{position:fixed;right:18px;bottom:18px;z-index:1200;border:0;border-radius:999px;padding:11px 18px;font:600 14px/1 inherit;font-family:inherit;background:#1F3864;color:#fff;box-shadow:0 4px 14px rgba(0,0,0,.22);cursor:pointer}
#rd-btn:hover{background:#16294a}
#rd-ov{position:fixed;inset:0;z-index:1300;background:rgba(15,20,30,.45);display:none;align-items:center;justify-content:center;padding:16px}
#rd-ov.on{display:flex}
#rd-box{background:#fff;color:#111;border-radius:14px;width:min(620px,100%);max-height:92vh;display:flex;flex-direction:column;box-shadow:0 12px 40px rgba(0,0,0,.3);overflow:hidden}
#rd-box header{display:flex;align-items:center;gap:10px;padding:14px 18px;border-bottom:1px solid #e5e7eb}
#rd-box header b{font-size:15px;flex:1}
#rd-box select{font:inherit;font-size:14px;padding:6px 8px;border:1px solid #cbd2da;border-radius:8px;background:#fff}
#rd-box textarea{flex:1;min-height:340px;margin:12px 18px;padding:12px;border:1px solid #cbd2da;border-radius:10px;font:13.5px/1.45 ui-monospace,Menlo,Consolas,monospace;resize:vertical;color:#111}
#rd-box footer{display:flex;gap:8px;justify-content:flex-end;padding:0 18px 16px}
#rd-box footer button{font:inherit;font-size:14px;font-weight:600;border-radius:999px;padding:9px 16px;cursor:pointer;border:1px solid #cbd2da;background:#fff;color:#111}
#rd-box footer button.pri{background:#1F3864;border-color:#1F3864;color:#fff}
#rd-box .rd-tip{font-size:12px;color:#5b6670;padding:0 18px}
@media print{#rd-btn,#rd-ov{display:none!important}}
</style>
<script>/*rep-dia-v3*/
(function(){
  const DN=['dom','lun','mar','mié','jue','vie','sáb'];
  const kmf=m=>{m=Math.round(m);return Math.floor(m/1000)+'+'+String(m%1000).padStart(3,'0')};
  const nf=v=>Math.round(v).toLocaleString('en-US');
  let E=null;const est=()=>E;
  async function cargar(){if(window.TABLERO_DATA&&window.TABLERO_DATA.estado){E=window.TABLERO_DATA.estado;return}try{const r=await fetch('estado.json',{cache:'no-store'});if(r.ok)E=await r.json()}catch(e){}}
  function fechas(){const e=est();if(!e||!e.dia_det)return[];const s=new Set();['base','micro'].forEach(f=>Object.keys(e.dia_det[f]||{}).forEach(d=>{const x=e.dia_det[f][d];if(Array.isArray(x)?x.length:(x&&x.partes&&x.partes.length))s.add(d)}));return[...s].sort().reverse()}
  function lineas(f,d){const e=est();const x=((e.dia_det||{})[f]||{})[d];if(!x)return[];return Array.isArray(x)?x:(x.partes||[])}
  const largo=t=>{const m=String(t).match(/\(([\d,\.]+)\s*m\)/);return m?parseFloat(m[1].replace(/,/g,'')):0};
  function hechoKm(capa,a,b){const e=est();const c=(e.mapa||[]).find(x=>x.capa===capa);if(!c)return null;let s=0;(c.tramos||[]).forEach(t=>{if(t[2]==='hecho'){const x=Math.max(a,t[0]),y=Math.min(b,t[1]);if(y>x)s+=y-x}});return s}
  function limpia(t){return String(t||'').replace(/\s*\((?:ver|seg[uú]n|fuente)[^)]*\)/gi,'').replace(/[^.]*\b(?:filas?|hoja|parte|reporte|cuaderno)\b[^.]*\.?/gi,'').replace(/\s{2,}/g,' ').trim().replace(/[\s·;,]+$/,'')}
  function ocur(f,d){const e=est();const o=(((e.dia_obs||{})[f]||{})[d]||{});const R=(o.rx||[]).map(x=>limpia(x.que)).filter(Boolean);return R.length?R.map(x=>'• '+x):['sin ocurrencias']}
  function texto(d){
    const e=est();const dt=new Date(d+'T12:00:00');
    const L=[];L.push('Buenos días. Reporte diario · Tramo VII (Mejoramiento) · '+DN[dt.getDay()]+' '+d.slice(8,10)+'/'+d.slice(5,7)+'/'+d.slice(0,4));
    // base
    const B=lineas('base',d);L.push('');L.push('*BASE ESTABILIZADA CON EMULSIÓN · Sector XV*');
    if(!B.length){L.push('Sin avance.')}else{
      const T=B.filter(t=>/^Base terminada/i.test(t)),A=B.filter(t=>/^Aporte/i.test(t)),O=B.filter(t=>!/^Base terminada|^Aporte/i.test(t));
      L.push('Avance (base terminada): '+nf(T.reduce((s,t)=>s+largo(t),0))+' ml');
      T.forEach(t=>L.push('• '+t.replace(/^Base terminada:\s*/i,'')));
      if(A.length)L.push('Aporte: '+A.map(t=>t.replace(/^Aporte:\s*/i,'')).join(' · '));
      O.forEach(t=>L.push('• '+t));
    }
    {const oc=ocur('base',d);if(oc.length===1&&!oc[0].startsWith('•'))L.push('Ocurrencias: '+oc[0]);else{L.push('Ocurrencias:');oc.forEach(x=>L.push(x))}}
    // micro
    const M=lineas('micro',d);L.push('');L.push('*MICROPAVIMENTO*');
    if(!M.length){L.push('Sin avance.')}else{
      const P=[];M.forEach(t=>{const m=String(t).match(/^(.*?)\s*·\s*(L[DI]|AMBOS|L\.?\s?[DI])\s*km\s*(\d+)\+(\d+)\s*→\s*(\d+)\+(\d+)\s*\(([\d,\.]+)\s*m\)\s*(?:·\s*(\w+))?/i);
        if(!m){P.push({raw:t,tipo:/empalme/i.test(t)?'empalme':'apertura',lg:largo(t)});return}
        const x={capa:m[1],lado:m[2],a:+m[3]*1000+ +m[4],b:+m[5]*1000+ +m[6],lg:parseFloat(m[7].replace(/,/g,'')),tipo:/empalme/i.test(m[8]||'')?'empalme':(/sobreancho/i.test(t)?'sobreancho':'apertura')};
        const u=P[P.length-1];
        if(u&&!u.raw&&u.capa===x.capa&&u.lado===x.lado&&u.tipo===x.tipo&&u.b===x.a&&Math.min(u.lg,x.lg)<=50){u.b=x.b;u.lg+=x.lg}else P.push(x)});
      const sm=k=>P.filter(x=>x.tipo===k).reduce((s,x)=>s+x.lg,0);
      const ap=sm('apertura'),em=sm('empalme'),tot=P.reduce((s,x)=>s+x.lg,0);
      L.push('Avance (apertura): '+nf(ap)+' ml');
      P.forEach(x=>L.push('• '+(x.raw?String(x.raw).replace(/\s*·\s*(apertura|empalme|nuevo|carpeta)\s*$/i,''):x.capa+' · '+x.lado+' km '+kmf(x.a)+' → '+kmf(x.b)+' ('+nf(x.lg)+' m)')+' · '+x.tipo.toUpperCase()));
      L.push('Total del día: '+nf(tot)+' ml'+(em>0.5?' (apertura '+nf(ap)+' + empalme '+nf(em)+'; el empalme no suma al avance)':''));
    }
    {const oc=ocur('micro',d);if(oc.length===1&&!oc[0].startsWith('•'))L.push('Ocurrencias: '+oc[0]);else{L.push('Ocurrencias:');oc.forEach(x=>L.push(x))}}
    return L.join('\n');
  }
  function copiar(t,btn){const ok=()=>{const o=btn.textContent;btn.textContent='Copiado ✓';setTimeout(()=>btn.textContent=o,1600)};
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(ok,()=>{fb()})}else fb();
    function fb(){const ta=document.getElementById('rd-ta');ta.focus();ta.select();try{document.execCommand('copy');ok()}catch(e){}}}
  function init(){
    if(document.getElementById('rd-btn'))return;
    const b=document.createElement('button');b.id='rd-btn';b.type='button';b.textContent='Reporte del día';document.body.append(b);
    const ov=document.createElement('div');ov.id='rd-ov';ov.innerHTML='<div id="rd-box" role="dialog" aria-label="Reporte del día"><header><b>Reporte del día · base y micropavimento</b><select id="rd-f"></select></header><textarea id="rd-ta" spellcheck="false"></textarea><div class="rd-tip">Puedes corregir o completar el texto aquí mismo antes de copiar.</div><footer><button type="button" id="rd-x">Cerrar</button><button type="button" class="pri" id="rd-c">Copiar</button></footer></div>';document.body.append(ov);
    const sel=ov.querySelector('#rd-f'),ta=ov.querySelector('#rd-ta');
    function llenar(){const F=fechas();sel.innerHTML='';F.forEach(d=>{const o=document.createElement('option');o.value=d;const dt=new Date(d+'T12:00:00');o.textContent=DN[dt.getDay()]+' '+d.slice(8,10)+'/'+d.slice(5,7);sel.append(o)});ta.value=F.length?texto(F[0]):'Todavía no hay partes cargados.'}
    sel.onchange=()=>{ta.value=texto(sel.value)};
    b.onclick=async()=>{await cargar();llenar();ov.classList.add('on')};
    ov.querySelector('#rd-x').onclick=()=>ov.classList.remove('on');
    ov.onclick=e=>{if(e.target===ov)ov.classList.remove('on')};
    document.addEventListener('keydown',e=>{if(e.key==='Escape')ov.classList.remove('on')});
    ov.querySelector('#rd-c').onclick=e=>copiar(ta.value,e.currentTarget);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
</script>"""


def patch_html(h):
    if MARCA in h:
        return h
    while '<style>/*rep-dia-v' in h:  # quita la versión anterior
        i = h.index('<style>/*rep-dia-v')
        j = h.index('</script>', h.index('<script>/*rep-dia-v', i)) + len('</script>')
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
    return ['tablero.html (botón «Reporte del día»)']

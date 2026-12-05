"""Parche 27/11 — Pestaña MAPA (v25: materiales críticos con plan de llegadas de la semana — reserva, consumo fijo por semana y adelanto de la semana siguiente; v24: «Equipos y personal» al final del frente con tenemos/necesitamos; pestañas Maquinaria y Materiales críticos (PEDIDO_MATERIALES_CRITICOS_PE32.xlsx); v23: estado «Operativo con falla» en naranja — equipo que trabaja pero tiene falla; v22: en cada frente el capataz en el título y la tarjeta «Equipos y personal» desde EQUIPOS_Y_PERSONAL_POR_FRENTE_PE32.xlsx, con los equipos malogrados del frente en rojo; v21: tablero para exponer — sin fuentes ni notas internas en los textos, sin «Fuente:» en los frentes; valorizar muestra «Observación» y la fecha de culminación solo si existe; v20: textos de canteras, plantas y campamentos sin progresiva y ubicados al lado libre para no quedar encima de la vía; v19: punto de agua con pin chico y texto «Agua»; acopios con texto «Acopio micro» sin progresiva; v18: los textos del mapa ya no se enciman — si dos chocan se oculta el de menor prioridad (equipos, frentes y valorizar primero; luego canteras y plantas, acopios y progresivas) y el pin queda; v17: botón Valorizar — tramos del mes desde TRAMOS_A_VALORIZAR*.xlsx resaltados en el mapa, con el avance de cada partida en el tramo y lista; v16: equipos malogrados — EQUIPOS_MALOGRADOS_PE32.xlsx + carpeta FOTOS EQUIPOS MALOGRADOS, botón en el mapa, lista y foto; v15: acopios propuestos 1 y 2 con perímetro, capacidad y área al tocar; v14: capacidad de acopios propuestos en la etiqueta y el detalle; v13: tipo Alojamiento; stock v4: Santa Cruz solo total despachado y el cemento de la planta; stock v3: levantamiento topográfico del agregado de micro en STOCK_AGREGADO_MICRO_LEVANTAMIENTO.xlsx, acopios en el mapa, stock y por producir en canteras y micro; stock v2: sin fuentes ni «ubicación marcada», base por traer en la planta de suelos; v11: stock de plantas y canteras en el detalle del punto y progresiva en la etiqueta; tipo Planta de concreto; v10: carriles como corte transversal — capas del pavimento al centro, cuneta pegada a la derecha y corte encima; solo cuentan los frentes que hay en la zona que se ve; v9: botón Ejecutado S-xx para ver lo ejecutado de la semana con rayado, igual que Programado; v8: canteras como área con su nombre, planta/agua/acopios como pines con símbolo y nombre; radio de área en la columna I de PUNTOS_MAPA.xlsx; v7: muros como barra al lado de la vía y alcantarillas como barra que la cruza, rellenas según avance, con longitud y altura en el detalle; v6: lo programado solo se ve con el botón Programado; v5: cada frente con su color y el estado por tipo de línea — continua hecho, rayado ejecutado en la semana, puntos en proceso, guiones programado, doble línea falta —; uno, varios o todos los frentes a la vez en carriles, aviso de cruces, pantalla completa con Esc, el zoom se mantiene al cambiar de frente, pendiente en rojo en todos los frentes, lo ejecutado en la semana rayado y fondo satelital sin el aviso 'Map data not yet available' al acercar): eje del Tramo VII (KMZ Ejes_Chala@Puquio, punto cada 20 m) con progresivas,
avance por actividad (base, imprimación, micro 1ra/2da, corte XV, cunetas, alcantarillas, muros), lo programado de la
semana, lo ejecutado día por día, los frentes de hoy (vista inicial) y los puntos fijos de PUNTOS_MAPA.xlsx.
Fondo satelital/relieve (Esri) donde la página puede cargar imágenes externas; si no, se ve sin fondo.
Archivos que acompañan al parche (misma carpeta): eje_tramo7.json, leaflet.js, leaflet.css, PUNTOS_MAPA.xlsx (plantilla)."""
import shutil
from pathlib import Path

PY_A = "json.dump(dict(estado=EST, restricciones=RX), open(OUT, 'w')"
PY_ADD = '''# ---------- mapa: eje del Tramo VII y puntos fijos — parche 27/11 mapa · v4 (radio, capacidad y perímetro)
try:
    EST['eje'] = json.load(open(os.path.join(AQUI, 'assets', 'eje_tramo7.json'), encoding='utf-8'))
except Exception as e:
    print('mapa eje', e)
try:
    import openpyxl as _oxm
    _pm = os.path.join(ROOT, '00 TABLET', 'WEB TABLERO', 'PUNTOS_MAPA.xlsx')
    _PT = []
    if os.path.exists(_pm):
        for _r in _oxm.load_workbook(_pm, data_only=True).worksheets[0].iter_rows(min_row=5, values_only=True):
            if len(_r) < 8 or not _r[2]:
                continue
            _k = None
            _mm = re.search(r'(\\d+)\\s*\\+\\s*(\\d+(?:\\.\\d+)?)', str(_r[3] or ''))
            if _mm:
                _k = int(_mm.group(1)) * 1000 + float(_mm.group(2))
            elif isinstance(_r[3], (int, float)):
                _k = float(_r[3]) * (1000 if _r[3] < 1000 else 1)
            _la = _r[5] if isinstance(_r[5], (int, float)) else None
            _lo = _r[6] if isinstance(_r[6], (int, float)) else None
            if _k is None and (_la is None or _lo is None):
                continue
            _ra = _r[8] if len(_r) > 8 and isinstance(_r[8], (int, float)) and _r[8] > 0 else None
            _PT.append(dict(tipo=str(_r[1] or 'Otro').strip(), nombre=str(_r[2]).strip(), km=_k, lado=str(_r[4] or '').strip().upper(),
                            lat=_la, lon=_lo, nota=str(_r[7]).strip() if _r[7] else None, radio=_ra,
                            cap=(('{:,.0f}'.format(_r[9]) if isinstance(_r[9], (int, float)) else str(_r[9]).strip()) if len(_r) > 9 and _r[9] not in (None, '') else None),
                            poly=([[float(c) for c in q.split(',')] for q in str(_r[10]).replace(' ', '').split(';') if q.count(',') == 1] if len(_r) > 10 and _r[10] else None)))
    EST['puntos'] = _PT
except Exception as e:
    print('mapa puntos', e)
'''
PY_ADD_V3 = '''# ---------- mapa: eje del Tramo VII y puntos fijos — parche 27/11 mapa · v3 (radio y capacidad)
try:
    EST['eje'] = json.load(open(os.path.join(AQUI, 'assets', 'eje_tramo7.json'), encoding='utf-8'))
except Exception as e:
    print('mapa eje', e)
try:
    import openpyxl as _oxm
    _pm = os.path.join(ROOT, '00 TABLET', 'WEB TABLERO', 'PUNTOS_MAPA.xlsx')
    _PT = []
    if os.path.exists(_pm):
        for _r in _oxm.load_workbook(_pm, data_only=True).worksheets[0].iter_rows(min_row=5, values_only=True):
            if len(_r) < 8 or not _r[2]:
                continue
            _k = None
            _mm = re.search(r'(\\d+)\\s*\\+\\s*(\\d+(?:\\.\\d+)?)', str(_r[3] or ''))
            if _mm:
                _k = int(_mm.group(1)) * 1000 + float(_mm.group(2))
            elif isinstance(_r[3], (int, float)):
                _k = float(_r[3]) * (1000 if _r[3] < 1000 else 1)
            _la = _r[5] if isinstance(_r[5], (int, float)) else None
            _lo = _r[6] if isinstance(_r[6], (int, float)) else None
            if _k is None and (_la is None or _lo is None):
                continue
            _ra = _r[8] if len(_r) > 8 and isinstance(_r[8], (int, float)) and _r[8] > 0 else None
            _PT.append(dict(tipo=str(_r[1] or 'Otro').strip(), nombre=str(_r[2]).strip(), km=_k, lado=str(_r[4] or '').strip().upper(),
                            lat=_la, lon=_lo, nota=str(_r[7]).strip() if _r[7] else None, radio=_ra,
                            cap=(('{:,.0f}'.format(_r[9]) if isinstance(_r[9], (int, float)) else str(_r[9]).strip()) if len(_r) > 9 and _r[9] not in (None, '') else None)))
    EST['puntos'] = _PT
except Exception as e:
    print('mapa puntos', e)
'''
PY_ADD_V2 = '''# ---------- mapa: eje del Tramo VII y puntos fijos — parche 27/11 mapa · v2 (radio de área)
try:
    EST['eje'] = json.load(open(os.path.join(AQUI, 'assets', 'eje_tramo7.json'), encoding='utf-8'))
except Exception as e:
    print('mapa eje', e)
try:
    import openpyxl as _oxm
    _pm = os.path.join(ROOT, '00 TABLET', 'WEB TABLERO', 'PUNTOS_MAPA.xlsx')
    _PT = []
    if os.path.exists(_pm):
        for _r in _oxm.load_workbook(_pm, data_only=True).worksheets[0].iter_rows(min_row=5, values_only=True):
            if len(_r) < 8 or not _r[2]:
                continue
            _k = None
            _mm = re.search(r'(\\d+)\\s*\\+\\s*(\\d+(?:\\.\\d+)?)', str(_r[3] or ''))
            if _mm:
                _k = int(_mm.group(1)) * 1000 + float(_mm.group(2))
            elif isinstance(_r[3], (int, float)):
                _k = float(_r[3]) * (1000 if _r[3] < 1000 else 1)
            _la = _r[5] if isinstance(_r[5], (int, float)) else None
            _lo = _r[6] if isinstance(_r[6], (int, float)) else None
            if _k is None and (_la is None or _lo is None):
                continue
            _ra = _r[8] if len(_r) > 8 and isinstance(_r[8], (int, float)) and _r[8] > 0 else None
            _PT.append(dict(tipo=str(_r[1] or 'Otro').strip(), nombre=str(_r[2]).strip(), km=_k, lado=str(_r[4] or '').strip().upper(),
                            lat=_la, lon=_lo, nota=str(_r[7]).strip() if _r[7] else None, radio=_ra))
    EST['puntos'] = _PT
except Exception as e:
    print('mapa puntos', e)
'''

FN = r"""/*mapa-v42*/(function(){const s=document.createElement('style');s.textContent=".mp-card .mp-bar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line2)}.mp-card .mp-bar .mp-lb{font-size:12px;color:var(--muted);margin-right:2px}.mp-chip{font:inherit;font-size:13px;font-weight:600;padding:6px 11px;min-height:34px;border-radius:999px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}.mp-chip[aria-pressed=true]{background:var(--navy);border-color:var(--navy);color:#fff}.mp-chip.mp-sec{font-weight:500;color:var(--muted)}.mp-chip.mp-pg{border-style:dashed;border-width:1.5px}.mp-chip.mp-pg[aria-pressed=true]{border-style:solid}.mp-chip i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;vertical-align:0;box-shadow:0 0 0 1.5px #fff}.mp-go{display:flex;gap:6px;margin-left:auto}.mp-go input{font:inherit;font-size:16px;width:150px;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink)}#mp-map{height:min(72vh,760px);min-height:420px;background:var(--sunk);z-index:0}.mp-leg{display:flex;flex-wrap:wrap;gap:6px 16px;padding:10px 16px;font-size:12px;color:var(--muted);border-top:1px solid var(--line2)}.mp-leg span{display:inline-flex;align-items:center;gap:6px}.mp-leg svg{flex:none}.mp-leg b.mp-dot{display:inline-block;width:12px;height:12px;border-radius:50%}.mp-leg b.mp-sq{display:inline-block;width:12px;height:12px;border-radius:2px}.mp-leg b.mp-mk{display:inline-block;width:24px;height:10px;border:2px solid var(--ink);box-sizing:border-box;border-radius:2px}.mp-leg b.mp-hx{display:inline-block;width:26px;height:9px;background:repeating-linear-gradient(45deg,var(--ink) 0 3px,#fff 3px 5.5px);box-shadow:0 0 0 1px var(--ink)}.mp-note{padding:8px 16px;font-size:12px;color:var(--warn);background:var(--warn-s)}.mp-km span{display:inline-block;transform:translate(-50%,-50%);background:rgba(17,22,33,.78);color:#fff;font:600 11px/1.3 var(--f-mono,monospace);padding:1px 5px;border-radius:4px;white-space:nowrap;pointer-events:none}.mp-km.mp-kc span{background:rgba(17,22,33,.55);font-size:10px;font-weight:500}.mp-pt span{display:inline-flex;align-items:center;justify-content:center;transform:translate(-50%,-50%);min-width:24px;height:24px;padding:0 5px;border-radius:12px;color:#fff;font:700 11px/1 var(--f-body,sans-serif);border:2px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,.45);white-space:nowrap}.mp-pt.mp-lg span{padding:0 8px}.mp-mu span,.mp-oa span{display:block;box-sizing:border-box;border:2.5px solid;box-shadow:0 0 0 2px #fff,0 1px 5px rgba(0,0,0,.6)}.mp-mu span{border-radius:2px}.mp-oa span{border-radius:6px}.mp-pop .mp-k{color:#5B6474}.mp-pop strong{font-weight:700}.mp-foto img{display:block;width:100%;max-width:270px;margin-top:8px;border-radius:6px;cursor:zoom-in}.mp-foto small{display:block;color:#5B6474;font-size:11px;margin-top:2px}.mp-lbx{position:fixed;inset:0;z-index:10050;background:rgba(10,12,18,.88);display:flex;align-items:center;justify-content:center;cursor:zoom-out}.mp-lbx img{max-width:94vw;max-height:92vh;border-radius:6px;box-shadow:0 4px 30px rgba(0,0,0,.6)}.mp-cnt{display:inline-block;min-width:18px;padding:0 5px;margin-left:6px;border-radius:9px;background:#dc2626;color:#fff;font-size:11px;line-height:18px;text-align:center}.mp-eq .mp-ptl{background:rgba(127,29,29,.92)}.mp-vl{width:0!important;height:0!important}.mp-vl span{position:absolute;left:0;top:0;transform:translate(-50%,-50%);white-space:nowrap;background:var(--c);color:#111621;font:800 11.5px/1.2 var(--f-body,sans-serif);padding:3px 9px;border-radius:12px;border:2px solid #111621;box-shadow:0 1px 5px rgba(0,0,0,.5);cursor:pointer}.mp-vh{margin:8px 0 2px;padding-top:6px;border-top:1px solid #E2E5EA;font-weight:700;font-size:12px;color:#111621}.mp-vr{display:grid;grid-template-columns:1fr auto;column-gap:8px;align-items:center;font-size:12px;margin:5px 0}.mp-vr span{color:#3B4352}.mp-vr b{font-weight:700;text-align:right}.mp-vr i{grid-column:1/-1;display:block;height:6px;margin-top:2px;background:#EDEFF3;border-radius:3px;overflow:hidden}.mp-vr i u{display:block;height:100%}.mp-vr small{grid-column:1/-1;color:#5B6474;font-size:11px}.mp-cnv{background:#ca8a04}.mp-dc{visibility:hidden!important}.mp-area span i.mp-dc{display:none!important}.mp-pt2.mp-sm .mp-pin{left:-11px;top:-28px}.mp-pt2.mp-sm .mp-ptl{left:11px;top:-26px;font-size:11px;padding:2px 6px}.capz{margin-top:6px;font-size:13.5px;color:var(--ink)}.capz span{color:var(--muted);margin-right:6px}.capz b{font-weight:700}.rc-h h3{margin-top:2px}.rc-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:22px;margin-top:12px}.rc-t{font-weight:700;font-size:13px;color:var(--ink);margin-bottom:4px}.rc-l{list-style:none;margin:0;padding:0}.rc-l li{display:flex;flex-direction:column;gap:1px;padding:7px 0;border-top:1px solid var(--line2)}.rc-l li b{font-weight:600;font-size:13.5px;color:var(--ink)}.rc-l li small{color:var(--muted);font-size:12px}.rc-l li.rc-bad b{color:var(--bad)}.rc-l li.rc-bad small{color:var(--bad)}.rc-l li.rc-warn b,.rc-l li.rc-warn small{color:var(--warn)}.rc-h{display:flex;justify-content:space-between;align-items:flex-start;gap:14px;flex-wrap:wrap}.rc-sum{display:flex;gap:10px;flex-wrap:wrap}.rc-k{border:1px solid var(--line);border-radius:8px;padding:7px 14px;min-width:118px;background:var(--sunk)}.rc-k span{display:block;font-size:10.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;font-weight:600}.rc-k b{display:block;font-family:var(--f-disp);font-size:24px;line-height:1.15;font-weight:700;color:var(--ink)}.rc-k small{display:block;font-size:11.5px;color:var(--muted)}.rc-k.bad{border-color:#E7B7B1;background:var(--bad-s)}.rc-k.bad small{color:var(--bad);font-weight:600}.rc-k.ok small{color:var(--ok);font-weight:600}.rc-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:26px;margin-top:16px}.rc-t{font-weight:700;font-size:12px;color:var(--ink);margin-bottom:6px;text-transform:uppercase;letter-spacing:.05em}.rc-tb{width:100%;border-collapse:collapse;font-size:13px}.rc-tb th{font-size:10.5px;color:var(--muted);font-weight:600;text-transform:uppercase;letter-spacing:.04em;text-align:left;padding:5px 8px;border-bottom:1px solid var(--line);white-space:nowrap}.rc-tb th.r,.rc-tb td.r{text-align:right}.rc-tb td{padding:7px 8px;border-bottom:1px solid var(--line2);vertical-align:top}.rc-tb td b{display:block;font-weight:600;color:var(--ink)}.rc-tb td small{display:block;color:var(--muted);font-size:11.5px}.rc-tb td.num{font-family:var(--f-mono);font-size:13px}.rc-b{display:inline-block;padding:2px 9px;border-radius:10px;font-size:11.5px;font-weight:600;white-space:nowrap}.rc-b.ok{background:var(--ok-s);color:var(--ok)}.rc-b.bad{background:var(--bad-s);color:var(--bad)}.rc-b.warn{background:var(--warn-s);color:var(--warn)}.rc-tb tr.rc-x td b{color:var(--bad)}.mq-tb td.mq-f{color:var(--bad);font-weight:700;background:var(--bad-s)}.mq-tb td.mq-t{font-weight:700}.mq-tb td.mq-p{color:var(--navy);font-weight:700;background:var(--navy-s)}.rc-tb tr.mq-sum td{border-top:2px solid var(--line);font-weight:700}.mq-n{margin-top:8px;font-size:12px;color:var(--muted)}.mc-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px}.mc-h{display:flex;justify-content:space-between;gap:12px;align-items:flex-start;margin-bottom:8px}.mc-big{text-align:right;border-radius:8px;padding:6px 12px;background:var(--sunk);border:1px solid var(--line)}.mc-big span{display:block;font-size:10.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;font-weight:600}.mc-big b{font-family:var(--f-disp);font-size:22px;font-weight:700;white-space:nowrap}.mc-big.bad{background:var(--bad-s);border-color:#E7B7B1}.mc-big.bad b{color:var(--bad)}.mc-big.warn{background:var(--warn-s);border-color:#E9D3A6}.mc-big.warn b{color:var(--warn)}.mc-big.ok b{color:var(--ok)}.mc-r{display:grid;grid-template-columns:1fr auto;column-gap:10px;padding:7px 0;border-top:1px solid var(--line2);font-size:13px}.mc-r span{color:var(--muted)}.mc-r b{font-weight:600;color:var(--ink);text-align:right}.mc-r small{grid-column:1/-1;color:var(--muted);font-size:11.5px;text-align:right}.mc-r.bad b{color:var(--bad)}.mc-r.muted b{color:var(--muted);font-weight:500}.mc-pedir{margin-top:10px;border-radius:8px;padding:9px 12px;display:flex;flex-direction:column;gap:2px}.mc-pedir span{font-size:10.5px;text-transform:uppercase;letter-spacing:.05em;font-weight:600}.mc-pedir b{font-size:15px}.mc-pedir small{font-size:12px}.mc-pedir.bad{background:var(--bad-s);color:var(--bad)}.mc-pedir.warn{background:var(--amber-s);color:var(--amber)}.mc-pedir.ok{background:var(--ok-s);color:var(--ok)}.mc-n{margin-top:8px;font-size:11.5px;color:var(--muted)}.nav-sep{height:1px;background:var(--line);margin:6px 0}.mc-pl{display:flex;flex-direction:column;gap:3px;margin:6px 0 2px}.mc-pl div{display:flex;justify-content:space-between;gap:10px;font-size:13px}.mc-pl div span{text-transform:none;letter-spacing:0;font-weight:500;font-size:13px}.mc-ent{font-size:12.5px;color:var(--muted);min-width:150px}.mc-lg{display:flex;gap:16px;font-size:12px;color:var(--muted);margin:2px 0 8px}.mc-lg i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-2px}.mc-lg i.p,.mc-c.p{background:var(--amber-s);color:var(--amber);border:1px dashed var(--amber)}.mc-lg i.q,.mc-c.q{background:var(--navy-s);color:var(--navy)}.mc-c{display:inline-block;min-width:22px;padding:1px 6px;border-radius:6px;font-weight:700;margin-left:3px}.mp-stk{margin-top:6px;padding-top:6px;border-top:1px solid #e5e7eb;max-width:290px}.mp-pop .mp-stk b{font-size:13px;margin:0}.mp-stk table{border-collapse:collapse;width:100%;margin:4px 0}.mp-stk td{padding:2px 0;font-size:12.5px;vertical-align:top}.mp-stk td+td{text-align:right;font-weight:700;padding-left:10px;white-space:nowrap}.mp-stk tr.bad td{color:#b91c1c}.mp-stk tr.s td{color:#6b7280;font-size:11.5px;padding:0 0 3px}.mp-stk small{display:block}.mp-stk small.w{color:#b45309}.mp-ptl em,.mp-area em{font-style:normal;font-weight:600;opacity:.8}.mp-pt2 .mp-pin{position:absolute;left:-15px;top:-39px;line-height:0;filter:drop-shadow(0 1px 3px rgba(0,0,0,.55))}.mp-pt2 .mp-ptl{position:absolute;left:15px;top:-35px;white-space:nowrap;background:rgba(17,22,33,.86);color:#fff;font:700 12px/1.25 var(--f-body,sans-serif);padding:3px 8px;border-radius:6px;box-shadow:0 1px 4px rgba(0,0,0,.45);pointer-events:none}.mp-area span{display:inline-flex;align-items:center;gap:5px;transform:translate(-50%,6px);white-space:nowrap;color:#fff;font:700 12px/1.25 var(--f-body,sans-serif);padding:3px 9px 3px 6px;border-radius:999px;border:2px solid #fff;box-shadow:0 1px 5px rgba(0,0,0,.5)}.mp-area span i{font-style:normal}#mp-map.mp-lo .mp-ptl,#mp-map.mp-lo .mp-area span i{display:none}#mp-map.mp-lo .mp-area span{padding:3px}.mp-fr span{display:inline-block;transform:translate(-50%,-130%);color:#fff;font:700 12px/1.3 var(--f-body,sans-serif);padding:3px 8px;border-radius:6px;box-shadow:0 1px 5px rgba(0,0,0,.5);white-space:nowrap}.mp-pop{font:13px/1.45 var(--f-body,sans-serif);color:#111621;min-width:180px}.mp-pop b{display:block;font-size:14px;margin-bottom:2px}.mp-pop small{color:#5B6474}.mp-pop a{display:inline-block;margin-top:6px;font-weight:600}.mp-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px;padding:12px 16px}.mp-list button{font:inherit;text-align:left;padding:9px 11px;border:1px solid var(--line);border-left:5px solid var(--c);border-radius:8px;background:var(--panel);color:var(--ink);cursor:pointer}.mp-list button small{display:block;color:var(--muted);font-size:12px;margin-top:2px}.mp-int{padding:4px 16px 14px}.mp-int h3{font-size:13px;margin:8px 0 6px;color:var(--ink)}.mp-int p{margin:0;font-size:13px;color:var(--muted)}.mp-int button{display:flex;gap:10px;align-items:baseline;width:100%;font:inherit;font-size:13px;text-align:left;padding:8px 10px;margin-top:6px;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink);cursor:pointer}.mp-int button b{flex:none;min-width:86px;font-family:var(--f-mono,monospace);font-size:12px}.mp-int button.x b{color:var(--bad)}.mp-int button.c b{color:var(--warn)}.mp-card.mp-full{position:fixed;inset:0;z-index:9000;margin:0;border-radius:0;max-width:none;display:flex;flex-direction:column;background:var(--panel)}.mp-card.mp-full #mp-map{flex:1 1 auto;height:auto;min-height:0}.mp-card.mp-full>.card-h,.mp-card.mp-full .mp-int,.mp-card.mp-full .mp-list{display:none}.mp-card.mp-full .mp-bar{padding:8px 12px}.mp-card.mp-full .mp-leg{padding:6px 12px}";document.head.append(s)})();
let MAPI=null,LLP=null,EJE=null,MBASE='sat',MPROG=false;const MSEL=new Set(['hoy']);
window.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.querySelector('.mp-card.mp-full')&&window.__mpFull)window.__mpFull(false)});
window.addEventListener('hashchange',()=>{document.body.style.overflow=''});
function loadLeaflet(){if(window.L)return Promise.resolve();if(LLP)return LLP;
  if(!document.querySelector('link[data-lf]')){const l=document.createElement('link');l.rel='stylesheet';l.href='leaflet.css';l.dataset.lf='1';document.head.append(l)}
  const add=src=>new Promise((ok,ko)=>{const s=document.createElement('script');s.src=src;s.onload=ok;s.onerror=ko;document.head.append(s)});
  LLP=add('leaflet.js').catch(()=>add('https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.js')).catch(e=>{LLP=null;throw e});return LLP}
function ejeD(){const e=EST.eje;if(!e||!e.p)return null;if(EJE&&EJE.src===e)return EJE;const p=e.p.split(';').map(s=>s.split(',').map(Number));EJE={src:e,k0:e.k0,st:e.paso,kf:e.kfin||(e.k0+e.paso*(p.length-1)),p};return EJE}
function kIx(k){const E=EJE,n=E.p.length,kl=E.k0+E.st*(n-2);if(k<=E.k0)return 0;if(k>=kl)return n-2+Math.min(1,(k-kl)/((E.kf-kl)||1));return (k-E.k0)/E.st}
function kLL(k){const x=kIx(k),i=Math.min(Math.floor(x),EJE.p.length-2),t=x-i,a=EJE.p[i],b=EJE.p[i+1];return [a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]}
function kSeg(a,b){if(a>b)[a,b]=[b,a];const o=[kLL(a)],i1=Math.floor(kIx(a))+1,i2=Math.ceil(kIx(b))-1;for(let i=i1;i<=i2;i++)o.push(EJE.p[i]);o.push(kLL(b));return o}
function offPts(P,m){if(!m||P.length<2)return P;return P.map((p,i)=>{const q=P[Math.max(0,i-1)],r=P[Math.min(P.length-1,i+1)],c=Math.cos(p[0]*Math.PI/180);let e=(r[1]-q[1])*111320*c,n=(r[0]-q[0])*110574;const L=Math.hypot(e,n)||1;e/=L;n/=L;return [p[0]-e*m/110574,p[1]+n*m/(111320*c)]})}
function kOff(k,lado,m){if(!/^(IZQ|DER)/.test(lado||''))return kLL(k);return offPts(kSeg(Math.max(EJE.k0,k-15),Math.min(EJE.kf,k+15)),/^DER/.test(lado)?m:-m)[1]||kLL(k)}
const mesc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const gmap=ll=>'<a href="https://www.google.com/maps/search/?api=1&query='+ll[0].toFixed(6)+','+ll[1].toFixed(6)+'" target="_blank" rel="noopener">Abrir en Google Maps</a>';
const pkm=t=>{const o=[];const re=/(\d{3})\+(\d{3}(?:\.\d+)?)\s*→\s*(\d{3})\+(\d{3}(?:\.\d+)?)/g;let m;while(m=re.exec(t))o.push([+m[1]*1000+ +m[2],+m[3]*1000+ +m[4]]);return o};
const MACT={corte:['Corte XV','#a3e635'],base:['Base','#f59e0b'],imp:['Imprimación','#a855f7'],mp1:['Micro 1ra','#06b6d4'],mp2:['Micro 2da','#2563eb'],cun:['Cunetas','#16a34a'],alc:['Alcantarillas','#db2777'],mur:['Muros','#78716c']};
const MLANE=['corte','base','imp','mp1','mp2','cun'];
const MST={ok:'#22c55e',mid:'#facc15',run:'#fb923c',bad:'#ef4444'};
const MPT={'Acopio':['A','#a16207'],'Punto de agua':['Agua','#0284c7'],'Cantera':['C','#7c3aed'],'Planta':['P','#db2777'],'DME':['DME','#57534e'],'Campamento':['Cp','#059669'],'Descarga':['D','#ea580c'],'Otro':['•','#475569']};
MACT.mur[1]='#57534e';let MSEMV=false;let MEQ=true;let MVAL=false;
function recCard(f){const R=(EST.recursos||{})[f.id],EQ=(EST.equipos||[]).filter(q=>q.fid===f.id&&!/^operativo$/i.test((q.estado||'').trim()));
  const E=(R&&R.equipos)||[],P=(R&&R.personal)||[];if(!E.length&&!P.length&&!EQ.length)return null;
  const sm=(L,k)=>L.reduce((s,x)=>s+(+x[k]||0),0),nc=L=>L.some(x=>x.nec!=null)?L.reduce((s,x)=>s+(x.nec!=null?+x.nec:(+x.n||0)),0):null;
  const c=el('section','card');const b=el('div','card-b');const hd=el('div','rc-h');const hl=el('div');hl.append(el('div','eyebrow','Recursos del frente'),el('h3',null,'Equipos y personal'));hd.append(hl);
  const ch=el('div','rc-sum'),chip=(lab,t,n,cls,sub)=>{const d=el('div','rc-k '+(cls||''));d.append(el('span',null,lab),el('b',null,String(t)+(n!=null&&n!==t?' / '+n:'')),el('small',null,sub!=null?sub:(n!=null&&n>t?'faltan '+(n-t):'completo')));ch.append(d)};
  const tE=sm(E,'n'),nE=nc(E),tP=sm(P,'n'),nP=nc(P);
  if(E.length)chip('Equipos',tE,nE,nE!=null&&nE>tE?'bad':'ok');if(P.length)chip('Personal',tP,nP,nP!=null&&nP>tP?'bad':'ok');
  if(EQ.length)chip('Con falla',EQ.length,null,'bad',EQ.length===1?'1 equipo':EQ.length+' equipos');hd.append(ch);b.append(hd);
  const pl=(n,w)=>w;const g=el('div','rc-g');
  const tbl=(tit,c1n,L,X)=>{const w=el('div','rc-col');w.append(el('div','rc-t',tit));const t=el('table','rc-tb');const th=el('tr');[[c1n,''],['Tenemos','r'],['Necesitamos','r'],['','r']].forEach(([x,cl])=>th.append(el('th',cl||null,x)));t.append(th);
    L.forEach(x=>{const r=el('tr');const a=el('td');a.append(el('b',null,x.d));if(x.c)a.append(el('small',null,x.c));if(x.obs)a.append(el('small',null,x.obs));
      const ne=x.nec!=null?x.nec:x.n,fa=(ne!=null&&x.n!=null)?ne-x.n:0;const s=el('td','r');s.append(el('span','rc-b '+(fa>0?'bad':'ok'),fa>0?'faltan '+fa:'✓'));
      r.append(a,el('td','r num',x.n!=null?String(x.n):'—'),el('td','r num',ne!=null?String(ne):'—'),s);t.append(r)});
    (X||[]).forEach(q=>{const r=el('tr','rc-x');const a=el('td');a.append(el('b',null,(q.equipo||'Equipo')+(q.codigo?' '+q.codigo:'')),el('small',null,q.falla||''));
      const s=el('td','r');s.colSpan=3;s.append(el('span','rc-b '+(/reparaci|falla/i.test(q.estado||'')?'warn':'bad'),q.estado||'Inoperativo'));r.append(a,s);t.append(r)});
    w.append(t);return w};
  if(E.length||EQ.length)g.append(tbl('Equipos','Equipo',E,EQ));if(P.length)g.append(tbl('Personal','Cargo',P));b.append(g);c.append(b);return c}
const MQN=d=>{let s=String(d||'').replace(/\s*\([^)]*\)\s*/g,' ').replace(/\s+de aporte$/i,'').replace(/\s+/g,' ').trim();const w=s.split(' ');if(w[0].length>5&&/s$/i.test(w[0]))w[0]=w[0].slice(0,-1);s=w.join(' ');return s.charAt(0).toUpperCase()+s.slice(1)};
const MQS={corte:'Corte XV',base:'Base',imprimacion:'Imprim.',micro:'Micro',cunetas:'Cunetas',alcantarillas:'Alcant.',muros:'Muros',planta:'Planta',canteras:'Canteras'};
function viewHead(t,sub){const box=el('div');box.style.cssText='display:flex;flex-direction:column;gap:18px';const cr=el('div','crumb');const bk=el('button',null,'Resumen general');bk.onclick=()=>go('general');cr.append(bk,el('span',null,'/'),el('span',null,t));box.append(cr);return box}
function renderMaq(){const v=$('#view');v.textContent='';const box=viewHead('Maquinaria');const R=EST.recursos||{},FR=EST.frentes.filter(f=>R[f.id]);
  const EQ=(EST.equipos||[]).filter(q=>!/^operativo$/i.test((q.estado||'').trim()));
  const T={};FR.forEach(f=>(R[f.id].equipos||[]).forEach(x=>{const k=MQN(x.d);const o=T[k]=T[k]||{n:0,nec:0,by:{}};const a=+x.n||0,b=x.nec!=null?+x.nec:a;o.n+=a;o.nec+=b;const y=o.by[f.id]=o.by[f.id]||{n:0,nec:0};y.n+=a;y.nec+=b}));
  const tot=Object.values(T).reduce((s,o)=>s+o.n,0),totN=Object.values(T).reduce((s,o)=>s+o.nec,0),per=FR.reduce((s,f)=>s+(R[f.id].personal||[]).reduce((a,x)=>a+(+x.n||0),0),0);
  const c=el('section','card');const h=el('div','fhead');const l=el('div');l.append(el('div','eyebrow','Todos los frentes'),el('h2',null,'Maquinaria del Tramo VII'));h.append(l);c.append(h);
  const ks=el('div','kstrip');const k=(lab,val,sub,cls)=>{const d=el('div','k '+(cls||''));d.append(el('div','eyebrow',lab),el('div','v',val),el('div','s',sub||''));ks.append(d)};
  k('Equipos en obra',fmt(tot),'en '+FR.length+' frentes','acc');k('Necesitamos',fmt(totN),totN>tot?'faltan '+(totN-tot):'completo',totN>tot?'bad':'');
  k('Malogrados',String(EQ.filter(q=>!/reparaci|falla/i.test(q.estado||'')).length),'inoperativos','bad');k('Con falla o en reparación',String(EQ.filter(q=>/reparaci|falla/i.test(q.estado||'')).length),'siguen o vuelven pronto');k('Personal',fmt(per),'en los frentes');
  c.append(ks);box.append(c);
  const c2=el('section','card');const b2=el('div','card-b');b2.append(el('div','eyebrow','Cuántos hay y en qué frente'),el('h3',null,'Equipos por frente'));
  const t=el('table','rc-tb mq-tb');const th=el('tr');th.append(el('th',null,'Equipo'));FR.forEach(f=>th.append(el('th','r',MQS[f.id]||f.nombre)));th.append(el('th','r','Total'),el('th','r','Necesitamos'));t.append(th);
  Object.entries(T).sort((a,b)=>b[1].n-a[1].n||a[0].localeCompare(b[0])).forEach(([nm,o])=>{const r=el('tr');r.append(el('td',null,nm));
    FR.forEach(f=>{const y=o.by[f.id];const td=el('td','r num');if(y&&(y.n||y.nec)){td.textContent=String(y.n);if(y.nec>y.n){td.classList.add('mq-f');td.title='necesitamos '+y.nec}}else td.textContent='·';r.append(td)});
    const tt=el('td','r num mq-t',String(o.n));const tn=el('td','r num'+(o.nec>o.n?' mq-f':''),String(o.nec));r.append(tt,tn);t.append(r)});
  const fr=el('tr','mq-sum');fr.append(el('td',null,'Total'));FR.forEach(f=>fr.append(el('td','r num',String((R[f.id].equipos||[]).reduce((s,x)=>s+(+x.n||0),0)))));fr.append(el('td','r num mq-t',fmt(tot)),el('td','r num'+(totN>tot?' mq-f':''),fmt(totN)));t.append(fr);
  const sc=el('div','scroll');sc.append(t);b2.append(sc,el('div','mq-n','En rojo: frente donde falta ese equipo (tenemos menos de lo que necesitamos).'));c2.append(b2);box.append(c2);
  const c3=el('section','card');const b3=el('div','card-b');b3.append(el('div','eyebrow','Resumen por frente'),el('h3',null,'Capataz, equipos y personal'));const t3=el('table','rc-tb');const h3=el('tr');[['Frente',''],['Capataz',''],['Equipos','r'],['Personal','r'],['Con falla','r']].forEach(([x,cl])=>h3.append(el('th',cl||null,x)));t3.append(h3);
  FR.forEach(f=>{const o=R[f.id],E=o.equipos||[],P=o.personal||[],n=E.reduce((s,x)=>s+(+x.n||0),0),ne=E.reduce((s,x)=>s+(x.nec!=null?+x.nec:(+x.n||0)),0),p=P.reduce((s,x)=>s+(+x.n||0),0),pe=P.reduce((s,x)=>s+(x.nec!=null?+x.nec:(+x.n||0)),0),m=EQ.filter(q=>q.fid===f.id).length;
    const r=el('tr');r.style.cursor='pointer';r.onclick=()=>go(f.id);const a=el('td');a.append(el('b',null,f.nombre));r.append(a,el('td',null,o.encargado||'—'),el('td','r num'+(ne>n?' mq-f':''),n+(ne>n?' / '+ne:'')),el('td','r num'+(pe>p?' mq-f':''),p?p+(pe>p?' / '+pe:''):'—'));
    const s=el('td','r');if(m)s.append(el('span','rc-b bad',String(m)));else s.append(el('span','rc-b ok','✓'));r.append(s);t3.append(r)});
  const s3=el('div','scroll');s3.append(t3);b3.append(s3);c3.append(b3);box.append(c3);
  if(EQ.length){const c4=el('section','card');const b4=el('div','card-b');b4.append(el('div','eyebrow','Para reparar'),el('h3',null,'Equipos malogrados o con falla'));const t4=el('table','rc-tb');const h4=el('tr');[['Equipo',''],['Frente',''],['Falla',''],['Desde','r'],['Estado','r'],['','r']].forEach(([x,cl])=>h4.append(el('th',cl||null,x)));t4.append(h4);
    EQ.forEach(q=>{const r=el('tr');const a=el('td');a.append(el('b',null,(q.equipo||'Equipo')+(q.codigo?' '+q.codigo:'')));const s=el('td','r');s.append(el('span','rc-b '+(/reparaci|falla/i.test(q.estado||'')?'warn':'bad'),q.estado||'Inoperativo'));
      const tb=el('td','r'),bv=el('button','mp-fbtn eqv','Ver');bv.type='button';bv.onclick=e=>{e.stopPropagation();eqDet(q)};tb.append(bv);r.classList.add('eqr');r.onclick=()=>eqDet(q);r.append(a,el('td',null,q.frente||'—'),el('td',null,q.falla||''),el('td','r num',q.fecha?fdm(D(q.fecha)):'—'),s,tb);t4.append(r)});const s4=el('div','scroll');s4.append(t4);b4.append(s4);c4.append(b4);box.append(c4)}
  v.append(box)}
function renderMat(){const v=$('#view');v.textContent='';const box=viewHead('Materiales críticos');const M=EST.matcrit||{items:[]},IT=M.items||[];
  const PL={cisterna:'cisternas','tráiler':'tráileres'},env=(x,n)=>n!=null?n+' '+(n===1?(x.envio||'envío'):(PL[x.envio]||((x.envio||'envío')+'s'))):'';
  const DN=['dom','lun','mar','mié','jue','vie','sáb'],dl=s=>{const d=D(s);return DN[d.getDay()]+' '+fdm(d)};
  const q2=(x,p)=>p.env!=null?env(x,p.env):fmt(p.cant)+' '+(x.und||'');const sg=(x,p)=>!p.sig?'':(p.env!=null&&p.sig<p.env)?' ('+p.sig+' para la semana siguiente)':' · semana siguiente';
  const it0=IT.find(x=>x.semana),SW=it0?it0.semana:null;
  const c=el('section','card');const h=el('div','fhead');const l=el('div');l.append(el('div','eyebrow','Stock, consumo y pedido · al '+(M.fecha?fdm(D(M.fecha)):'')),el('h2',null,'Materiales críticos'));h.append(l);
  const cp=el('button','chip neu','Copiar pedido');cp.style.cursor='pointer';h.append(cp);c.append(h);
  const ks=el('div','kstrip');IT.forEach(x=>{const st=x.dias==null?'':x.dias<=x.lead?'bad':x.dias<=x.lead+3?'warn':'';const d=el('div','k '+st);d.append(el('div','eyebrow',x.nombre),el('div','v',x.dias!=null?fmt(x.dias,1):'—'),el('div','s',x.dias!=null?'días de stock':'stock sin registrar'));ks.append(d)});c.append(ks);box.append(c);
  const g=el('div','mc-g');const lines=[];
  IT.forEach(x=>{const u=x.und||'',st=x.dias==null?'neu':x.dias<=x.lead?'bad':x.dias<=x.lead+3?'warn':'ok';const cc=el('section','card');const b=el('div','card-b');
    const hh=el('div','mc-h');const hl=el('div');hl.append(el('div','eyebrow',x.frente||''),el('h3',null,x.nombre));hh.append(hl);
    const bg=el('div','mc-big '+st);bg.append(el('span',null,'Alcanza'),el('b',null,x.dias!=null?fmt(x.dias,1)+' días':'—'));hh.append(bg);b.append(hh);
    const row=(k,val,sub,cls)=>{const r=el('div','mc-r '+(cls||''));r.append(el('span',null,k),el('b',null,val));if(sub)r.append(el('small',null,sub));b.append(r)};
    if(x.destino)row('Descarga',x.destino.replace(/km /g,'km\u00a0'),x.traslado?'de ahí lo lleva '+x.traslado+' al frente':'');
    row('Stock',x.stock!=null?fmt(x.stock)+' '+u:'—',[x.stock_f?'al '+fdm(D(x.stock_f)):'',x.minimo?'mínimo '+fmt(x.minimo)+' '+u:''].filter(Boolean).join(' · '),x.stock!=null&&x.minimo&&x.stock<x.minimo?'bad':'');
    row('Consumo',x.consumo?fmt(x.consumo,x.consumo<20?1:0)+' '+u+' por día':'—',[x.consumo_sem?fmt(x.consumo_sem)+' '+u+' por semana':'',x.proy?fmt(x.proy.bach)+' bachadas por día × '+fmt(x.proy.pb)+' '+u:'',x.nota&&/por semana/.test(x.nota)?x.nota:''].filter(Boolean).join(' · '));
    row('Falta para terminar',x.falta!=null?fmt(x.falta)+' '+u:'—',x.falta_env?'≈ '+env(x,x.falta_env):'');
    if(x.prog&&x.prog.length)row('Ya pedido',x.prog.map(p=>dl(p.fecha)+' · '+q2(x,p)).join(' · '));
    if(x.pedir){const q=x.pedir,has=q.cant>0;const r=el('div','mc-pedir '+(has?(st==='bad'?'bad':'warn'):'ok'));
      r.append(el('span',null,'Pedido para la semana'+(x.semana?' · '+dl(x.semana[0])+' a '+dl(x.semana[1]):'')),el('b',null,has?(q.env?env(x,q.env)+' · ':'')+fmt(q.cant)+' '+u:'no hace falta pedir'));
      if(has){const ul=el('div','mc-pl');(x.plan||[]).forEach(p=>{const i=el('div');i.append(el('span',null,'llega '+dl(p.fecha)),el('b',null,q2(x,p)+sg(x,p)));ul.append(i)});r.append(ul);
        const ex=[q.antes?(q.antes<=(M.fecha||'')?'pedir ya':'pedir antes del '+fdm(D(q.antes))):'',x.adel_env?'incluye '+env(x,x.adel_env)+' para la semana siguiente':x.adel?'incluye la mitad de la semana siguiente':''].filter(Boolean).join(' · ');if(ex)r.append(el('small',null,ex));
        lines.push('• '+x.nombre+(x.destino?' → '+x.destino:'')+': '+(q.env?env(x,q.env)+' ('+fmt(q.cant)+' '+u+')':fmt(q.cant)+' '+u)+((x.plan||[]).length?' · '+(x.plan||[]).map(p=>dl(p.fecha)+' '+q2(x,p)+sg(x,p)).join(', '):''))}
      b.append(r)}
    if(x.nota&&!/por semana/.test(x.nota))b.append(el('div','mc-n',x.nota));cc.append(b);g.append(cc)});
  box.append(g);
  const c2=el('section','card');const b2=el('div','card-b');b2.append(el('div','eyebrow','Semana'+(SW?' · '+dl(SW[0])+' a '+dl(SW[1]):'')),el('h3',null,'Llegadas de materiales'));
  const lg=el('div','mc-lg');lg.innerHTML='<span><i class="p"></i>por pedir</span><span><i class="q"></i>ya pedido</span>';b2.append(lg);
  const d0=D(SW?SW[0]:(M.fecha||EST.fecha_corte)),DS=[];if(SW){for(let d=new Date(d0);d<=D(SW[1]);d.setDate(d.getDate()+1))if(d.getDay())DS.push(new Date(d))}
  const iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
  const t=el('table','rc-tb mq-tb');const th=el('tr');th.append(el('th',null,'Material'),el('th',null,'Entrega'));DS.forEach(d=>th.append(el('th','r',DN[d.getDay()]+' '+fdm(d))));th.append(el('th','r','Total'));t.append(th);
  IT.forEach(x=>{const r=el('tr');r.append(el('td',null,x.nombre),el('td','mc-ent',(x.destino||'—').replace(/km /g,'km\u00a0')));let s=0;DS.forEach(d=>{const k=iso(d),P=(x.plan||[]).filter(p=>p.fecha===k),Q=(x.prog||[]).filter(p=>p.fecha===k);
      const td=el('td','r num');const add=(L,cls)=>{if(!L.length)return;const n=L.reduce((a,p)=>a+(p.env!=null?+p.env:+p.cant||0),0);s+=n;const sp=el('span','mc-c '+cls,p0(n,x));td.append(sp);const ns=L.reduce((a,p)=>a+(+p.sig||0),0);if(ns)td.append(el('small',null,ns<n?ns+' para la sem. siguiente':'sem. siguiente'))};const p0=(n,x)=>x.cap?String(n):fmt(n);add(Q,'q');add(P,'p');if(!td.childNodes.length)td.textContent='·';r.append(td)});
    r.append(el('td','r num mq-t',s?(x.cap?String(s)+' '+(PL[x.envio]||x.envio||''):fmt(s)+' '+(x.und||'')):'—'));t.append(r)});
  const sc=el('div','scroll');sc.append(t);b2.append(sc);c2.append(b2);box.append(c2);
  cp.onclick=()=>{const txt='Pedido de materiales críticos · Tramo VII'+(SW?' · semana '+dl(SW[0])+' a '+dl(SW[1]):'')+'\n'+(lines.length?lines.join('\n'):'Sin pedidos para esta semana.');
    const ok=()=>{cp.textContent='Copiado';setTimeout(()=>cp.textContent='Copiar pedido',1800)};
    try{navigator.clipboard.writeText(txt).then(ok,()=>{const ta=document.createElement('textarea');ta.value=txt;document.body.append(ta);ta.select();try{document.execCommand('copy');ok()}catch(e){}ta.remove()})}catch(e){}};
  v.append(box)}
const MPW='<path d="M21.7 18.6 14 10.9c.8-2 .4-4.4-1.3-6.1C10.9 3 8.3 2.6 6.2 3.6l3.7 3.7-2.6 2.6-3.8-3.7C2.5 8.3 3 10.9 4.8 12.7c1.7 1.7 4.1 2.1 6.1 1.3l7.7 7.7c.3.3.9.3 1.2 0l1.9-1.9c.4-.3.4-.9 0-1.2z"/>';
document.addEventListener('click',e=>{const im=e.target&&e.target.closest&&e.target.closest('.mp-foto img');if(!im)return;const b=document.createElement('div');b.className='mp-lbx';const i=document.createElement('img');i.src=im.src;b.append(i);b.onclick=()=>b.remove();document.body.append(b)});
window.addEventListener('keydown',e=>{if(e.key!=='Escape')return;const b=document.querySelector('.mp-lbx');if(b){b.remove();e.stopImmediatePropagation()}},true);
Object.assign(MPT,{'Cantera':['<path d="M1.5 20.5 8 9l3.5 5.5L15 7l7.5 13.5z"/>','#9a3412'],'Planta':['<path d="M2 21v-9l5.5 3.2V12l5.5 3.2V5h3.5v16zM18 9h3v12h-3z"/>','#4338ca'],'Punto de agua':['<path d="M12 2.5C8.5 8 5.5 11.3 5.5 15a6.5 6.5 0 0 0 13 0c0-3.7-3-7-6.5-12.5z"/>','#0284c7'],'Acopio':['<path d="M1.5 20C4 13.5 8 9 12 9s8 4.5 10.5 11z"/>','#a16207'],'DME':['<path d="M2 21c2.2-4.5 6-7 10-7s7.8 2.5 10 7zM10.5 2h3v5h3L12 12 7.5 7h3z"/>','#57534e'],'Campamento':['<path fill-rule="evenodd" d="M12 3 22.5 21h-21zM12 13l-3.5 8h7z"/>','#059669'],'Descarga':['<path d="M10.5 2h3v8h3.5L12 15.5 7 10h3.5zM3 18h18v3H3z"/>','#ea580c'],'Otro':['<circle cx="12" cy="12" r="5"/>','#475569'],'Planta de concreto':['<path fill-rule="evenodd" d="M3 2h6v11l-3 4-3-4zM11 9h10v12H11zm2 3v2.5h2.5V12zm4 0v2.5h2.5V12zM5 19h2v3H5z"/>','#0f766e'],'Alojamiento':['<path d="M12 2.5 1.5 11H5v10h5.5v-6h3v6H19V11h3.5z"/>','#e11d48']});
const pinSvg=(c,g,s)=>'<svg width="'+Math.round(30*s)+'" height="'+Math.round(40*s)+'" viewBox="0 0 30 40"><path d="M15 38.5S3 24.5 3 15a12 12 0 1 1 24 0c0 9.5-12 23.5-12 23.5z" fill="'+c+'" stroke="#fff" stroke-width="2.5"/><g transform="translate(6 6) scale(.75)" fill="#fff">'+g+'</g></svg>';
const mkBar=(c,p)=>{const q=Math.round(Math.max(0,Math.min(1,p))*100);return 'border-color:'+c+';background:'+(q>=100?c:q<=0?'#fff':'linear-gradient(90deg,'+c+' '+q+'%,#fff '+q+'%)')};
const n1=v=>fmt(v,Number.isInteger(+v)?0:1),cap=s=>s?String(s)[0]+String(s).slice(1).toLowerCase():'',prow=(k,v)=>'<br><span class="mp-k">'+k+':</span> '+v;
const MFRA={corte:'corte',base:'base',imprimacion:'imp',cunetas:'cun'};
function frHoy(){const dd=EST.dia_det||{},co=D((EST.prod&&EST.prod.corte)||EST.fecha_corte),o=[];
  ['corte','base','imprimacion','micro','cunetas'].forEach(id=>{const x=dd[id];if(!x)return;const k=Object.keys(x).sort().pop();if(!k||(co&&days(D(k),co)>4))return;
    const rs=[].concat(...x[k].map(pkm));if(!rs.length)return;const fl=rs.flat();const act=id==='micro'?(x[k].some(t=>/2da/.test(t))?'mp2':'mp1'):MFRA[id];
    o.push({id,act,nom:id==='micro'?'Micropavimento':MACT[act][0],c:MACT[act][1],f:k,a:Math.min(...fl),b:Math.max(...fl),rs,txt:x[k]})});return o}
function renderMapa(){
  if(MAPI){MAPI.remove();MAPI=null}
  const v=$('#view');v.textContent='';const box=el('div');box.style.cssText='display:flex;flex-direction:column;gap:18px';
  const c=card('Tramo VII · km 217+340 – 295+347.77','Mapa con progresivas','elige uno o varios frentes · toca un tramo o un punto para ver el detalle');c.classList.add('mp-card');
  if(!EST.eje){c.append(el('div','empty','Falta el eje del tramo (archivo eje_tramo7.json del motor). Corre ACTUALIZAR_TABLERO.bat.'));box.append(c);v.append(box);return}
  const bar=el('div','mp-bar');bar.append(el('span','mp-lb','Ver:'));
  const chip=(k,t,col)=>{const b=el('button','mp-chip');if(col){const i=el('i');i.style.background=col;b.append(i)}b.append(document.createTextNode(t));b.dataset.v=k;b.setAttribute('aria-pressed',String(MSEL.has(k)));
    b.onclick=()=>{MSEL.has(k)?MSEL.delete(k):MSEL.add(k);sync();drawV(false)};bar.append(b)};
  chip('hoy','Frentes de hoy','var(--navy)');Object.entries(MACT).forEach(([k,[t,col]])=>chip(k,t,col));
  const ba=el('button','mp-chip mp-sec','Todos');ba.onclick=()=>{MSEL.add('hoy');Object.keys(MACT).forEach(k=>MSEL.add(k));sync();drawV(false)};
  const bp=el('button','mp-chip mp-pg','Programado '+(EST.prod?EST.prod.semana:''));bp.setAttribute('aria-pressed',String(MPROG));bp.title='Muestra lo programado de la semana con guiones';bp.onclick=()=>{MPROG=!MPROG;bp.setAttribute('aria-pressed',String(MPROG));drawV(false)};bar.append(bp);
  const bn=el('button','mp-chip mp-sec','Limpiar');bn.onclick=()=>{MSEL.clear();sync();drawV(false)};const bf=el('button','mp-chip mp-sec','Enfocar lo elegido');bf.onclick=()=>drawV(true);bar.append(ba,bn,bf);
  function sync(){bar.querySelectorAll('.mp-chip[data-v]').forEach(x=>x.setAttribute('aria-pressed',String(MSEL.has(x.dataset.v))))}
  const bb=el('div','mp-bar');bb.append(el('span','mp-lb','Fondo:'));
  [['sat','Satélite'],['topo','Relieve'],['no','Sin fondo']].forEach(([k,t])=>{const b=el('button','mp-chip',t);b.dataset.b=k;b.setAttribute('aria-pressed',String(MBASE===k));b.onclick=()=>{setBase(k)};bb.append(b)});
  const gw=el('div','mp-go');const inp=el('input');inp.placeholder='Ir al km (274+500)';const gb=el('button','mp-chip','Ir');const all=el('button','mp-chip mp-sec','Todo el tramo');const fs=el('button','mp-chip','⤢ Pantalla completa');fs.onclick=()=>full(!c.classList.contains('mp-full'));gw.append(inp,gb,all,fs);bb.append(gw);
  function full(on){c.classList.toggle('mp-full',on);document.body.style.overflow=on?'hidden':'';fs.textContent=on?'✕ Salir (Esc)':'⤢ Pantalla completa';if(MAPI)setTimeout(()=>MAPI.invalidateSize(),60)}
  window.__mpFull=full;
  const note=el('div','mp-note');note.hidden=true;
  const md=el('div');md.id='mp-map';const lg=el('div','mp-leg');const ix=el('div','mp-int');const ls=el('div','mp-list');
  c.append(bar,bb,note,md,lg,ix,ls);box.append(c);v.append(box);
  loadLeaflet().then(init).catch(()=>{md.textContent='';md.append(el('div','empty','No se pudo cargar el mapa (sin conexión). Vuelve a intentar con internet.'))});
  let LY=null,BL=null,KM=null,PT=null,okT=0,erT=0;
  function setBase(k){MBASE=k;bb.querySelectorAll('.mp-chip[data-b]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.b===k)));if(!MAPI)return;if(BL){MAPI.removeLayer(BL);BL=null}
    const U={sat:'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',topo:'https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}'}[k];
    if(!U)return;okT=0;erT=0;BL=new (fbt())(U+'?blankTile=false',{maxZoom:19,maxNativeZoom:17,attribution:'Imágenes © Esri'}).addTo(MAPI);BL.bringToBack();
    BL.on('tileload',()=>{okT++;if(okT===1)note.hidden=true});BL.on('tileerror',()=>{if(erT===8&&!okT&&(location.protocol==='file:'||/github\.io$/.test(location.hostname))){note.hidden=false;note.textContent='No carga el fondo satelital: revisa el internet o prueba con Relieve.'}});BL.on('tileerror',()=>{erT++;if(erT>=6&&!okT&&!(location.protocol==='file:'||/github\.io$/.test(location.hostname))){note.hidden=false;note.textContent='Esta página no puede cargar el fondo satelital: se muestra el eje sin fondo. El mapa con satélite está en la página de GitHub.';setBase('no')}})}
  let FBT=null;function fbt(){if(FBT)return FBT;FBT=L.TileLayer.extend({createTile(c,done){const t=L.TileLayer.prototype.createTile.call(this,c,done);t._oc={x:c.x,y:c.y,z:c.z};return t},
    _tileOnError(done,t,e){const o=t._oc,n=(t._fb||0)+1;if(!o||n>4||o.z-n<1)return L.TileLayer.prototype._tileOnError.call(this,done,t,e);t._fb=n;
      const s=1<<n,x=Math.floor(o.x/s),y=Math.floor(o.y/s),T=this.getTileSize(),st=t.style,tp=(o.y-y*s)*T.y,lf=(o.x-x*s)*T.x;
      st.width=T.x*s+'px';st.height=T.y*s+'px';st.marginTop=-tp+'px';st.marginLeft=-lf+'px';st.clip='rect('+tp+'px,'+(lf+T.x)+'px,'+(tp+T.y)+'px,'+lf+'px)';
      t.src=L.Util.template(this._url,{x,y,z:o.z-n})}});return FBT}
  function hatch(){const sv=MAPI&&MAPI.getPane('overlayPane').querySelector('svg');if(!sv||sv.querySelector('#mp-hx'))return;const NS='http://www.w3.org/2000/svg',mk=(t,a)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e};
    const d=mk('defs',{}),p=mk('pattern',{id:'mp-hx',patternUnits:'userSpaceOnUse',width:7,height:7,patternTransform:'rotate(45)'});p.append(mk('rect',{x:0,y:0,width:3,height:7,fill:'#fff','fill-opacity':'.92'}));d.append(p);sv.insertBefore(d,sv.firstChild)}
  function gaps(a,b,dn){const s=dn.map(t=>[Math.min(t[0],t[1]),Math.max(t[0],t[1])]).sort((x,y)=>x[0]-y[0]),o=[];let c=a;s.forEach(([x,y])=>{if(y<=c)return;if(x>c)o.push([c,Math.min(x,b)]);c=Math.max(c,y)});if(c<b)o.push([c,b]);return o.filter(g=>g[1]-g[0]>=5)}
  function zfit(a,b,mx){MAPI.fitBounds(L.latLngBounds(kSeg(Math.max(EJE.k0,a),Math.min(EJE.kf,b))),{padding:[30,30],maxZoom:mx||16})}
  function init(){if(VIEW!=='mapa'||!md.isConnected)return;ejeD();
    MAPI=L.map(md,{zoomControl:true,attributionControl:true});MAPI.fitBounds(L.latLngBounds(EJE.p),{padding:[20,20]});setBase(MBASE);
    const E=EJE;L.polyline(E.p,{color:'#111621',weight:7,opacity:.35,interactive:false}).addTo(MAPI);L.polyline(E.p,{color:'#ffffff',weight:3,opacity:.9,interactive:false}).addTo(MAPI);
    KM=L.layerGroup().addTo(MAPI);LY=L.layerGroup().addTo(MAPI);PT=L.layerGroup().addTo(MAPI);
    MAPI.on('moveend',kms);MAPI.on('zoomend',()=>drawV(false));pts();drawV(!MFOC&&!MEQF);if(MFOC)mfoc();if(MEQF){const q=MEQF;MEQF=null;const i=EQ.indexOf(q),m=EQM[i];if(m){MAPI.setView(m.getLatLng(),16);setTimeout(()=>m.openPopup(),400)}else{const ll=eqLL(q);if(ll)MAPI.setView(ll,15)}}
    gb.onclick=()=>{const m=String(inp.value).match(/(\d{3})\s*\+?\s*(\d{0,3})/);if(!m)return;const k=+m[1]*1000+(+(m[2]||0));if(k<E.k0||k>E.kf){inp.value='';inp.placeholder='Fuera del tramo';return}
      const ll=kLL(k);MAPI.setView(ll,17);L.popup().setLatLng(ll).setContent('<div class="mp-pop"><b>km '+km(k)+'</b>'+gmap(ll)+'</div>').openOn(MAPI)};
    inp.onkeydown=e=>{if(e.key==='Enter')gb.onclick()};all.onclick=()=>MAPI.fitBounds(L.latLngBounds(E.p),{padding:[20,20]})}
  function kms(){if(!KM)return;KM.clearLayers();const z=MAPI.getZoom(),st=z<10?10000:z<11?5000:z<14?1000:z<15?500:z<16?200:100,bd=MAPI.getBounds().pad(.2);
    for(let k=Math.ceil(EJE.k0/st)*st;k<=EJE.kf;k+=st){const ll=kLL(k);if(!bd.contains(ll))continue;const mj=k%1000===0;
      KM.addLayer(L.marker(ll,{icon:L.divIcon({className:'mp-km'+(mj?'':' mp-kc'),html:'<span>'+(mj?String(k/1000):km(k))+'</span>',iconSize:null}),interactive:false,keyboard:false}))}}
  const lanes=()=>MLANE.filter(x=>MSEL.has(x));
  function mpp(){if(!MAPI._loaded)return 0;const c=MAPI.getCenter();return 156543.03392*Math.cos(c.lat*Math.PI/180)/Math.pow(2,MAPI.getZoom())}
  function polyA(P){const la0=P.reduce((s,q)=>s+q[0],0)/P.length*Math.PI/180,X=P.map(q=>q[1]*111320*Math.cos(la0)),Y=P.map(q=>q[0]*110574);let a=0;for(let i=0;i<P.length;i++){const j=(i+1)%P.length;a+=X[i]*Y[j]-X[j]*Y[i]}return Math.abs(a)/2}
  function stkHtml(s){if(!s||!(s.items||[]).length&&!s.nota)return '';return '<div class="mp-stk"><b>Stock</b>'+(s.t?'<small>'+mesc(s.t)+'</small>':'')+'<table>'+(s.items||[]).map(i=>'<tr'+(i.bad?' class="bad"':'')+'><td>'+mesc(i.l)+'</td><td>'+fmt(i.v,i.v%1?2:0)+' '+mesc(i.u||'')+'</td></tr>'+(i.s?'<tr class="s"><td colspan="2">'+mesc(i.s)+'</td></tr>':'')).join('')+'</table>'+(s.nota?'<small'+(s.warn?' class="w"':'')+'>'+mesc(s.nota)+'</small>':'')+'</div>'}
  function pts(){vlDraw();eqDraw();PT.clearLayers();const lo=()=>md.classList.toggle('mp-lo',MAPI.getZoom()<14);lo();if(!MAPI._mpLo){MAPI._mpLo=1;MAPI.on('zoomend',lo);MAPI.on('zoomend moveend layeradd',mpDc);MAPI.on('moveend',()=>{if(JSON.stringify(laneMap())!==LKEY)drawV(false)})}
    (EST.puntos||[]).forEach(p=>{const ll=(p.lat!=null&&p.lon!=null)?[p.lat,p.lon]:(p.km!=null?kOff(p.km,p.lado,30):null);if(!ll)return;const t=MPT[p.tipo]||MPT.Otro,c=t[1];
      const pop='<div class="mp-pop"><b>'+mesc(p.nombre)+'</b><small>'+mesc(p.tipo)+(p.km!=null?' · km '+km(p.km):'')+(p.lado?' · '+mesc(p.lado):'')+'</small>'+(p.cap?prow('Capacidad','<strong>'+mesc(p.cap)+' m³</strong>'):'')+(p.poly&&p.poly.length>2?prow('Área','<strong>≈ '+fmt(polyA(p.poly))+' m²</strong>'):'')+(p.radio&&!p.cap?prow('Área','radio aprox. '+fmt(p.radio)+' m'):'')+(p.nota?'<br><small>'+mesc(p.nota)+'</small>':'')+stkHtml(p.stock)+'<br>'+gmap(ll)+'</div>',ag=/agua/i.test(p.tipo),ac=/acopio/i.test(p.tipo)&&!p.cap,lb=ag?'Agua':ac?(/micro/i.test(p.nombre)?'Acopio micro':'Acopio'):p.nombre,kt=p.cap||ag||ac?'':(p.stock?' <em>· ver stock</em>':'');
      if(p.poly&&p.poly.length>2){const pg=L.polygon(p.poly,{color:c,weight:3,dashArray:'8 5',fillColor:c,fillOpacity:.2}).bindPopup(pop);PT.addLayer(pg);const so=p.poly.reduce((a,q)=>q[0]<a[0]?q:a);
        PT.addLayer(L.marker([so[0],pg.getBounds().getCenter().lng],{icon:L.divIcon({className:'mp-area',html:'<span style="background:'+c+'"><svg width="16" height="16" viewBox="0 0 24 24" fill="#fff">'+t[0]+'</svg><i>'+mesc(p.nombre)+kt+'</i></span>',iconSize:null,popupAnchor:[0,4]}),title:p.nombre}).bindPopup(pop));return}
      if(p.radio){PT.addLayer(L.circle(ll,{radius:p.radio,color:c,weight:2.5,dashArray:'7 5',fillColor:c,fillOpacity:.15}).bindPopup(pop));
        PT.addLayer(L.marker([ll[0]-p.radio/110574,ll[1]],{icon:L.divIcon({className:'mp-area',html:'<span style="background:'+c+'"><svg width="16" height="16" viewBox="0 0 24 24" fill="#fff">'+t[0]+'</svg><i>'+mesc(p.nombre)+kt+'</i></span>',iconSize:null,popupAnchor:[0,4]}),title:p.nombre}).bindPopup(pop));return}
      PT.addLayer(L.marker(ll,{icon:L.divIcon({className:'mp-pt2'+(ag?' mp-sm':''),html:'<div class="mp-pin">'+pinSvg(c,t[0],ag?.7:1)+'</div><span class="mp-ptl'+(ac||ag?' mp-lw':'')+'">'+mesc(lb)+kt+'</span>',iconSize:null,popupAnchor:[0,ag?-26:-36]}),title:p.nombre,riseOnHover:true}).bindPopup(pop))})}
  const bx=el('button','mp-chip mp-pg','Ejecutado '+(EST.prod?EST.prod.semana:''));bx.setAttribute('aria-pressed',String(MSEMV));bx.title='Muestra lo ejecutado esta semana con rayado';bx.onclick=()=>{MSEMV=!MSEMV;bx.setAttribute('aria-pressed',String(MSEMV));drawV(false)};bar.insertBefore(bx,ba);
  let LKEY='',LCK='',LMAP={};
  function visKm(){const bd=MAPI.getBounds();let a=1e9,b=-1e9;for(let i=0;i<EJE.p.length;i+=2){if(bd.contains(EJE.p[i])){const k=EJE.k0+i*EJE.st;if(k<a)a=k;if(k>b)b=k}}return a>b?[EJE.k0,EJE.kf]:[a-300,b+300]}
  function actR(act){if(act==='corte'){const f=EST.frentes.find(x=>x.id==='corte');return (f&&f.zonas||[]).map(z=>[z.desde,z.hasta])}
    if(act==='cun'){const f=EST.frentes.find(x=>x.id==='cunetas');return (f&&f.cu_lista||[]).map(t=>[t.desde,t.hasta])}
    const cp=capa({base:'Base',imp:'Imprim',mp1:'Micropavimento 1ra',mp2:'Micropavimento 2da'}[act]);return cp?[cp.rango||[EJE.k0,EJE.kf]]:[]}
  function laneMap(){if(!MAPI||!MAPI._loaded)return {};const [a,b]=visKm(),ls=lanes().filter(x=>actR(x).some(r=>Math.max(r[0],r[1])>=a&&Math.min(r[0],r[1])<=b));if(ls.length<2)return {};
    const G=10,P=ls.filter(x=>x!=='cun'&&x!=='corte'),o={};P.forEach((x,i)=>o[x]=(i-(P.length-1)/2)*G);let e=P.length?(P.length-1)/2*G:null;
    ['cun','corte'].forEach(x=>{if(ls.includes(x)){e=e==null?0:e+G;o[x]=e}});return o}
  function lanePx(act){const c=MAPI.getCenter(),ck=MAPI.getZoom()+'|'+c.lat.toFixed(5)+','+c.lng.toFixed(5)+'|'+[...MSEL].join();if(ck!==LCK){LCK=ck;LMAP=laneMap();LKEY=JSON.stringify(LMAP)}return LMAP[act]||0}
  function mpDc(){if(!MAPI)return;cancelAnimationFrame(mpDc.f);mpDc.f=requestAnimationFrame(()=>{if(!md.isConnected)return;
    const R=md.getBoundingClientRect(),P=[],own=e=>e.closest('.leaflet-marker-icon'),vis=r=>r.width>0&&r.right>R.left&&r.left<R.right&&r.bottom>R.top&&r.top<R.bottom,
      hit=(r,o,np)=>P.some(q=>q.o!==o&&!(np&&q.pin)&&r.left<q.r.right+2&&r.right>q.r.left-2&&r.top<q.r.bottom+2&&r.bottom>q.r.top-2),
      sh=(r,dx,dy)=>({left:r.left+dx,right:r.right+dx,top:r.top+dy,bottom:r.bottom+dy,width:r.width,height:r.height});
    md.querySelectorAll('.mp-dc').forEach(e=>e.classList.remove('mp-dc'));md.querySelectorAll('.mp-mv').forEach(e=>{e.style.translate='';e.classList.remove('mp-mv')});
    const S=[],bd=MAPI.getBounds().pad(.15),EP=(typeof EJE!=='undefined'&&EJE&&EJE.p)||[];let pv=null;
    for(let i=0;i<EP.length;i++){if(!bd.contains(EP[i])){pv=null;continue}const c=MAPI.latLngToContainerPoint(EP[i]),x=c.x+R.left,y=c.y+R.top;if(pv)S.push([pv[0],pv[1],x,y]);pv=[x,y]}
    const road=r=>{const M=16,A=r.left-M,T=r.top-M,Z=r.right+M,B=r.bottom+M;return S.some(s=>{if(Math.max(s[0],s[2])<A||Math.min(s[0],s[2])>Z||Math.max(s[1],s[3])<T||Math.min(s[1],s[3])>B)return false;
      let t0=0,t1=1;const dx=s[2]-s[0],dy=s[3]-s[1],p=[-dx,dx,-dy,dy],q=[s[0]-A,Z-s[0],s[1]-T,B-s[1]];
      for(let k=0;k<4;k++){if(!p[k]){if(q[k]<0)return false}else{const t=q[k]/p[k];if(p[k]<0){if(t>t1)return false;if(t>t0)t0=t}else{if(t<t0)return false;if(t<t1)t1=t}}}return true})};
    md.querySelectorAll('.mp-pin').forEach(e=>{const r=e.getBoundingClientRect();if(vis(r))P.push({r,o:own(e),pin:1})});
    [['.mp-eq .mp-ptl',1,1],['.mp-fr span',1,0],['.mp-vl span',1,0],['.mp-area span',0,2],['.mp-pt2:not(.mp-eq) .mp-ptl:not(.mp-lw)',0,1],['.mp-ptl.mp-lw',0,3],['.mp-km:not(.mp-kc) span',0,0],['.mp-kc span',0,0]].forEach(([sel,np,mv])=>
      md.querySelectorAll(sel).forEach(e=>{let r=e.getBoundingClientRect();if(!vis(r))return;const o=own(e);
        if(mv){const w=r.width,h=r.height,C=mv===2?[[0,0],[w/2+28,-h-10],[-w/2-28,-h-10],[w/2+28,6],[-w/2-28,6],[0,28]]:
            [[0,0],[-30-w,0],[0,-30],[-30-w,-30],[0,34],[-30-w,34],[-15-w/2,-30],[-15-w/2,44]];
          let b=null;for(const [dx,dy] of C){const q=sh(r,dx,dy);if(hit(q,o,np))continue;if(!road(q)){b=[dx,dy,q];break}if(!b&&mv!==3)b=[dx,dy,q]}
          if(b){if(b[0]||b[1]){e.style.translate=Math.round(b[0])+'px '+Math.round(b[1])+'px';e.classList.add('mp-mv')}P.push({r:b[2],o});return}}
        if(mv===3||hit(r,o,np)){const i=e.parentNode.classList.contains('mp-area')&&e.querySelector('i');if(i){i.classList.add('mp-dc');r=e.getBoundingClientRect()}else{e.classList.add('mp-dc');return}}
        P.push({r,o})}))})}
  let VLL=null,VLP={};const VLD=EST.valorizar||{},VT=(VLD.tramos||[]).filter(t=>t.b>(EST.eje?EST.eje.k0:0)&&t.a<(EST.eje?EST.eje.kfin:1e9));
  const vlCol=t=>/conserv/i.test(t.comp||'')?'#22d3ee':'#facc15',vlP=t=>t.pct!=null?Math.round(t.pct*100)+'%':'',vlC=t=>/conserv/i.test(t.comp||'')?'Conserv. periódica':(t.comp||'Tramo'),
    vlLbl=t=>'Valorizar · '+(/conserv/i.test(t.comp||'')?'CP':/mejor/i.test(t.comp||'')?'Mej.':(t.comp||''))+' '+vlP(t),
    vlMes=(VLD.mes||'').split(' ')[0];
  function vlCov(sg,a,b){const v=sg.map(x=>[Math.max(a,Math.min(x[0],x[1])),Math.min(b,Math.max(x[0],x[1]))]).filter(x=>x[1]>x[0]).sort((x,y)=>x[0]-y[0]);let s=0,c=null;
    v.forEach(x=>{if(!c||x[0]>c[1]){if(c)s+=c[1]-c[0];c=x.slice()}else c[1]=Math.max(c[1],x[1])});if(c)s+=c[1]-c[0];return s}
  function vlAv(t){const o=[],F=id=>(EST.frentes||[]).find(x=>x.id===id)||{};
    (EST.mapa||[]).forEach(c=>{if(/corte/i.test(c.capa))return;const a=Math.max(t.a,c.rango[0]),b=Math.min(t.b,c.rango[1]),L=b-a;if(L<20)return;const tr=c.tramos||[],
      h=vlCov(tr.filter(x=>x[2]==='hecho'||x[2]==='semana'),a,b),p=Math.max(0,vlCov(tr.filter(x=>x[2]!=='pendiente'),a,b)-h),f=Math.max(0,L-h-p);
      o.push({n:c.capa.replace(/\s*\(.*\)/,''),p:h/L,t:[p>=20?'parcial '+n1(p/1000)+' km':'',f>=20?'falta '+n1(f/1000)+' km':''].filter(Boolean).join(' · ')||'completo'})});
    const cu=(F('cunetas').cu_lista||[]).filter(x=>x.desde<t.b&&x.hasta>t.a);
    if(cu.length){const m=cu.reduce((s,x)=>s+(+x.largo||0),0),h=cu.reduce((s,x)=>s+(+x.hecho||0),0);o.push({n:'Cunetas',p:m?h/m:0,t:fmt(h)+' de '+fmt(m)+' m'+(m-h>=1?' · falta '+fmt(m-h)+' m':'')})}
    else o.push({n:'Cunetas',p:null,t:'no hay cunetas en este tramo'});
    const oa=(F('alcantarillas').oa_lista||[]).filter(x=>x.km>=t.a&&x.km<=t.b);
    if(oa.length){const k=oa.filter(x=>/^TERM/i.test(x.estado||'')).length;o.push({n:'Alcantarillas y pases',p:oa.reduce((s,x)=>s+(+x.avance||0),0)/oa.length,t:k+' de '+oa.length+' terminadas'})}
    const mu=(F('muros').muros_lista||[]).filter(x=>x.desde<t.b&&(x.hasta||x.desde)>=t.a);
    if(mu.length){const k=mu.filter(x=>/^TERM/i.test(x.estado||'')).length;o.push({n:'Muros bolsacreto',p:mu.reduce((s,x)=>s+(+x.pct||0),0)/mu.length,t:k+' de '+mu.length+' terminados'})}
    return o}
  function vlPop(t){const av=vlAv(t),col=vlCol(t);
    return '<div class="mp-pop mp-vpop"><b>Valorizar '+mesc(VLD.mes||'')+'</b><small>'+mesc(vlC(t)+' · avance '+vlP(t)+(t.sector?' · Sector '+t.sector:''))+'</small>'+
      prow('Tramo','km '+km(t.a)+' → km '+km(t.b)+' · <strong>'+fmt((t.b-t.a)/1000,3)+' km</strong>')+(t.obs?prow('Observación',mesc(t.obs)):'')+
      (t.fecha?prow('Culmina',/^\d{4}-/.test(t.fecha)?fdm(D(t.fecha)):mesc(t.fecha)):'')+(t.nota?'<br><small>'+mesc(t.nota)+'</small>':'')+
      '<div class="mp-vh">Avance en el tramo</div>'+av.map(r=>'<div class="mp-vr"><span>'+mesc(r.n)+'</span>'+(r.p!=null?'<b>'+Math.round(r.p*100)+'%</b><i><u style="width:'+Math.round(Math.max(0,Math.min(1,r.p))*100)+'%;background:'+(r.p>=.999?'#16a34a':col)+'"></u></i>':'<b>—</b><i></i>')+'<small>'+mesc(r.t)+'</small></div>').join('')+'</div>'}
  function vlDraw(){if(!MAPI)return;if(!VLL||VLL._map!==MAPI)VLL=L.layerGroup().addTo(MAPI);VLL.clearLayers();VLP={};if(!MVAL)return;
    VT.forEach((t,i)=>{const a=Math.max(t.a,EJE.k0),b=Math.min(t.b,EJE.kf);if(b<=a)return;const s=kSeg(a,b),col=vlCol(t),mid=kLL((a+b)/2);
      const pl=L.polyline(s,{color:col,weight:24,opacity:.55,lineCap:'butt'}).bindPopup(vlPop(t),{maxWidth:330});VLL.addLayer(pl);pl.bringToBack();
      const ol=L.polyline(s,{color:'#111621',weight:30,opacity:.35,lineCap:'butt',interactive:false});VLL.addLayer(ol);ol.bringToBack();VLP[i]=pl;
      VLL.addLayer(L.marker(mid,{icon:L.divIcon({className:'mp-vl',html:'<span style="--c:'+col+'">'+mesc(vlLbl(t))+'</span>',iconSize:null}),zIndexOffset:500,riseOnHover:true,title:'km '+km(t.a)+' → km '+km(t.b)}).on('click',()=>pl.openPopup(mid)))})}
  function vlFit(){const B=[];VT.forEach(t=>B.push(...kSeg(Math.max(t.a,EJE.k0),Math.min(t.b,EJE.kf))));if(B.length)MAPI.fitBounds(L.latLngBounds(B),{padding:[30,30]})}
  const bv=el('button','mp-chip');bv.innerHTML='<i style="background:#facc15"></i>Valorizar '+mesc(vlMes)+(VT.length?'<b class="mp-cnt mp-cnv">'+VT.length+'</b>':'');bv.title='Resalta los tramos a valorizar del mes';bv.setAttribute('aria-pressed',String(MVAL));
  bv.onclick=()=>{MVAL=!MVAL;bv.setAttribute('aria-pressed',String(MVAL));vlDraw();legend();if(MVAL&&MAPI)vlFit()};if(VT.length)bar.insertBefore(bv,ba);
  if(VT.length){const vc=card('Valorización','Tramos a valorizar — '+(VLD.mes||'')+' ('+VT.length+')','toca un tramo para verlo resaltado en el mapa con su avance');const lv=el('div','mp-list');
    VT.forEach((t,i)=>{const av=vlAv(t).filter(r=>r.p!=null),lo=av.length?av.reduce((m,r)=>r.p<m.p?r:m):null,b=el('button');b.style.setProperty('--c',vlCol(t)==='#facc15'?'#ca8a04':'#0891b2');
      b.append(el('b',null,vlC(t)+' '+vlP(t)+(t.sector?' · Sector '+t.sector:'')),el('small',null,'km '+km(t.a)+' → '+km(t.b)+' · '+fmt((t.b-t.a)/1000,3)+' km'+(t.fecha?' · culmina '+(/^\d{4}-/.test(t.fecha)?fdm(D(t.fecha)):t.fecha):'')),
        el('small',null,[t.obs||'',lo&&lo.p<.999?'lo más atrasado: '+lo.n+' '+Math.round(lo.p*100)+'%':(av.length?'todo completo':'')].filter(Boolean).join(' · ')));
      b.onclick=()=>{if(!MVAL){MVAL=true;bv.setAttribute('aria-pressed','true');vlDraw();legend()}const pl=VLP[i];if(pl&&MAPI){MAPI.fitBounds(pl.getBounds(),{padding:[40,40],maxZoom:16});
        setTimeout(()=>pl.openPopup(kLL((Math.max(t.a,EJE.k0)+Math.min(t.b,EJE.kf))/2)),350)}md.scrollIntoView({behavior:'smooth',block:'center'})};lv.append(b)});
    vc.append(lv);box.append(vc)}
  let EQL=null;const EQ=(EST.equipos||[]).filter(q=>!/^operativo$/i.test((q.estado||'').trim())),EQM={};
  const eqCol=q=>/reparaci|falla/i.test(q.estado||'')?'#d97706':'#dc2626';
  const be=el('button','mp-chip');be.innerHTML='<i style="background:#dc2626"></i>Equipos malogrados'+(EQ.length?'<b class="mp-cnt">'+EQ.length+'</b>':'');be.setAttribute('aria-pressed',String(MEQ));
  be.onclick=()=>{MEQ=!MEQ;be.setAttribute('aria-pressed',String(MEQ));eqDraw();legend()};bar.insertBefore(be,ba);
  function eqLL(q){if(q.lat!=null&&q.lon!=null)return [q.lat,q.lon];if(q.km!=null)return kOff(q.km,q.lado,25);
    if(q.lugar){const n=String(q.lugar).toLowerCase(),p=(EST.puntos||[]).find(x=>x.nombre.toLowerCase().includes(n)||n.includes(x.nombre.toLowerCase()));if(p){const c=p.lat!=null&&p.lon!=null?[p.lat,p.lon]:(p.km!=null?kOff(p.km,p.lado,30):null);return c&&[c[0]+.0006,c[1]]}}return null}
  function eqPop(q){const h=D(EST.fecha_corte||(EST.prod&&EST.prod.corte)),dd=q.fecha&&h?Math.max(0,days(D(q.fecha),h)):null,u=[q.km!=null?'km '+km(q.km)+(q.lado?' · '+q.lado:''):'',q.lugar||''].filter(Boolean).join(' · ');
    return '<div class="mp-pop"><b>'+mesc((q.equipo||'Equipo')+(q.codigo?' '+q.codigo:''))+'</b><small>'+mesc(q.frente||'')+'</small>'+prow('Falla','<strong>'+mesc(q.falla)+'</strong>')+prow('Ubicación',mesc(u||'—'))+
      (q.fecha?prow('Desde',fdm(D(q.fecha))+(dd!=null?' · <strong>'+dd+' día'+(dd===1?'':'s')+(/falla/i.test(q.estado||'')?' con la falla':' parado')+'</strong>':'')):'')+(q.resp?prow('Responsable',mesc(q.resp)):'')+prow('Estado','<strong style="color:'+eqCol(q)+'">'+mesc(q.estado||'Inoperativo')+'</strong>')+
      (q.obs?'<br><small>'+mesc(q.obs)+'</small>':'')+(q.foto?'<div class="mp-foto"><img src="'+q.foto+'" alt="Foto del equipo"><small>toca la foto para ampliarla</small></div>':'')+'</div>'}
  function eqDraw(){if(!MAPI)return;if(!EQL||EQL._map!==MAPI)EQL=L.layerGroup().addTo(MAPI);EQL.clearLayers();if(!MEQ)return;const usd={};
    EQ.forEach((q,i)=>{let ll=eqLL(q);if(!ll)return;const kk=ll[0].toFixed(3)+','+ll[1].toFixed(3);usd[kk]=(usd[kk]||0)+1;if(usd[kk]>1)ll=[ll[0]+(usd[kk]-1)*.00045,ll[1]];
      const m=L.marker(ll,{icon:L.divIcon({className:'mp-pt2 mp-eq',html:'<div class="mp-pin">'+pinSvg(eqCol(q),MPW,1)+'</div><span class="mp-ptl">'+mesc((q.equipo||'Equipo')+(q.codigo?' '+q.codigo:''))+'</span>',iconSize:null,popupAnchor:[0,-36]}),title:q.equipo||'',riseOnHover:true,zIndexOffset:1000}).bindPopup(eqPop(q),{maxWidth:300});
      m.on('popupopen',e=>{const im=e.popup.getElement()&&e.popup.getElement().querySelector('.mp-foto img');if(im&&!im.complete)im.onload=()=>e.popup.update()});
      EQL.addLayer(m);EQM[i]=m})}
  if(EQ.length){const ec=card('Equipos','Equipos malogrados ('+EQ.length+')','toca un equipo para verlo en el mapa con su foto');const lst=el('div','mp-list');
    EQ.forEach((q,i)=>{const b=el('button');b.style.setProperty('--c',eqCol(q));b.append(el('b',null,(q.equipo||'Equipo')+(q.codigo?' '+q.codigo:'')),el('small',null,(q.frente?q.frente+' · ':'')+q.falla),el('small',null,[q.km!=null?'km '+km(q.km):(q.lugar||''),q.fecha?'desde '+fdm(D(q.fecha)):'',q.estado||'Inoperativo'].filter(Boolean).join(' · ')));
      b.onclick=()=>{if(!MEQ){MEQ=true;be.setAttribute('aria-pressed','true');eqDraw();legend()}const m=EQM[i];if(m&&MAPI){MAPI.setView(m.getLatLng(),17);setTimeout(()=>m.openPopup(),300)}md.scrollIntoView({behavior:'smooth',block:'center'})};lst.append(b)});
    ec.append(lst);box.append(ec)}
  function rotK(k){if(!MAPI._loaded)return 0;const p1=MAPI.latLngToLayerPoint(kLL(Math.max(EJE.k0,k-15))),p2=MAPI.latLngToLayerPoint(kLL(Math.min(EJE.kf,k+15)));let g=Math.atan2(p2.y-p1.y,p2.x-p1.x)*180/Math.PI;if(g>90)g-=180;if(g<-90)g+=180;return Math.round(g)}
  const STY={hecho:{weight:6,opacity:1},lado:{weight:7,opacity:1,dashArray:'1 10',lineCap:'round'},prog:{weight:7,opacity:1,dashArray:'14 8'},sem:{weight:9,opacity:1},pend:{weight:8,opacity:1}};
  function seg(act,a,b,sty,col,pop,xo){if(Math.abs(b-a)<1)return;const P=offPts(kSeg(a,b),(lanePx(act)+(xo||0))*mpp());
    if(sty==='sem'&&!MSEMV)return;const S=STY[sty];LY.addLayer(L.polyline(P,{color:'#111621',weight:S.weight+3,opacity:.6,lineCap:S.lineCap||'butt',dashArray:S.dashArray,interactive:false}));
    const l=L.polyline(P,Object.assign({color:col,lineCap:'butt'},S));if(pop)l.bindPopup('<div class="mp-pop">'+pop+'</div>');LY.addLayer(l);
    if(sty==='sem')LY.addLayer(L.polyline(P,{color:'url(#mp-hx)',weight:S.weight,opacity:1,lineCap:'butt',interactive:false}));
    if(sty==='pend')LY.addLayer(L.polyline(P,{color:'#ffffff',weight:3,opacity:.95,lineCap:'butt',interactive:false}))}
  const pendPop=(nom,a,b)=>'<b>'+mesc(nom)+' · pendiente</b>km '+km(a)+' → '+km(b)+' <small>('+fmt(Math.abs(b-a))+' m)</small>';
  function semDD(id,act,B){const x=(EST.dia_det||{})[id],P=EST.prod||{};if(SEM!==0||!x||!P.lunes)return;const nom=MACT[act][0],col=MACT[act][1];
    Object.keys(x).filter(k=>k>=P.lunes&&(!P.corte||k<=P.corte)).sort().forEach(k=>x[k].forEach(t=>pkm(t).forEach(r=>{seg(act,r[0],r[1],'sem',col,'<b>'+mesc(nom)+' · ejecutado '+fdm(D(k))+'</b>'+mesc(t));B.push(r[0],r[1])})))}
  const capa=n=>(EST.mapa||[]).find(x=>x.capa.startsWith(n));
  const SEMN=()=>EST.prod?EST.prod.semana:'semana';
  function drawCapa(act,cp,fid,filt,B,R){if(!cp)return;const [nom,col]=MACT[act];
    const rg=cp.rango||[EJE.k0,EJE.kf];{const BH=act==='imp'?((capa('Base')||{tramos:[]}).tramos.filter(t=>t[2]==='hecho')):[];gaps(Math.min(rg[0],rg[1]),Math.max(rg[0],rg[1]),cp.tramos.filter(t=>t[2]==='hecho'||t[2]==='parcial'||(MPROG&&t[2]==='semana'))).forEach(g=>{if(!BH.length)return seg(act,g[0],g[1],'pend',col,pendPop(nom,g[0],g[1]));const np=gaps(g[0],g[1],BH);np.forEach(q=>seg(act,q[0],q[1],'pend',col,pendPop(nom,q[0],q[1])));gaps(g[0],g[1],np).forEach(q=>{seg(act,q[0],q[1],'pend',col,'<b>Imprimación · lista para imprimar</b>Base terminada, falta imprimar<br>km '+km(q[0])+' → '+km(q[1])+' <small>('+fmt(Math.abs(q[1]-q[0]))+' m)</small>');LY.addLayer(L.polyline(offPts(kSeg(q[0],q[1]),lanePx(act)*mpp()),{color:'#FDE047',weight:4,opacity:1,lineCap:'butt',interactive:false}))})})}
    cp.tramos.filter(t=>t[2]!=='semana').forEach(t=>{const lado=t[2]==='parcial',pend=t[2]==='pendiente';if(pend)return;seg(act,t[0],t[1],lado?'lado':'hecho',col,'<b>'+mesc(nom)+' · '+(lado?'un solo lado':pend?'pendiente':'hecho')+'</b>km '+km(t[0])+' → '+km(t[1])+' <small>('+fmt(Math.abs(t[1]-t[0]))+' m)</small>')});
    if(MPROG)cp.tramos.filter(t=>t[2]==='semana').forEach(t=>{seg(act,t[0],t[1],'prog',col,'<b>'+mesc(nom)+' · programado '+mesc(SEMN())+'</b>km '+km(t[0])+' → '+km(t[1]));B.push(t[0],t[1]);R.push({act,t:'programado',a:Math.min(t[0],t[1]),b:Math.max(t[0],t[1])})});
    const f=EST.frentes.find(x=>x.id===fid);if(f&&f.mapa_sem&&SEM===0)(f.mapa_sem.filas||[]).filter(r=>!filt||filt(r.capa)).forEach(r=>r.tramos.filter(t=>t[2]!=='antes').forEach(t=>{seg(act,t[0],t[1],'sem',col,'<b>'+mesc(r.capa)+'</b>Ejecutado '+mesc(t[2])+'<br>km '+km(t[0])+' → '+km(t[1])+' <small>('+fmt(Math.abs(t[1]-t[0]))+' m)</small>');B.push(t[0],t[1])}))}
  function drawV(fit){if(!MAPI)return;hatch();LY.clearLayers();ls.textContent='';const B=[],R=[];
    if(MSEL.has('base'))drawCapa('base',capa('Base'),'base',null,B,R);
    if(MSEL.has('imp'))drawCapa('imp',capa('Imprim'),'imprimacion',null,B,R);
    if(MSEL.has('mp1'))drawCapa('mp1',capa('Micropavimento 1ra'),'micro',n=>/1ra/.test(n),B,R);
    if(MSEL.has('mp2'))drawCapa('mp2',capa('Micropavimento 2da'),'micro',n=>/2da/.test(n),B,R);
    if(MSEL.has('corte')){const col=MACT.corte[1],f=EST.frentes.find(x=>x.id==='corte'),ZN=(f&&f.zonas||[]),PR=MPROG?(capa('Corte')||{tramos:[]}).tramos.filter(t=>t[2]==='semana'):[];
      const stz=z=>{const e=String(z.estado||'').toUpperCase();return e.startsWith('TERM')?'hecho':e.includes('PROCESO')?'lado':'pend'};
      const isM=z=>/MSR|mejoramiento/i.test((z.zona||'')+' '+(z.trabajo||''));
      ZN.forEach(z=>{const st=stz(z),col=isM(z)?'#8B4513':MACT.corte[1],xo=isM(z)?-11:0;
        if(st==='pend'){gaps(Math.min(z.desde,z.hasta),Math.max(z.desde,z.hasta),PR).forEach(g=>seg('corte',g[0],g[1],'pend',col,pendPop(z.zona+' · '+(z.trabajo||''),g[0],g[1])+(z.falta!=null?'<br>falta '+fmt(z.falta)+' m³':''),xo));B.push(z.desde,z.hasta);return}
        seg('corte',z.desde,z.hasta,st,col,'<b>'+mesc(z.zona)+' · '+mesc(z.trabajo)+'</b>km '+km(z.desde)+' → '+km(z.hasta)+' · '+mesc(z.lado||'')+'<br>'+mesc(z.estado)+(z.falta!=null?' · falta '+fmt(z.falta)+' m³':'')+(z.nota?'<br><small>'+mesc(z.nota)+'</small>':''),xo);if(st!=='hecho')B.push(z.desde,z.hasta)});
      const busy=ZN.filter(z=>stz(z)!=='pend').map(z=>[z.desde,z.hasta]);
      PR.forEach(t=>{const a=Math.min(t[0],t[1]),b=Math.max(t[0],t[1]);gaps(a,b,busy).forEach(g=>seg('corte',g[0],g[1],'prog',col,'<b>Corte · programado '+mesc(SEMN())+'</b>km '+km(g[0])+' → '+km(g[1])));R.push({act:'corte',t:'programado',a,b})});semDD('corte','corte',B);const fb=EST.frentes.find(x=>x.id==='base'),CYR=[{nom:'Chilques',a:285630,b:286220,cor:340.56,rep:475.02},{nom:'Zona urbana Puquio',a:294890,b:295347.77,cor:475.53,rep:475.53}];CYR.forEach(z=>{const L0=z.b-z.a,es=((fb&&fb.espesores)||[]).find(r=>Math.abs(r.desde-z.a)<30&&r.e_total>=18),fa=es?Math.min(L0,es.falta):L0,he=Math.max(0,L0-fa),st=fa<=0?'hecho':he>0?'lado':'pend',pop='<b>Corte y reemplazo 18 cm · '+mesc(z.nom)+'</b>km '+km(z.a)+' → '+km(z.b)+prow('Longitud',fmt(L0)+' m')+prow('Volumen de corte',fmt(z.cor,2)+' m³')+prow('Reemplazo con base 18 cm',fmt(z.rep,2)+' m³')+prow('Base colocada',fmt(he)+' m · falta '+fmt(fa)+' m');seg('corte',z.a,z.b,st,'#BE123C',pop,11);LY.addLayer(L.marker(kLL((z.a+z.b)/2),{icon:L.divIcon({className:'mp-vl',html:'<span style="--c:#FECDD3">Corte y reemplazo 18 cm · '+fmt(L0)+' m · '+fmt(z.cor)+' m³</span>',iconSize:null}),zIndexOffset:450}).bindPopup('<div class="mp-pop">'+pop+'</div>'));B.push(z.a,z.b)})}
    if(MSEL.has('cun')){const col=MACT.cun[1],f=EST.frentes.find(x=>x.id==='cunetas');(f&&f.cu_lista||[]).forEach(t=>{const xo=/^IZQ/i.test(t.lado||'')?-12:/^DER/i.test(t.lado||'')?12:0,col=/^DER/i.test(t.lado||'')?'#14B8A6':MACT.cun[1],e=String(t.estado).toUpperCase(),st=e.startsWith('TERM')?'hecho':e.includes('PROCESO')?'lado':'pend',pf=e.startsWith('TERM')?0:(t.panos_falta||0);
        if(st==='pend')return seg('cun',t.desde,t.hasta,'pend',col,'<b>Cuneta '+mesc(t.id)+' · '+(/^IZQ/i.test(t.lado||'')?'lado izquierdo':/^DER/i.test(t.lado||'')?'lado derecho':mesc(t.lado||''))+' · pendiente</b>km '+km(t.desde)+' → '+km(t.hasta)+'<br>Faltan '+fmt(t.falta||0)+' m'+(t.panos!=null?' ('+fmt(pf)+' paños)':''),xo);
        seg('cun',t.desde,t.hasta,st,col,'<b>Cuneta '+mesc(t.id)+' · '+(/^IZQ/i.test(t.lado||'')?'lado izquierdo':/^DER/i.test(t.lado||'')?'lado derecho':mesc(t.lado||''))+'</b>km '+km(t.desde)+' → '+km(t.hasta)+'<br>Hecho '+fmt(t.hecho||0)+' de '+fmt(t.largo||0)+' m · faltan '+fmt(t.falta||0)+' m'+(t.panos!=null?' ('+fmt(pf)+' paños)':''),xo);if(st==='lado')B.push(t.desde,t.hasta)});semDD('cunetas','cun',B)}
    if(MSEL.has('alc')){const f=EST.frentes.find(x=>x.id==='alcantarillas');(f&&f.oa_lista||[]).forEach(o=>{if(o.km==null)return;const EL=['ent','sal','emb','dis'],NM={ent:'Cabezal entrada',sal:'Cabezal salida',emb:'Emboquillado',dis:'Disipador'};
        const falta=EL.filter(k=>o[k]===0),todo=!falta.length&&EL.some(k=>o[k]===1),e=String(o.estado||'').toUpperCase(),ap=EL.filter(k=>o[k]!=null),p=todo||e.startsWith('TERM')?1:ap.length?ap.filter(k=>o[k]===1).length/ap.length:0;
        const mp=mpp()||1,ang=rotK(o.km)+90,w=Math.round(Math.max(26,Math.min(70,(o.largo||8)/mp)));
        const ll=kLL(o.km);const m=L.marker(ll,{icon:L.divIcon({className:'mp-oa',html:(/complementaria/i.test((o.tipo||'')+' '+(o.clase||''))?'<span style="width:15px;height:15px;transform:translate(-50%,-50%) rotate(45deg);'+mkBar('#831843',p)+'"></span>':'<span style="width:'+w+'px;height:11px;transform:translate(-50%,-50%) rotate('+ang+'deg);'+mkBar(MACT.alc[1],p)+'"></span>'),iconSize:null}),title:o.cod});
        m.bindPopup('<div class="mp-pop"><b>'+mesc(o.cod)+'</b><small>'+mesc(o.tipo)+'</small>'+prow('Progresiva','km '+km(o.km))+(o.largo?prow('Longitud','<strong>'+n1(o.largo)+' m</strong>'):'')+'<br>'+ap.map(k=>(o[k]===1?'✓ ':'○ ')+NM[k]).join('<br>')+prow('Avance',fmt(p*100)+'%')+prow('Estado',mesc(o.estado)+(o.proy?' · proy. '+fdm(D(o.proy)):''))+'<br>'+gmap(ll)+'</div>');LY.addLayer(m);if(!todo)B.push(o.km)})}
    if(MSEL.has('mur')){const f=EST.frentes.find(x=>x.id==='muros');(f&&f.muros_lista||[]).forEach(o=>{if(o.desde==null)return;const e=String(o.estado||'').toUpperCase(),a=o.desde,b=o.hasta||o.desde,k0=(a+b)/2,p=e.startsWith('TERM')?1:(o.pct||0);
        const mp=mpp()||1,ang=rotK(k0),w=Math.round(Math.max(28,Math.min(90,(o.largo||Math.abs(b-a)||15)/mp)));
        const ll=kOff(k0,o.lado,17*mp);const m=L.marker(ll,{icon:L.divIcon({className:'mp-mu',html:'<span style="width:'+w+'px;height:12px;transform:translate(-50%,-50%) rotate('+ang+'deg);'+mkBar(MACT.mur[1],p)+'"></span>',iconSize:null}),title:o.cod});
        m.bindPopup('<div class="mp-pop"><b>Muro '+mesc(o.cod)+'</b><small>'+mesc(o.comp||'')+(o.sector?' · sector '+mesc(o.sector):'')+'</small>'+prow('Progresiva','km '+km(a)+' → '+km(b))+prow('Lado',mesc(cap(o.lado)))+prow('Longitud','<strong>'+n1(o.largo||0)+' m</strong>')+prow('Altura','<strong>'+n1(o.alto||0)+' m</strong>')+prow('Bolsas',fmt(o.hechas||0)+' de '+fmt(o.meta||0)+' ('+fmt(p*100)+'%)')+prow('Estado',mesc(o.estado))+(o.obs?'<br><small>'+mesc(o.obs)+'</small>':'')+'<br>'+gmap(ll)+'</div>');LY.addLayer(m);if(!e.startsWith('TERM'))B.push(o.desde)})}
    const H=frHoy();
    if(MSEL.has('hoy')){H.forEach(h=>{h.rs.forEach(r=>{const P=offPts(kSeg(r[0],r[1]),lanePx(h.act)*mpp());LY.addLayer(L.polyline(P,{color:'#111621',weight:14,opacity:.85,interactive:false}));
          const l=L.polyline(P,{color:h.c,weight:9,opacity:1});l.bindPopup('<div class="mp-pop"><b>'+mesc(h.nom)+' · '+fdm(D(h.f))+'</b>'+h.txt.map(mesc).join('<br>')+'</div>');LY.addLayer(l)});
        LY.addLayer(L.marker(kLL((h.a+h.b)/2),{icon:L.divIcon({className:'mp-fr',html:'<span style="background:'+h.c+'">'+mesc(h.nom)+'</span>',iconSize:null}),interactive:false}));B.push(h.a,h.b);
        const bt=el('button');bt.style.setProperty('--c',h.c);bt.append(el('b',null,h.nom),el('small',null,fdm(D(h.f))+' · km '+km(h.a)+' → '+km(h.b)));bt.onclick=()=>{zfit(h.a-150,h.b+150,17);MAPI.getContainer().scrollIntoView({behavior:'smooth',block:'center'})};ls.append(bt)});
      H.forEach(h=>R.push({act:h.act,t:'hoy',a:h.a,b:h.b,nom:h.nom}))}
    if(fit){if(B.length)zfit(Math.min(...B)-300,Math.max(...B)+300);else MAPI.fitBounds(L.latLngBounds(EJE.p),{padding:[20,20]})}
    kms();legend();cruces(R)}
  function cruces(R){ix.textContent='';const lb=x=>(x.nom||MACT[x.act][0])+' '+(x.t==='hoy'?'hoy':'programado');
    if(R.length<2){if(MSEL.size>1)ix.append(el('p',null,'Prende "Frentes de hoy" o el botón "Programado" para ver si los frentes se cruzan.'));return}
    const O=[];for(let i=0;i<R.length;i++)for(let j=i+1;j<R.length;j++){const x=R[i],y=R[j];if(x.act===y.act)continue;const g=Math.max(x.a,y.a)-Math.min(x.b,y.b);if(g<=500)O.push({x,y,g})}
    O.sort((p,q)=>p.g-q.g);ix.append(el('h3',null,O.length?'Frentes que se cruzan o están a menos de 500 m':'Sin cruces: ningún frente elegido está a menos de 500 m de otro'));
    O.slice(0,12).forEach(o=>{const bt=el('button',o.g<0?'x':'c');bt.append(el('b',null,o.g<0?'se cruzan '+fmt(-o.g)+' m':'a '+fmt(o.g)+' m'),el('span',null,lb(o.x)+' km '+km(o.x.a)+' → '+km(o.x.b)+'  ·  '+lb(o.y)+' km '+km(o.y.a)+' → '+km(o.y.b)));
      bt.onclick=()=>{zfit(Math.min(o.x.a,o.y.a)-200,Math.max(o.x.b,o.y.b)+200,17);MAPI.getContainer().scrollIntoView({behavior:'smooth',block:'center'})};ix.append(bt)})}
  function legend(){lg.textContent='';const sw=(col,sty)=>{const s=STY[sty]||{};return '<svg width="30" height="12"><line x1="3" y1="6" x2="27" y2="6" style="stroke:'+col+'" stroke-width="'+Math.min(s.weight||5,8)+'"'+(s.dashArray?' stroke-dasharray="'+s.dashArray+'"':'')+(s.lineCap==='round'?' stroke-linecap="round"':'')+'/>'+(sty==='pend'?'<line x1="3" y1="6" x2="27" y2="6" style="stroke:#fff" stroke-width="3"/>':'')+'</svg>'};
    const it=(h,t)=>{const s=el('span');s.innerHTML=h;s.append(document.createTextNode(t));lg.append(s)};
    const sel=Object.keys(MACT).filter(k=>MSEL.has(k));sel.forEach(k=>it('<b class="'+(k==='mur'?'mp-sq':'mp-dot')+'" style="background:'+MACT[k][1]+'"></b>',MACT[k][0]));
    if(MSEL.has('hoy'))it(sw('#111621','sem'),'Frentes de hoy');
    if(sel.some(k=>MLANE.includes(k))){it(sw('var(--ink)','hecho'),'hecho (continua)');if(MSEMV)it('<b class="mp-hx"></b>','ejecutado '+SEMN()+' (rayado)');it(sw('var(--ink)','lado'),'en proceso / un solo lado (puntos)');if(MPROG)it(sw('var(--ink)','prog'),'programado '+SEMN()+' (guiones)');it(sw('var(--ink)','pend'),'falta hacer (doble línea)')}
    if(MSEL.has('alc')||MSEL.has('mur')){it('<b class="mp-mk" style="background:var(--ink)"></b>','terminado');it('<b class="mp-mk" style="background:linear-gradient(90deg,var(--ink) 40%,#fff 40%)"></b>','relleno = avance');it('<b class="mp-mk" style="background:#fff"></b>','falta');if(MSEL.has('mur'))it('','· muro: barra al lado de la vía');if(MSEL.has('alc'))it('','· alcantarilla y pase de agua: barra rosada que cruza la vía');if(MSEL.has('alc'))it('<b class="mp-mk" style="width:10px;height:10px;transform:rotate(45deg);background:#831843;border-color:#831843"></b>','obra complementaria: rombo vino (disipador, emboquillado)')}
    if(MSEL.has('imp'))it('<b class="mp-mk" style="width:16px;height:5px;border-radius:2px;background:#FDE047;border-color:'+MACT.imp[1]+';border-width:2px"></b>','imprimación lista para imprimar: base terminada (centro amarillo)');if(MSEL.has('corte')){it('<b class="mp-mk" style="width:16px;height:5px;border-radius:2px;background:'+MACT.corte[1]+';border-color:'+MACT.corte[1]+'"></b>','corte de talud / ensanche (verde limón)');it('<b class="mp-mk" style="width:16px;height:5px;border-radius:2px;background:#8B4513;border-color:#8B4513"></b>','mejoramiento de subrasante (café, al costado del corte)');it('<b class="mp-mk" style="width:16px;height:5px;border-radius:2px;background:#BE123C;border-color:#BE123C"></b>','corte y reemplazo 18 cm (rojo, con etiqueta de longitud y volumen)')}if(MSEL.has('cun')){it('<b class="mp-mk" style="width:16px;height:5px;border-radius:2px;background:'+MACT.cun[1]+';border-color:'+MACT.cun[1]+'"></b>','cuneta izquierda (verde, a la izquierda del eje)');it('<b class="mp-mk" style="width:16px;height:5px;border-radius:2px;background:#14B8A6;border-color:#14B8A6"></b>','cuneta derecha (turquesa, a la derecha del eje)');it('','· izquierda y derecha mirando hacia donde crece el km')}
    if(lanes().length>1)it('','  · cada frente va en su propio carril al lado del eje');
    Object.entries(MPT).filter(([k])=>(EST.puntos||[]).some(p=>p.tipo===k)).forEach(([k,[g,c]])=>it(pinSvg(c,g,.5),k));
    if(MEQ&&(EST.equipos||[]).some(q=>!/^operativo$/i.test((q.estado||'').trim())))it(pinSvg('#dc2626',MPW,.5),'equipo malogrado');
    if(MVAL&&EST.valorizar&&(EST.valorizar.tramos||[]).length)[...new Set(EST.valorizar.tramos.map(t=>/conserv/i.test(t.comp||'')?'#22d3ee|valorizar conserv. periódica':'#facc15|valorizar mejoramiento'))].forEach(x=>{const [c,t]=x.split('|');it('<svg width="30" height="12"><line x1="3" y1="6" x2="27" y2="6" stroke="#111621" stroke-width="12" opacity=".35"/><line x1="3" y1="6" x2="27" y2="6" stroke="'+c+'" stroke-width="9" opacity=".85"/></svg>',t)})}
}
(function(){const s=document.createElement('style');s.textContent=".frt{display:flex;align-items:center;gap:8px 14px;flex-wrap:wrap}.frt h2{margin:0}.mp-fbtn{display:inline-flex;align-items:center;gap:7px;font:inherit;font-size:13px;font-weight:600;padding:5px 13px 5px 10px;min-height:34px;border-radius:999px;border:1px solid var(--navy);background:var(--navy-s);color:var(--navy);cursor:pointer;white-space:nowrap}.mp-fbtn small{font-family:var(--f-mono,monospace);font-weight:500;font-size:12px;opacity:.85}.mp-fbtn:hover{background:var(--navy);color:#fff}.mp-fbtn:focus-visible{outline:2px solid var(--navy);outline-offset:2px}.mp-foc{animation:mpf 1.1s ease-in-out 5}@keyframes mpf{50%{opacity:.3}}";document.head.append(s)})();
let MFOC=null,MFOL=null;const MFACT={corte:'corte',base:'base',imprimacion:'imp',micro:'mp1',cunetas:'cun',alcantarillas:'alc',muros:'mur'};
function mapTgt(f){const R=[],P=[];let when=null;const ok=r=>r.filter(x=>x[0]>=KM_A-1000&&x[0]<=KM_B+1000&&x[1]>=KM_A-1000&&x[1]<=KM_B+1000);
  const hy=(typeof frHoy==='function'?frHoy():[]).find(o=>o.id===f.id);if(hy){R.push(...ok(hy.rs));when=hy.f}
  if(!R.length&&f.donde)R.push(...ok(pkm(String(f.donde))));
  if(!R.length&&f.oa_lista)f.oa_lista.filter(o=>/proceso/i.test(o.estado||'')&&o.km).forEach(o=>R.push([o.km,o.km]));
  if(!R.length&&f.muros_lista)f.muros_lista.filter(o=>/proceso/i.test(o.estado||'')||(o.pct>0&&o.pct<1)).forEach(o=>o.desde&&R.push([o.desde,o.hasta||o.desde]));
  let nx=false;if(!R.length&&f.muros_lista){const q=f.muros_lista.filter(o=>!/termin/i.test(o.estado||'')&&o.desde).sort((a,b)=>String(a.fin||'9').localeCompare(String(b.fin||'9')))[0];if(q){R.push([q.desde,q.hasta||q.desde]);nx=true}}
  const PM={planta:/planta de suelos santa cruz/i,canteras:/cantera san pedro/i};
  if(!R.length&&PM[f.id])(EST.puntos||[]).filter(p=>PM[f.id].test(p.nombre)).forEach(p=>P.push(p));
  if(!R.length&&!P.length){const dd=(EST.dia_det||{})[f.id];if(dd){const k=Object.keys(dd).sort().pop();if(k){const rs=ok([].concat(...dd[k].map(pkm)));if(rs.length){R.push(...rs);when=k}}}}
  if(!R.length&&!P.length&&f.donde){(String(f.donde).match(/\d{3}\+\d{3}/g)||[]).forEach(x=>{const k=+x.slice(0,3)*1000+ +x.slice(4);if(k>=KM_A-1000&&k<=KM_B+1000)R.push([k,k])})}
  if(!R.length&&!P.length)return null;
  const N=R.map(([a,b])=>[Math.min(a,b),Math.max(a,b)]),ks=N.flat().concat(P.filter(p=>p.km!=null).map(p=>p.km));
  const lo=ks.length?Math.min(...ks):null,hi=ks.length?Math.max(...ks):null;
  const pts=N.length>1&&N.every(r=>r[1]-r[0]<20);
  return {R:N,P,when,nx,lbl:lo==null?'':pts?'km '+km(N[0][0])+' y '+(N.length-1)+' más':(hi-lo<20?'km '+km(lo):'km '+km(lo)+' – '+km(hi))+(nx?' · siguiente':'')}}
function mapBtn(f){const T=mapTgt(f);if(!T)return null;const b=el('button','mp-fbtn');b.type='button';b.title='Ver dónde está trabajando el frente';
  b.innerHTML='<svg width="15" height="15" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7z" fill="currentColor"/><circle cx="12" cy="9" r="2.6" fill="#fff"/></svg>';
  b.append(el('span',null,'Ver en el mapa'));if(T.lbl)b.append(el('small',null,T.lbl));
  b.onclick=()=>{const act=f.id==='micro'?(((EST.dia_det||{}).micro&&JSON.stringify((EST.dia_det||{}).micro).includes('2da'))?'mp2':'mp1'):MFACT[f.id];
    MFOC=Object.assign({id:f.id,nom:f.nombre,cap:((EST.recursos||{})[f.id]||{}).encargado||null,col:(act&&MACT[act])?MACT[act][1]:'#C55A11'},T);MSEL.add('hoy');if(act&&MACT[act])MSEL.add(act);
    if(VIEW==='mapa'&&MAPI)mfoc();else go('mapa')};return b}
function mfoc(){const F=MFOC;MFOC=null;if(!F||!MAPI||!EJE)return;if(MFOL)MAPI.removeLayer(MFOL);MFOL=L.layerGroup().addTo(MAPI);const B=[],lines=[];let c0=null;
  F.R.forEach(([a,b])=>{a=Math.max(EJE.k0,a);b=Math.min(EJE.kf,b);if(b<a)return;
    if(b-a<30){const ll=kLL((a+b)/2);MFOL.addLayer(L.circleMarker(ll,{radius:13,color:'#fff',weight:3,fillColor:F.col,fillOpacity:.9,className:'mp-foc'}));B.push(ll);c0=c0||ll;lines.push('km '+km(a))}
    else{const P=kSeg(a,b);MFOL.addLayer(L.polyline(P,{color:'#fff',weight:15,opacity:.95,interactive:false}));MFOL.addLayer(L.polyline(P,{color:F.col,weight:9,opacity:1,className:'mp-foc'}));B.push(...P);c0=c0||kLL((a+b)/2);lines.push('km '+km(a)+' → '+km(b)+' <small>('+fmt(b-a)+' m)</small>')}});
  F.P.forEach(p=>{const ll=(p.lat!=null&&p.lon!=null)?[p.lat,p.lon]:(p.km!=null?kLL(p.km):null);if(!ll)return;MFOL.addLayer(L.circleMarker(ll,{radius:15,color:'#fff',weight:3,fillColor:F.col,fillOpacity:.55,className:'mp-foc'}));B.push(ll);c0=c0||ll;lines.push(mesc(p.nombre)+(p.km!=null?' · km '+km(p.km):''))});
  if(!B.length)return;if(B.length===1)MAPI.setView(B[0],15);else MAPI.fitBounds(L.latLngBounds(B),{padding:[70,70],maxZoom:16});
  const html='<div class="mp-pop"><b>'+mesc(F.nom)+'</b>'+(F.cap?'<small>Capataz: '+mesc(F.cap)+'</small>':'')+'<div style="margin-top:4px">'+(F.nx?'Siguiente: ':'')+lines.join('<br>')+'</div>'+(F.when?'<small>Trabajo del '+fdm(D(F.when))+'</small><br>':'')+gmap(c0)+'<br><a href="#'+F.id+'">← Volver al frente</a></div>';
  setTimeout(()=>{if(MAPI)L.popup({maxWidth:300}).setLatLng(c0).setContent(html).openOn(MAPI)},350)}
(function(){const s=document.createElement('style');s.textContent=".eqm-ov{position:fixed;inset:0;z-index:10040;background:rgba(10,12,18,.55);display:flex;align-items:center;justify-content:center;padding:16px}.eqm{background:var(--panel,#fff);color:var(--ink);border-radius:12px;max-width:540px;width:100%;max-height:92vh;overflow:auto;box-shadow:0 10px 40px rgba(0,0,0,.35);padding:18px 20px 16px}.eqm-h{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}.eqm-h h3{margin:2px 0 0;font-size:19px}.eqm-x{font:inherit;font-size:20px;line-height:1;border:0;background:none;color:var(--muted);cursor:pointer;padding:4px 6px}.eqm-g{display:grid;grid-template-columns:auto 1fr;gap:7px 14px;margin:14px 0 4px;font-size:14px}.eqm-g dt{color:var(--muted)}.eqm-g dd{margin:0;font-weight:600}.eqm-big{display:flex;gap:10px;margin-top:12px}.eqm-k{flex:1;border:1px solid var(--line);border-radius:8px;padding:8px 12px;background:var(--sunk)}.eqm-k span{display:block;font-size:10.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);font-weight:600}.eqm-k b{font-family:var(--f-disp);font-size:22px}.eqm-k.bad b{color:var(--bad)}.eqm-k.warn b{color:var(--warn)}.eqm img{display:block;width:100%;border-radius:8px;margin-top:12px;cursor:zoom-in}.eqm-nf{margin-top:12px;font-size:12.5px;color:var(--muted)}.eqm-a{display:flex;gap:8px;justify-content:flex-end;margin-top:14px}.rc-tb tr.eqr{cursor:pointer}.rc-tb tr.eqr:hover td{background:var(--sunk)}.mp-fbtn.eqv{min-height:28px;padding:3px 11px;font-size:12px}";document.head.append(s)})();
let MEQF=null;
function eqDet(q){const h=D(EST.fecha_corte||(EST.prod&&EST.prod.corte)),dd=q.fecha&&h?Math.max(0,days(D(q.fecha),h)):null,fal=/reparaci|falla/i.test(q.estado||''),st=q.estado||'Inoperativo';
  const ov=el('div','eqm-ov'),bx=el('div','eqm');bx.setAttribute('role','dialog');bx.setAttribute('aria-modal','true');const close=()=>{ov.remove();document.removeEventListener('keydown',esc)},esc=e=>{if(e.key==='Escape')close()};
  const hd=el('div','eqm-h'),hl=el('div');hl.append(el('div','eyebrow',q.frente||'Equipo'),el('h3',null,(q.equipo||'Equipo')+(q.codigo?' '+q.codigo:'')));const x=el('button','eqm-x','✕');x.title='Cerrar';x.onclick=close;hd.append(hl,x);bx.append(hd);
  const bg=el('div','eqm-big');const k1=el('div','eqm-k '+(fal?'warn':'bad'));k1.append(el('span',null,'Estado'),el('b',null,st));bg.append(k1);
  if(dd!=null){const k2=el('div','eqm-k '+(fal?'warn':'bad'));k2.append(el('span',null,fal?'Días con la falla':'Días inoperativo'),el('b',null,String(dd)));bg.append(k2)}bx.append(bg);
  const g=el('dl','eqm-g');const row=(a,b)=>{if(b==null||b==='')return;g.append(el('dt',null,a),el('dd',null,String(b)))};
  row('Falla',q.falla);row('Desde',q.fecha?fd(q.fecha):null);row('Ubicación',[q.km!=null?'km '+km(q.km)+(q.lado?' · '+q.lado:''):'',q.lugar||''].filter(Boolean).join(' · '));
  row('Responsable',q.resp);row('Operativo desde',q.fecha_op?fd(q.fecha_op):null);row('Observación',q.obs);bx.append(g);
  if(q.foto){const im=el('img');im.src=q.foto;im.alt='Foto del equipo';im.onclick=()=>{const lb=el('div','mp-lbx');const i2=el('img');i2.src=q.foto;lb.append(i2);lb.onclick=()=>lb.remove();document.body.append(lb)};bx.append(im)}else bx.append(el('div','eqm-nf','Sin foto.'));
  const ac=el('div','eqm-a');const bm=el('button','mp-fbtn');bm.innerHTML='<svg width="15" height="15" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7z" fill="currentColor"/><circle cx="12" cy="9" r="2.6" fill="#fff"/></svg>';bm.append(el('span',null,'Ver en el mapa'));
  bm.onclick=()=>{close();MEQF=q;MEQ=true;if(VIEW==='mapa')render();else go('mapa')};ac.append(bm);bx.append(ac);
  ov.append(bx);ov.onclick=e=>{if(e.target===ov)close()};document.addEventListener('keydown',esc);document.body.append(ov);x.focus()}
(function(){const s=document.createElement('style');s.textContent=".sm-rc{display:flex;align-items:stretch;gap:0;flex-wrap:wrap;margin-top:12px}.sm-n{flex:1;min-width:150px;border:1px solid var(--line);border-left:4px solid var(--c,var(--line));border-radius:8px;padding:10px 12px;background:var(--panel,#fff)}.sm-n .eyebrow{margin-bottom:2px}.sm-n b{display:block;font-size:15px}.sm-n .f{font-family:var(--f-mono,monospace);font-size:13px;margin-top:4px}.sm-n small{display:block;color:var(--muted);font-size:12px;margin-top:2px}.sm-a{display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:54px;color:var(--muted);font-size:11.5px;text-align:center;padding:0 4px}.sm-a i{font-style:normal;font-size:18px;line-height:1}.sm-a.bad{color:var(--bad);font-weight:700}.sm-d{list-style:none;margin:10px 0 0;padding:0;display:flex;flex-direction:column;gap:8px}.sm-d li{display:grid;grid-template-columns:auto 1fr;gap:4px 12px;border:1px solid var(--line);border-radius:8px;padding:9px 12px;background:var(--panel,#fff)}.sm-d .dot{width:10px;height:10px;border-radius:50%;margin-top:5px;background:var(--muted)}.sm-d .bad .dot,.sm-d li.bad .dot{background:var(--bad)}.sm-d li.warn .dot{background:var(--warn)}.sm-d li.ok .dot{background:var(--ok)}.sm-d .t{font-weight:600}.sm-d .t span{color:var(--muted);font-weight:500}.sm-d .x{grid-column:2;color:var(--muted);font-size:13px}.sm-lk td.w{text-align:center;min-width:74px}.sm-lk td.w span{display:block;height:16px;border-radius:4px;background:var(--navy-s);border:1px solid var(--navy)}.sm-lk td.w span.fin{background:var(--navy);color:#fff;font-size:10.5px;line-height:15px;font-weight:600}.sm-lk td.w span.late{background:var(--bad-s);border-color:var(--bad);color:var(--bad)}.sm-lk td.w span.late.fin{background:var(--bad);color:#fff}.sm-lk td small{display:block;color:var(--muted);font-size:11.5px}";document.head.append(s)})();
function renderSem(){const v=$('#view');v.textContent='';const box=viewHead('Mi semana');
  const H=D(EST.fecha_corte),F={},G={};EST.frentes.forEach(f=>F[f.id]=f);(EST.gantt||[]).forEach(g=>G[g.id]=g);
  const nx=new Date(H);nx.setDate(nx.getDate()+(((8-nx.getDay())%7)||7));const sab=new Date(nx);sab.setDate(sab.getDate()+5);
  const isoW=d=>{const t=new Date(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate()));const n=t.getUTCDay()||7;t.setUTCDate(t.getUTCDate()+4-n);const y=new Date(Date.UTC(t.getUTCFullYear(),0,1));return Math.ceil(((t-y)/864e5+1)/7)};
  const RXS=((typeof RX!=='undefined'&&RX)||[]).filter(r=>r.estado!=='Levantada');
  const EQ=(EST.equipos||[]).filter(q=>!/^operativo$/i.test((q.estado||'').trim()));const EQP=EQ.filter(q=>!/reparaci|falla/i.test(q.estado||''));
  const fin=id=>F[id]&&F[id].fin?D(F[id].fin):null;const nm=id=>F[id]?F[id].nombre:id;
  const FS=EST.frentes.filter(f=>f.fin).sort((a,b)=>a.fin<b.fin?1:-1);const last=FS[0];
  const c=el('section','card');const h=el('div','fhead');const l=el('div');l.append(el('div','eyebrow','Semana S-'+isoW(nx)+' · lun '+fdm(nx)+' a sáb '+fdm(sab)),el('h2',null,'Mi semana: qué decidir y qué cuidar'));h.append(l,el('div','eyebrow','Datos al '+fd(EST.fecha_corte)));c.append(h);
  const ks=el('div','kstrip');const k=(lab,val,sub,cls)=>{const d=el('div','k '+(cls||''));d.append(el('div','eyebrow',lab),el('div','v',val),el('div','s',sub||''));ks.append(d)};
  k('Cierre proyectado del tramo',last?fd(last.fin):'—',last?'lo marca '+last.nombre:'','acc');
  const rojos=EST.frentes.filter(f=>f.estado==='bad');k('Frentes en rojo',String(rojos.length),rojos.map(f=>f.nombre.split(' ')[0]).join(' · '),rojos.length?'bad':'');
  const sf=RXS.filter(r=>!r.fecha).length;k('Restricciones abiertas',String(RXS.length),sf?sf+' sin fecha compromiso':'todas con fecha',sf?'bad':'');
  k('Equipos parados',String(EQP.length),EQ.length-EQP.length?(EQ.length-EQP.length)+' más trabajan con falla':'',EQP.length?'bad':'');
  const pp=EST.kpi&&EST.kpi.ppc_ult;k('PPC (plan cumplido)',pp!=null?Math.round(pp*100)+' %':'—',EST.kpi&&EST.kpi.ppc_sem?'semana '+EST.kpi.ppc_sem+' · meta 80 %':'',pp!=null&&pp<0.8?'bad':'');
  c.append(ks);box.append(c);
  // ruta crítica
  const c2=el('section','card');const b2=el('div','card-b');b2.append(el('div','eyebrow','Cada frente necesita que el anterior le deje cancha'),el('h3',null,'Ruta crítica del pavimento'));
  const rc=el('div','sm-rc');const CH=['corte','base','imprimacion','micro'].filter(id=>F[id]);
  CH.forEach((id,i)=>{const f=F[id];if(i){const a=fin(CH[i-1]),b=fin(id);const g=a&&b?days(a,b):null;const ar=el('div','sm-a'+(g!=null&&g<3?' bad':''));ar.append(el('i',null,'→'),document.createTextNode(g!=null?(g>=0?'+':'')+g+' d':''));if(g!=null&&g<0)ar.append(el('div',null,'antes que el anterior: no puede'));ar.title='días entre el fin de '+nm(CH[i-1])+' y el fin de '+f.nombre;rc.append(ar)}
    const n=el('div','sm-n');n.style.setProperty('--c','var(--'+(f.estado==='bad'?'bad':f.estado==='warn'?'warn':'ok')+')');
    const mt=f.meta_fin?days(D(f.meta_fin),D(f.fin)):null;
    n.append(el('div','eyebrow',Math.round((f.avance||0)*100)+' % hecho'),el('b',null,f.nombre),el('div','f','termina '+(f.fin?fd(f.fin):'—')),el('small',null,(f.ritmo||'')+(mt>0?' · +'+mt+' d sobre la meta':'')));
    n.style.cursor='pointer';n.onclick=()=>go(id);rc.append(n)});
  b2.append(rc);const cr0=CH[0]&&F[CH[0]];if(cr0&&cr0.estado==='bad')b2.append(el('p','muted','El corte manda: cada día que se atrasa el corte se corre la base, el riego de liga y el micro del Sector XV.'));c2.append(b2);box.append(c2);
  // decisiones
  const L=[];const add=(sev,fr,t,x)=>L.push({sev,fr,t,x});
  EST.frentes.forEach(f=>{if(f.meta_fin&&f.fin&&f.fin>f.meta_fin)add('bad',f.nombre,'termina el '+fd(f.fin)+', '+days(D(f.meta_fin),D(f.fin))+' días después de la meta ('+fd(f.meta_fin)+')','Reforzar recursos o reprogramar con la supervisión.')});
  const R=EST.recursos||{};Object.keys(R).forEach(id=>(R[id].equipos||[]).concat(R[id].personal||[]).forEach(x=>{const a=+x.n||0,b=x.nec!=null?+x.nec:a;if(b>a)add('bad',nm(id),(b-a>1?'faltan ':'falta ')+(b-a)+' '+x.d.toLowerCase()+' (hay '+a+' de '+b+')',x.obs||'')}));
  EQP.forEach(q=>{const dd=q.fecha?days(D(q.fecha),H):null;add(dd>14?'bad':'warn',q.frente||'Equipo',(q.equipo||'')+(q.codigo?' '+q.codigo:'')+' parado'+(dd!=null?' hace '+dd+(dd===1?' día':' días'):''),'Falla: '+(q.falla||'—'))});
  const MC=EST.matcrit&&EST.matcrit.items||[];MC.forEach(x=>{const p=x.pedir;if(p&&p.cant&&p.antes&&D(p.antes)<=nx)add(x.dias!=null&&x.dias<3?'bad':'warn',x.frente||x.nombre,'pedir '+(p.env?p.env+' '+(x.envio||'envío')+(p.env>1?(/r$/.test(x.envio||'')?'es':'s'):''):fmt(p.cant)+' '+(x.und||''))+' de '+x.nombre+(p.antes<=EST.fecha_corte?' ya':' antes del '+fd(p.antes)),'Entrega: '+(x.destino||'—')+(x.dias!=null?' · el stock alcanza '+n1(x.dias)+' días':''))});
  EST.frentes.forEach(f=>((f.prod&&f.prod.kpis)||[]).forEach(q=>{if(q.bad&&/dosis/i.test(q.l||''))add('bad',f.nombre,'calidad: '+q.l.toLowerCase()+' '+n1(q.v)+' '+(q.u||''),q.s||'')}));
  EST.frentes.forEach(f=>{if(f.ult){const dd=days(D(f.ult),H);if(dd>3)add('warn',f.nombre,'sin parte diario desde el '+fd(f.ult)+' ('+dd+' días)','Pedir el parte al capataz: sin parte el tablero no refleja el avance.')}});
  const byF={};RXS.filter(r=>!r.fecha).forEach(r=>{byF[r.frente]=(byF[r.frente]||0)+1});const nsf=Object.values(byF).reduce((a,b)=>a+b,0);if(nsf)add('warn','Todos los frentes',nsf+' restricciones sin fecha compromiso','Asignar responsable y fecha en la reunión semanal: '+Object.entries(byF).sort((a,b)=>b[1]-a[1]).map(([id,n])=>(F[id]?F[id].nombre.split(' ')[0]:id)+' '+n).join(' · '));
  const c3=el('section','card');const b3=el('div','card-b');b3.append(el('div','eyebrow',L.length+' puntos · primero lo rojo'),el('h3',null,'Decisiones de esta semana'));
  const ul=el('ul','sm-d');L.sort((a,b)=>(a.sev==='bad'?0:1)-(b.sev==='bad'?0:1)).forEach(d=>{const li=el('li',d.sev);li.append(el('span','dot'));const t=el('div','t');t.append(el('span',null,d.fr+' · '),document.createTextNode(d.t));li.append(t);if(d.x)li.append(el('div','x',d.x));ul.append(li)});
  if(!L.length)ul.append(el('li','ok','Sin decisiones pendientes.'));b3.append(ul);c3.append(b3);box.append(c3);
  // plan 4 semanas
  const WK=[0,1,2,3].map(i=>{const a=new Date(nx);a.setDate(a.getDate()+7*i);const b=new Date(a);b.setDate(b.getDate()+5);return [a,b]});
  const c4=el('section','card');const b4=el('div','card-b');b4.append(el('div','eyebrow','Lookahead · próximas 4 semanas'),el('h3',null,'Qué frentes trabajan y cuándo terminan'));
  const t=el('table','rc-tb sm-lk');const th=el('tr');th.append(el('th',null,'Frente'));WK.forEach(([a])=>th.append(el('th','r','S-'+isoW(a)+' · '+fdm(a))));th.append(el('th','r','Termina'),el('th','r','Restricciones'));t.append(th);
  EST.frentes.filter(f=>f.fin).sort((a,b)=>(a.fin<b.fin?-1:1)).forEach(f=>{const r=el('tr');const g=G[f.id];const td0=el('td');td0.append(el('b',null,f.nombre));if(g)td0.append(el('small',null,g.frente.split(' · ').slice(1).join(' · ')));r.append(td0);
    const ff=D(f.fin),late=f.meta_fin&&f.fin>f.meta_fin;
    WK.forEach(([a,b])=>{const td=el('td','w');if(ff>=a){const sp=el('span',(ff<=b?'fin':'')+(late?' late':''));if(ff<=b)sp.textContent=fdm(ff);td.append(sp)}r.append(td)});
    r.append(el('td','r num'+(late?' late':''),fd(f.fin)+(late?' (+'+days(D(f.meta_fin),ff)+' d)':'')));
    const ro=RXS.filter(x=>x.frente===f.id);const tr=el('td','r');tr.textContent=ro.length?String(ro.length):'·';if(ro.length)tr.title=ro.map(x=>'• '+x.texto).join('\n');r.append(tr);
    r.style.cursor='pointer';r.onclick=()=>go(f.id);t.append(r)});
  b4.append(t);b4.append(el('p','muted',(EST.escenario||'')));c4.append(b4);box.append(c4);
  v.append(box)}
const PLAN={inicio:'2026-11-30',reunion:'domingo',
 sem:[['S-49','2026-11-30'],['S-50','2026-12-07'],['S-51','2026-12-14'],['S-52','2026-12-21'],['S-53','2026-12-28'],['S-01','2027-01-04'],['S-02','2027-01-11'],['S-03','2027-01-18'],['S-04','2027-01-25']],
 fr:[
  {id:'corte',nom:'Corte y ensanche XV',und:'m³',falta:3226,av0:0.522,meta:[1300,1300,626],cond:'1 excavadora + volquetes de eliminación; DME definido'},
  {id:'base',nom:'Base estabilizada',und:'ml',falta:11268,av0:0.8556,meta:[3000,4000,4268],cond:'Detrás del corte · planta de suelos a 600–700 ml/día'},
  {id:'imprimacion',nom:'Imprimación',und:'ml',falta:36076,av0:0.7688,meta:[9000,8000,8000,8000,3076],cond:'Detrás de la base, por lados'},
  {id:'micro',nom:'Micropavimento',und:'ml',falta:38796,av0:0.6645,meta:[6000,8000,8000,8000,8796],cond:'Detrás de la imprimación · agregado y emulsión CQS'},
  {id:'alcantarillas',nom:'Alcantarillas y pases',und:'cabezales',falta:24,av0:0.6364,meta:[10,10,4],cond:'Liberar cortes y ensanches'},
  {id:'muros',nom:'Muros bolsacreto',und:'bolsas',falta:4168,av0:0.2094,meta:[600,600,600,600,600,600,568],cond:'1 frente a 100 bolsas/día'},
  {id:'cunetas',nom:'Cunetas',und:'m',falta:9336,av0:0.5819,meta:[1200,1200,1200,1200,1200,1200,1200,936],cond:'1 cuadrilla a 200 m/día · con 2da cuadrilla termina en S-53'}],
 real:{'S-48':{corte:0.522,base:0.8556,imprimacion:0.7688,micro:0.6645,alcantarillas:0.6364,muros:0.2094,cunetas:0.5819}}};
(function(){const s=document.createElement('style');s.textContent=".pl-k{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}.pl-k>div{border:1px solid var(--line);border-radius:8px;padding:8px 14px;min-width:140px;background:var(--sunk)}.pl-k span{display:block;font-size:10.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;font-weight:600}.pl-k b{display:block;font-family:var(--f-disp);font-size:24px;font-weight:700;line-height:1.2}.pl-k small{display:block;font-size:11.5px;color:var(--muted)}.pl-k .bad b{color:var(--bad)}.pl-k .ok b{color:var(--ok)}.pl-k .warn b{color:var(--warn)}.pl-svg{width:100%;height:auto;display:block}.pl-svg text{font:11px var(--f-body,sans-serif);fill:var(--muted)}.pl-lg{display:flex;gap:18px;font-size:12px;color:var(--muted);margin:6px 0 0}.pl-lg i{display:inline-block;width:18px;height:3px;vertical-align:3px;margin-right:6px}.pl-tb{width:100%;border-collapse:collapse;font-size:12.5px}.pl-tb th{font-size:10.5px;color:var(--muted);font-weight:600;text-transform:uppercase;letter-spacing:.04em;padding:6px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}.pl-tb th:first-child,.pl-tb td:first-child{text-align:left}.pl-tb td{padding:7px 6px;border-bottom:1px solid var(--line2);text-align:right;font-family:var(--f-mono);white-space:nowrap}.pl-tb td:first-child{font-family:var(--f-body);white-space:normal;min-width:170px}.pl-tb td:first-child b{display:block;font-weight:600;color:var(--ink);cursor:pointer}.pl-tb td:first-child small{display:block;color:var(--muted);font-size:11px}.pl-tb td.cur{background:var(--navy-s);font-weight:700}.pl-tb td.fin{box-shadow:inset -3px 0 0 var(--navy)}.pl-tb td.nil{color:var(--line)}.pl-tb th.cur{color:var(--navy)}.pl-sm{display:inline-block;padding:2px 8px;border-radius:10px;font-size:11.5px;font-weight:600;font-family:var(--f-body)}.pl-sm.ok{background:var(--ok-s);color:var(--ok)}.pl-sm.warn{background:var(--warn-s);color:var(--warn)}.pl-sm.bad{background:var(--bad-s);color:var(--bad)}.pl-n{font-size:12px;color:var(--muted);margin-top:10px;line-height:1.5}.pl-sc{overflow-x:auto}";document.head.append(s)})();
function renderPlan(){
  const v=$('#view');v.textContent='';const kp=$('#kpis');if(kp)kp.style.display='none';
  const DD=s=>new Date(s+'T00:00:00'),fd=s=>{const d=DD(s);return String(d.getDate()).padStart(2,'0')+'/'+String(d.getMonth()+1).padStart(2,'0')};
  const add=(s,n)=>{const d=DD(s);d.setDate(d.getDate()+n);return d.toISOString().slice(0,10)};
  const corte=(EST&&EST.fecha_corte)||PLAN.inicio;
  const hoy=new Date(Date.now()-5*3600e3).toISOString().slice(0,10);let wi=PLAN.sem.findIndex(([,l])=>hoy>=l&&hoy<=add(l,6));if(wi<0)wi=hoy<PLAN.sem[0][1]?-1:PLAN.sem.length;
  const FR=PLAN.fr.map(f=>{const tot=f.falta/(1-f.av0);const ef=(EST.frentes||[]).find(x=>x.id===f.id);let acc=0;const cum=f.meta.map(m=>acc+=m);
    const finW=f.meta.length-1;return Object.assign({},f,{tot,ef,cum,finW,finD:add(PLAN.sem[finW][1],5),avHoy:ef?ef.avance:f.av0})});
  const glob=a=>a.reduce((s,x)=>s+x,0)/a.length;
  const N=PLAN.sem.length,prog=[glob(FR.map(f=>f.av0))];
  for(let i=0;i<N;i++)prog.push(glob(FR.map(f=>Math.min(1,1-(f.falta-(f.cum[Math.min(i,f.cum.length-1)]))/f.tot))));
  const realPts=[];const rk=Object.keys(PLAN.real);
  [['S-48']].concat(PLAN.sem).forEach(([s],i)=>{if(PLAN.real[s])realPts.push([i,glob(FR.map(f=>PLAN.real[s][f.id]))])});
  const hoyAv=glob(FR.map(f=>f.avHoy));const hoyX=Math.max(0,Math.min(N,(DD(corte)-DD('2026-11-29'))/864e5/7));
  if(hoyX>realPts[realPts.length-1][0]+0.01)realPts.push([hoyX,hoyAv]);
  const progHoy=(()=>{const i=Math.floor(hoyX),t=hoyX-i;return prog[Math.min(i,N)]+(prog[Math.min(i+1,N)]-prog[Math.min(i,N)])*t})();
  const desv=hoyAv-progHoy;
  // cabecera
  const c0=card('Plan de cierre · desde el lunes '+fd(PLAN.inicio),'Curva S y metas por semana','Reunión de planificación: '+PLAN.reunion+' · cierre de semana y PPC');
  const b0=el('div','card-b');const k=el('div','pl-k');
  const kp_=(l,val,s,cl)=>{const d=el('div',cl||null);d.append(el('span',null,l),el('b',null,val),el('small',null,s));k.append(d)};
  const fins=FR.reduce((m,f)=>f.finD>m?f.finD:m,'');
  kp_('Avance físico real',fmt(hoyAv*100,1)+' %','al '+fd(corte),null);
  kp_('Avance programado',fmt(progHoy*100,1)+' %','según el plan a la fecha',null);
  kp_('Desviación',(desv>=0?'+':'')+fmt(desv*100,1)+' pts',desv>=-0.005?'en plan':'detrás del plan',desv>=-0.005?'ok':desv>-0.02?'warn':'bad');
  const fb=FR.find(f=>f.id==='base'),fm=FR.find(f=>f.id==='micro');
  kp_('Fin base (plan)',fd(fb.finD),PLAN.sem[fb.finW][0]);kp_('Fin micropavimento (plan)',fd(fm.finD),PLAN.sem[fm.finW][0]);kp_('Cierre del tramo (plan)',fd(fins),'lo marca cunetas');
  b0.append(k);c0.append(b0);v.append(c0);
  // curva S
  const c1=card('Indicador','Curva S · avance físico del Tramo VII','promedio del avance de los 7 frentes · sin montos');const b1=el('div','card-b');
  const Wd=760,H=270,L=44,R=16,T=14,B=34,ymin=Math.floor(Math.min(prog[0],hoyAv)*10)/10-0.05,ymax=1;
  const X=i=>L+(Wd-L-R)*i/N,Y=p=>T+(H-T-B)*(1-(p-ymin)/(ymax-ymin));
  let g='<svg class="pl-svg" viewBox="0 0 '+Wd+' '+H+'" role="img" aria-label="Curva S programado frente a real">';
  for(let p=Math.ceil(ymin*10)/10;p<=1.0001;p+=0.1){g+='<line x1="'+L+'" x2="'+(Wd-R)+'" y1="'+Y(p)+'" y2="'+Y(p)+'" stroke="var(--line2)"/><text x="'+(L-6)+'" y="'+(Y(p)+4)+'" text-anchor="end">'+Math.round(p*100)+'%</text>'}
  ['S-48'].concat(PLAN.sem.map(s=>s[0])).forEach((s,i)=>{g+='<text x="'+X(i)+'" y="'+(H-12)+'" text-anchor="middle"'+(i===wi+1?' style="fill:var(--navy);font-weight:700"':'')+'>'+s+'</text>'});
  if(wi>=0&&wi<N)g+='<rect x="'+X(wi)+'" y="'+T+'" width="'+(X(wi+1)-X(wi))+'" height="'+(H-T-B)+'" fill="var(--navy-s)" opacity=".55"/>';
  g+='<polyline fill="none" stroke="var(--muted)" stroke-width="2.5" stroke-dasharray="6 4" points="'+prog.map((p,i)=>X(i)+','+Y(p)).join(' ')+'"/>';
  prog.forEach((p,i)=>{g+='<circle cx="'+X(i)+'" cy="'+Y(p)+'" r="3" fill="var(--muted)"><title>'+(i?PLAN.sem[i-1][0]:'S-48')+' programado '+fmt(p*100,1)+'%</title></circle>'});
  g+='<polyline fill="none" stroke="var(--navy)" stroke-width="3" points="'+realPts.map(([i,p])=>X(i)+','+Y(p)).join(' ')+'"/>';
  realPts.forEach(([i,p])=>{g+='<circle cx="'+X(i)+'" cy="'+Y(p)+'" r="4.5" fill="var(--navy)"><title>real '+fmt(p*100,1)+'%</title></circle>'});
  const lp=realPts[realPts.length-1];g+='<text x="'+(X(lp[0])+8)+'" y="'+(Y(lp[1])+16)+'" style="fill:var(--navy);font-weight:700">'+fmt(lp[1]*100,1)+'%</text>';
  g+='<text x="'+(X(N)-4)+'" y="'+(Y(prog[N])+18)+'" text-anchor="end">'+fmt(prog[N]*100,0)+'%</text></svg>';
  const sv=el('div');sv.innerHTML=g;b1.append(sv);
  const lg=el('div','pl-lg');lg.innerHTML='<span><i style="background:var(--navy)"></i>Real (se registra cada domingo)</span><span><i style="background:repeating-linear-gradient(90deg,var(--muted) 0 6px,transparent 6px 10px)"></i>Programado</span>';b1.append(lg);
  c1.append(b1);v.append(c1);
  // metas por semana
  const c2=card('Plan semanal','Metas por frente y semana','la columna resaltada es la semana en curso · la barra azul marca la semana en que termina');const b2=el('div','card-b pl-sc');
  const t=el('table','pl-tb');const th=el('tr');th.append(el('th',null,'Frente'));PLAN.sem.forEach(([s,l],i)=>{const h=el('th',i===wi?'cur':null);h.innerHTML=s+'<br><span style="font-weight:500;text-transform:none">'+fd(l)+'</span>';th.append(h)});
  ['Termina','Semana en curso'].forEach(x=>th.append(el('th',null,x)));const tb=el('thead');tb.append(th);t.append(tb);const bd=el('tbody');
  let ppcN=0,ppcOk=0;
  FR.forEach(f=>{const tr=el('tr');const c=el('td');const nb=el('b',null,f.nom);nb.onclick=()=>go(f.id);c.append(nb,el('small',null,f.und+' · '+f.cond));tr.append(c);
    PLAN.sem.forEach((s,i)=>{const m=f.meta[i];tr.append(el('td',(m?'':'nil')+(i===wi?' cur':'')+(i===f.finW?' fin':''),m?fmt(m):'—'))});
    const lateD=(f.ef&&f.ef.fin&&f.ef.fin>f.finD)?Math.round((DD(f.ef.fin)-DD(f.finD))/864e5):0;
    tr.append(el('td',null,fd(f.finD)));
    const tdS=el('td');
    if(wi>=0&&wi<N&&f.meta[wi]){ppcN++;const ini=PLAN.real[PLAN.sem[wi-1]?PLAN.sem[wi-1][0]:'S-48']||PLAN.real['S-48'];const a0=ini&&ini[f.id]!=null?ini[f.id]:f.av0;
      const hecho=Math.max(0,(f.avHoy-a0)*f.tot),p=hecho/f.meta[wi];if(p>=1)ppcOk++;
      const cl=p>=1?'ok':p>=0.8?'warn':'bad';const sp=el('span','pl-sm '+cl,fmt(hecho)+' de '+fmt(f.meta[wi])+' · '+fmt(p*100)+'%');tdS.append(sp)}else tdS.append(document.createTextNode('—'));
    tr.append(tdS);bd.append(tr)});
  t.append(bd);b2.append(t);
  const n=el('div','pl-n');n.innerHTML='<b>Orden de la ruta crítica:</b> corte → base → imprimación → micropavimento. Cada frente avanza solo sobre lo que liberó el anterior.<br><b>PPC de la semana en curso:</b> '+(ppcN?ppcOk+' de '+ppcN+' frentes cumplen su meta ('+Math.round(ppcOk/ppcN*100)+'%) · se cierra el '+PLAN.reunion+' en la reunión.':'sin metas esta semana.')+'<br>Lo ejecutado de la semana se mide con el avance registrado en los partes desde el cierre del domingo anterior.';
  b2.append(n);c2.append(b2);v.append(c2);
}

"""

NAV_O = "gd.style.setProperty('--sev','var(--amber)');n.append(gd);"
NAV_N = NAV_O + "const gm=el('button','gen');gm.dataset.v='mapa';gm.append(el('span','nm','Mapa'),el('span','gr','Tramo VII con progresivas y avance'));gm.style.setProperty('--sev','var(--d5)');n.append(gm);"
RD_O = "else if(VIEW==='dia'){RF='todos';renderDia()}"
RD_N = "else if(VIEW==='mapa'){RF='todos';renderMapa()}" + RD_O
KP_O = "$('#kpis').style.display=(f||VIEW==='dia')?'none':'';"
KP_N = KP_O + "if(VIEW==='mapa')$('#kpis').style.display='none';"   # deja intacta la marca de patch_kpis_2111
KP_X = "$('#kpis').style.display=(f||VIEW==='dia'||VIEW==='mapa')?'none':'';"   # versión anterior de este parche


PY_OLD_TAIL = "            _PT.append(dict(tipo=str(_r[1] or 'Otro').strip(), nombre=str(_r[2]).strip(), km=_k, lado=str(_r[4] or '').strip().upper(),\n                            lat=_la, lon=_lo, nota=str(_r[7]).strip() if _r[7] else None))"
PY_NEW_TAIL = "            _ra = _r[8] if len(_r) > 8 and isinstance(_r[8], (int, float)) and _r[8] > 0 else None\n            _PT.append(dict(tipo=str(_r[1] or 'Otro').strip(), nombre=str(_r[2]).strip(), km=_k, lado=str(_r[4] or '').strip().upper(),\n                            lat=_la, lon=_lo, nota=str(_r[7]).strip() if _r[7] else None, radio=_ra))"
PY_OLD = PY_ADD_V2.replace(' · v2 (radio de área)', '').replace(PY_NEW_TAIL, PY_OLD_TAIL)   # versión anterior (sin radio)


PY_STK_OLD = r'''# ---------- mapa: stock en plantas y canteras — parche 28/11 stock puntos
try:
    import glob as _glk, openpyxl as _oxk, datetime as _dtk, re as _rek, os as _osk

    def _xfk(pat):
        _c = sorted(p for p in _glk.glob(_osk.path.join(ROOT, '**', pat), recursive=True) if 'espaldo' not in p and 'RESPALDO' not in p)
        return _c[0] if _c else None

    def _labk(ws, rx, maxc=14):
        for _r in ws.iter_rows(values_only=True):
            if _r and _r[0] is not None and _rek.search(rx, str(_r[0]), _rek.I):
                for _v in _r[1:maxc]:
                    if isinstance(_v, (int, float)) and not isinstance(_v, bool):
                        return _v
        return None

    _FRK = {f['id']: f for f in EST.get('frentes', [])}
    _STK = {}
    # planta de suelos: saldos del cuaderno de planta (ya calculados para el frente planta)
    _pk = [k for k in ((_FRK.get('planta') or {}).get('prod') or {}).get('kpis', []) if str(k.get('g', '')).startswith('Saldo')]
    if _pk:
        _STK['suelos'] = dict(t=_pk[0].get('g'), items=[dict(l=k['l'], v=k['v'], u=k.get('u', ''), s=k.get('s'), bad=bool(k.get('bad'))) for k in _pk])
    # cantera San Pedro: hoja ACOPIOS (producido − salidas registradas)
    _pp = _xfk('CONTROL_CANTERA_SAN_PEDRO_v2.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _row = next((r for r in _w['ACOPIOS'].iter_rows(min_row=10, max_row=25, values_only=True) if len(r) > 6 and r[2] == 'CANTERA'), None)
        _cons = [r for r in _w['ACOPIOS'].iter_rows(min_row=10, max_row=25, values_only=True) if len(r) > 6 and r[2] == 'CONSUMO']
        _sal = sum(sum(v for v in r[3:6] if isinstance(v, (int, float))) for r in _cons)
        _it = []
        if _row:
            for _i, _n in ((3, 'Agregado micropavimento'), (4, 'Base (emulsión)'), (5, 'Arena')):
                if isinstance(_row[_i], (int, float)):
                    _it.append(dict(l=_n, v=_row[_i], u='m³'))
        _fa = ((_FRK.get('canteras') or {}).get('faltas') or [None])[0]
        _no = ('Sin salidas registradas en la hoja ACOPIOS: estos valores son lo producido, no el stock real que queda en cantera.' if not _sal else '')
        if _fa:
            _no += ' Falta producir %s: %s m³.' % (_fa.get('lbl', ''), '{:,}'.format(round(_fa.get('val') or 0)))
        _STK['san pedro'] = dict(t='Hoja ACOPIOS · producido − salidas', items=_it, nota=_no.strip(), warn=not _sal)
        _w.close()
    # cantera Santa Cruz: resumen de aporte (acopio zarandeado y cemento)
    _pp = _xfk('CONTROL_PRODUCCION_CANTERA_SANTA_CRUZ.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _ws = _w['RESUMEN APORTE']
        _sa = _labk(_ws, r'^Stock en acopio hoy')
        _ce = _labk(_ws, r'^Stock de cemento hoy$')
        _fe = next((r[2] for r in _ws.iter_rows(min_row=5, max_row=5, values_only=True)), '')
        _it = []
        if _sa is not None:
            _it.append(dict(l='Material zarandeado en acopio', v=_sa, u='m³', s='zarandeado − despachado', bad=_sa < 0))
        if _ce is not None:
            _it.append(dict(l='Cemento en almacén', v=_ce, u='big bags', s='hoja CEMENTO'))
        _STK['santa cruz'] = dict(t=str(_fe or ''), items=_it,
                                  nota='Cantera cerrada desde el 09/11.' + (' El acopio da negativo: se despachó más de lo que figura como zarandeado.' if _sa is not None and _sa < 0 else ''))
        _w.close()
    # planta de concreto de cunetas: lo que falta (no hay registro de stock)
    _pp = _xfk('CF_F-11_CUNETAS_TRAMO_VII.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _fr = next((r for r in _w['MATERIALES'].iter_rows(values_only=True) if r and str(r[0] or '').startswith('FALTA')), None)
        _it = []
        if _fr:
            for _i, _n, _u in ((3, 'Concreto', 'm³'), (4, 'Piedra chancada', 'm³'), (5, 'Arena', 'm³'), (8, 'Cemento', 'big bags')):
                if isinstance(_fr[_i], (int, float)):
                    _it.append(dict(l=_n, v=round(_fr[_i]), u=_u))
        _ul = None
        for _r in _w['PARTE DIARIO'].iter_rows(min_row=7, values_only=True):
            if _r and isinstance(_r[0], _dtk.datetime):
                _ul = _r
        _no = 'No hay registro de stock en la planta: el Excel de cunetas no tiene ingresos de piedra, arena ni cemento.'
        if _ul and len(_ul) > 29 and isinstance(_ul[29], (int, float)):
            _no += ' Último parte %s: %s big bags de cemento, %s ml de cuneta.' % (_ul[0].strftime('%d/%m'), _ul[29], _ul[21] if isinstance(_ul[21], (int, float)) else '—')
        _STK['concreto'] = dict(t='Falta para terminar las cunetas (con desperdicio)', items=_it, nota=_no, warn=True)
        _w.close()
    for _pt in EST.get('puntos', []):
        _n, _t = _pt.get('nombre', '').lower(), _pt.get('tipo', '').lower()
        _k = None
        if _t.startswith('planta'):
            _k = 'concreto' if ('concreto' in _n or 'concreto' in _t) else ('suelos' if 'suelos' in _n else None)
        elif _t.startswith('cantera'):
            _k = 'san pedro' if 'san pedro' in _n else ('santa cruz' if 'santa cruz' in _n else None)
        if _k and _k in _STK:
            _pt['stock'] = _STK[_k]
except Exception as _e:
    print('mapa stock', _e)
'''

PY_STK_V2 = r'''# ---------- mapa: stock en plantas y canteras — parche 28/11 stock puntos v2 (sin fuentes, base por traer)
try:
    import glob as _glk, openpyxl as _oxk, datetime as _dtk, re as _rek, os as _osk

    def _xfk(pat):
        _c = sorted(p for p in _glk.glob(_osk.path.join(ROOT, '**', pat), recursive=True) if 'espaldo' not in p and 'RESPALDO' not in p)
        return _c[0] if _c else None

    def _labk(ws, rx, maxc=14):
        for _r in ws.iter_rows(values_only=True):
            if _r and _r[0] is not None and _rek.search(rx, str(_r[0]), _rek.I):
                for _v in _r[1:maxc]:
                    if isinstance(_v, (int, float)) and not isinstance(_v, bool):
                        return _v
        return None

    def _clnk(s):
        if not s:
            return s
        s = _rek.sub(r'\s*\((?:hoja|seg[uú]n|fuente)[^)]*\)', '', str(s), flags=_rek.I)
        s = _rek.sub(r'seg[uú]n (?:el |la )?(?:cuaderno|parte|reporte|hoja)[^·,.;]*', '', s, flags=_rek.I)
        s = _rek.sub(r'(?:en la |de la )?\bhoja [A-ZÁÉÍÓÚÑ_]{3,}(?: [A-ZÁÉÍÓÚÑ_]{3,})*', '', s)
        s = _rek.sub(r'\s*·\s*(?=·|$)', '', s)
        s = _rek.sub(r'^\s*·\s*', '', s)
        return _rek.sub(r'\s{2,}', ' ', s).strip(' ·')

    _FRK = {f['id']: f for f in EST.get('frentes', [])}
    _STK = {}
    # planta de suelos: saldos del cuaderno de planta (ya calculados para el frente planta)
    _pk = [k for k in ((_FRK.get('planta') or {}).get('prod') or {}).get('kpis', []) if str(k.get('g', '')).startswith('Saldo')]
    if _pk:
        _its = [dict(l=k['l'], v=k['v'], u=k.get('u', ''), s=k.get('s'), bad=bool(k.get('bad'))) for k in _pk]
        _pf = _FRK.get('planta') or {}
        if isinstance(_pf.get('falta'), (int, float)) and _pf['falta'] > 0:
            _ix = next((i + 1 for i, x in enumerate(_its) if 'sin preparar' in x['l'].lower()), len(_its))
            _its.insert(_ix, dict(l='Base por traer a planta', v=round(_pf['falta']), u='m³', s='falta ingresar de San Pedro para terminar el Sector XV'))
        _STK['suelos'] = dict(t=_pk[0].get('g'), items=_its)
    # cantera San Pedro: hoja ACOPIOS (producido − salidas registradas)
    _pp = _xfk('CONTROL_CANTERA_SAN_PEDRO_v2.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _row = next((r for r in _w['ACOPIOS'].iter_rows(min_row=10, max_row=25, values_only=True) if len(r) > 6 and r[2] == 'CANTERA'), None)
        _cons = [r for r in _w['ACOPIOS'].iter_rows(min_row=10, max_row=25, values_only=True) if len(r) > 6 and r[2] == 'CONSUMO']
        _sal = sum(sum(v for v in r[3:6] if isinstance(v, (int, float))) for r in _cons)
        _it = []
        if _row:
            for _i, _n in ((3, 'Agregado micropavimento'), (4, 'Base (emulsión)'), (5, 'Arena')):
                if isinstance(_row[_i], (int, float)):
                    _it.append(dict(l=_n, v=_row[_i], u='m³'))
        _fa = ((_FRK.get('canteras') or {}).get('faltas') or [None])[0]
        _no = ('Sin salidas registradas: estos valores son lo producido, no el stock real que queda en cantera.' if not _sal else '')
        if _fa:
            _no += ' Falta producir %s: %s m³.' % (_fa.get('lbl', ''), '{:,}'.format(round(_fa.get('val') or 0)))
        _STK['san pedro'] = dict(t='Producido − salidas registradas', items=_it, nota=_no.strip(), warn=not _sal)
        _w.close()
    # cantera Santa Cruz: resumen de aporte (acopio zarandeado y cemento)
    _pp = _xfk('CONTROL_PRODUCCION_CANTERA_SANTA_CRUZ.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _ws = _w['RESUMEN APORTE']
        _sa = _labk(_ws, r'^Stock en acopio hoy')
        _ce = _labk(_ws, r'^Stock de cemento hoy$')
        _fe = next((r[2] for r in _ws.iter_rows(min_row=5, max_row=5, values_only=True)), '')
        _it = []
        if _sa is not None:
            _it.append(dict(l='Material zarandeado en acopio', v=_sa, u='m³', s='zarandeado − despachado', bad=_sa < 0))
        if _ce is not None:
            _it.append(dict(l='Cemento en almacén', v=_ce, u='big bags'))
        _STK['santa cruz'] = dict(t=_rek.sub(r'\s*\(.*\)', '', str(_fe or '')), items=_it,
                                  nota='Cantera cerrada desde el 09/11.' + (' El acopio da negativo: se despachó más de lo que figura como zarandeado.' if _sa is not None and _sa < 0 else ''))
        _w.close()
    # planta de concreto de cunetas: lo que falta (no hay registro de stock)
    _pp = _xfk('CF_F-11_CUNETAS_TRAMO_VII.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _fr = next((r for r in _w['MATERIALES'].iter_rows(values_only=True) if r and str(r[0] or '').startswith('FALTA')), None)
        _it = []
        if _fr:
            for _i, _n, _u in ((3, 'Concreto', 'm³'), (4, 'Piedra chancada', 'm³'), (5, 'Arena', 'm³'), (8, 'Cemento', 'big bags')):
                if isinstance(_fr[_i], (int, float)):
                    _it.append(dict(l=_n, v=round(_fr[_i]), u=_u))
        _ul = None
        for _r in _w['PARTE DIARIO'].iter_rows(min_row=7, values_only=True):
            if _r and isinstance(_r[0], _dtk.datetime):
                _ul = _r
        _no = 'No hay stock registrado en la planta: faltan los ingresos de piedra, arena y cemento.'
        if _ul and len(_ul) > 29 and isinstance(_ul[29], (int, float)):
            _no += ' Último parte %s: %s big bags de cemento, %s ml de cuneta.' % (_ul[0].strftime('%d/%m'), _ul[29], _ul[21] if isinstance(_ul[21], (int, float)) else '—')
        _STK['concreto'] = dict(t='Falta para terminar las cunetas (con desperdicio)', items=_it, nota=_no, warn=True)
        _w.close()
    for _sv in _STK.values():
        _sv['t'] = _clnk(_sv.get('t'))
        _sv['nota'] = _clnk(_sv.get('nota'))
        for _iv in _sv.get('items', []):
            _iv['s'] = _clnk(_iv.get('s')) or None
    for _pt in EST.get('puntos', []):
        if _pt.get('nota'):
            _pt['nota'] = _clnk(_rek.sub(r'Ubicaci[oó]n marcada por [^·]*(·\s*)?', '', _pt['nota'])) or None
        _n, _t = _pt.get('nombre', '').lower(), _pt.get('tipo', '').lower()
        _k = None
        if _t.startswith('planta'):
            _k = 'concreto' if ('concreto' in _n or 'concreto' in _t) else ('suelos' if 'suelos' in _n else None)
        elif _t.startswith('cantera'):
            _k = 'san pedro' if 'san pedro' in _n else ('santa cruz' if 'santa cruz' in _n else None)
        if _k and _k in _STK:
            _pt['stock'] = _STK[_k]
except Exception as _e:
    print('mapa stock', _e)
'''

PY_STK_V3 = r'''# ---------- mapa: stock en plantas y canteras — parche 28/11 stock puntos v3 (levantamiento de agregado micro, acopios, por producir)
try:
    import glob as _glk, openpyxl as _oxk, datetime as _dtk, re as _rek, os as _osk

    def _xfk(pat):
        _c = sorted(p for p in _glk.glob(_osk.path.join(ROOT, '**', pat), recursive=True) if 'espaldo' not in p and 'RESPALDO' not in p)
        return _c[0] if _c else None

    def _labk(ws, rx, maxc=14):
        for _r in ws.iter_rows(values_only=True):
            if _r and _r[0] is not None and _rek.search(rx, str(_r[0]), _rek.I):
                for _v in _r[1:maxc]:
                    if isinstance(_v, (int, float)) and not isinstance(_v, bool):
                        return _v
        return None

    def _clnk(s):
        if not s:
            return s
        s = _rek.sub(r'\s*\((?:hoja|seg[uú]n|fuente)[^)]*\)', '', str(s), flags=_rek.I)
        s = _rek.sub(r'seg[uú]n (?:el |la )?(?:cuaderno|parte|reporte|hoja)[^·,.;]*', '', s, flags=_rek.I)
        s = _rek.sub(r'(?:en la |de la )?\bhoja [A-ZÁÉÍÓÚÑ_]{3,}(?: [A-ZÁÉÍÓÚÑ_]{3,})*', '', s)
        s = _rek.sub(r'\s*·\s*(?=·|$)', '', s)
        s = _rek.sub(r'^\s*·\s*', '', s)
        return _rek.sub(r'\s{2,}', ' ', s).strip(' ·')

    _FRK = {f['id']: f for f in EST.get('frentes', [])}
    _STK = {}
    # planta de suelos: saldos del cuaderno de planta (ya calculados para el frente planta)
    _pk = [k for k in ((_FRK.get('planta') or {}).get('prod') or {}).get('kpis', []) if str(k.get('g', '')).startswith('Saldo')]
    if _pk:
        _its = [dict(l=k['l'], v=k['v'], u=k.get('u', ''), s=k.get('s'), bad=bool(k.get('bad'))) for k in _pk]
        _pf = _FRK.get('planta') or {}
        if isinstance(_pf.get('falta'), (int, float)) and _pf['falta'] > 0:
            _ix = next((i + 1 for i, x in enumerate(_its) if 'sin preparar' in x['l'].lower()), len(_its))
            _its.insert(_ix, dict(l='Base por traer a planta', v=round(_pf['falta']), u='m³', s='falta ingresar de San Pedro para terminar el Sector XV'))
        _STK['suelos'] = dict(t=_pk[0].get('g'), items=_its)
    # cantera San Pedro: hoja ACOPIOS (producido − salidas registradas)
    _pp = _xfk('CONTROL_CANTERA_SAN_PEDRO_v2.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _row = next((r for r in _w['ACOPIOS'].iter_rows(min_row=10, max_row=25, values_only=True) if len(r) > 6 and r[2] == 'CANTERA'), None)
        _cons = [r for r in _w['ACOPIOS'].iter_rows(min_row=10, max_row=25, values_only=True) if len(r) > 6 and r[2] == 'CONSUMO']
        _sal = sum(sum(v for v in r[3:6] if isinstance(v, (int, float))) for r in _cons)
        _it = []
        if _row:
            for _i, _n in ((3, 'Agregado micropavimento'), (4, 'Base (emulsión)'), (5, 'Arena')):
                if isinstance(_row[_i], (int, float)):
                    _it.append(dict(l=_n, v=_row[_i], u='m³'))
        _fa = ((_FRK.get('canteras') or {}).get('faltas') or [None])[0]
        _no = ('Sin salidas registradas: estos valores son lo producido, no el stock real que queda en cantera.' if not _sal else '')
        if _fa:
            _no += ' Falta producir %s: %s m³.' % (_fa.get('lbl', ''), '{:,}'.format(round(_fa.get('val') or 0)))
        _STK['san pedro'] = dict(t='Producido − salidas registradas', items=_it, nota=_no.strip(), warn=not _sal)
        _w.close()
    # agregado de micropavimento: levantamiento topográfico + producción posterior − lo colocado después
    _lv = _xfk('STOCK_AGREGADO_MICRO*.xlsx')
    if _lv:
        _wl = _oxk.load_workbook(_lv, data_only=True).worksheets[0]
        _fl, _rows, _hdr = None, [], False
        for _r in _wl.iter_rows(values_only=True):
            _t0 = ' '.join(str(v) for v in _r[:3] if v is not None)
            if _fl is None and _rek.search(r'fecha del levantamiento', _t0, _rek.I):
                _fl = next((v for v in _r if isinstance(v, (_dtk.datetime, _dtk.date))), None)
                continue
            if not _hdr:
                _hdr = any(str(v or '').strip().lower().startswith('ubicaci') for v in _r)
                continue
            if str(_r[0] or '').strip().upper().startswith('TOTAL'):
                break
            if len(_r) > 5 and _r[1] and isinstance(_r[5], (int, float)):
                _rows.append(dict(nom=str(_r[1]).strip(), tipo=str(_r[2] or '').strip().upper(), km=float(_r[3]) if isinstance(_r[3], (int, float)) else None,
                                  lado=str(_r[4] or '').strip().upper(), vol=float(_r[5])))
        _fd0 = _fl.date() if isinstance(_fl, _dtk.datetime) else _fl
        if _rows and _fd0:
            _fmk = lambda v, d=0: ('{:,.%df}' % d).format(v)
            _lev = sum(x['vol'] for x in _rows)
            _spr = [r for r in WB['sp']['PROD_MICROPAVIMENTO'].iter_rows(min_row=11, values_only=True) if isinstance(r[0], _dtk.datetime) and isinstance(r[5], (int, float))]
            _prod = sum(r[5] for r in _spr if r[0].date() > _fd0)
            _ultp = max((r[0].date() for r in _spr if r[5] > 0), default=None)
            _f1, _f2 = WB['mp']['ACOPIOS']['E17'].value or 0, WB['mp']['ACOPIOS']['E18'].value or 0
            _cons = 0
            for r in WB['mp']['TRAMOS'].iter_rows(min_row=14, values_only=True):
                if isinstance(r[0], _dtk.datetime) and r[0].date() > _fd0 and isinstance(r[10], (int, float)):
                    _cons += r[10] * (2 if str(r[4] or '').upper().startswith('AMB') else 1) * (_f2 if '2' in str(r[3] or '') else _f1)
            _nec = []
            for r in WB['mp']['MATERIALES'].iter_rows(min_row=30, max_row=50, values_only=True):
                if r[0] in ('XIII', 'XIV', 'XV') and len(r) > 8 and isinstance(r[8], (int, float)) and r[8] > 0.5:
                    _nec.append(dict(sec=r[0], capa=str(r[1]), ml=round(r[4] or 0), m3=round(r[8], 1)))
            _nt = sum(x['m3'] for x in _nec)
            _nxv = sum(x['m3'] for x in _nec if x['sec'] == 'XV')
            _stk = _lev + _prod - _cons
            _pp = max(0, _nt - _stk)
            _cant = sum(x['vol'] for x in _rows if x['tipo'].startswith('CANTERA')) + _prod
            _fdt = _fd0.strftime('%d/%m')
            EST['agregado_mp'] = dict(fecha=_fd0.isoformat(), lev=round(_lev, 2), prod=round(_prod, 1), cons=round(_cons, 1), stock=round(_stk, 1),
                                      cantera=round(_cant, 2), nec=_nec, nec_total=round(_nt, 1), nec_xv=round(_nxv, 1),
                                      por_producir=round(_pp, 1), lugares=_rows)
            _dnec = ' · '.join('%s %s %s m³' % (x['sec'], x['capa'], _fmk(x['m3'])) for x in _nec)
            _res = 'Agregado de micropavimento: stock %s m³ (cantera + acopios, levantamiento %s%s%s) · falta colocar %s m³ (%s) · por producir %s m³.' % (
                _fmk(_stk), _fdt, (' + %s m³ producidos después' % _fmk(_prod)) if _prod else '', (' − %s m³ colocados después' % _fmk(_cons)) if _cons else '',
                _fmk(_nt), _dnec, _fmk(_pp))
            # cantera San Pedro: agregado micro (levantamiento + producción) y base (acumulado − recibido en planta)
            _rs = WB['sp']['RESUMEN']
            _bac, _bmeta = _rs['G31'].value, _rs['G30'].value
            _brec = next((m.get('hecho') for m in (_FRK.get('planta') or {}).get('materiales', []) if 'ingresado' in str(m.get('nombre', '')).lower()), None)
            _it = [dict(l='Agregado de micropavimento', v=round(_cant, 2), u='m³',
                        s='levantamiento %s' % _fdt + ((' + %s m³ producidos después' % _fmk(_prod)) if _prod else ''))]
            _no = 'Agregado micro en total (cantera + acopios): %s m³ · falta colocar %s m³ · por producir %s m³.' % (_fmk(_stk), _fmk(_nt), _fmk(_pp))
            if isinstance(_bac, (int, float)) and isinstance(_brec, (int, float)):
                _it.append(dict(l='Base (emulsión)', v=round(_bac - _brec), u='m³', s='acumulado %s − recibido en planta %s' % (_fmk(_bac), _fmk(_brec)), bad=(_bac - _brec) < 0))
                if isinstance(_bmeta, (int, float)) and _bmeta > _bac:
                    _no += ' Base: falta producir %s m³.' % _fmk(_bmeta - _bac)
            _STK['san pedro'] = dict(t=None, items=_it, nota=_no)
            # acopios de agregado como puntos del mapa
            for x in _rows:
                if x['tipo'].startswith('ACOPIO') and x['km']:
                    EST.setdefault('puntos', []).append(dict(tipo='Acopio', nombre='Acopio de agregado micro', km=x['km'], lado=x['lado'] if x['lado'] in ('IZQ', 'DER') else '',
                                                             lat=None, lon=None, nota=None, radio=None,
                                                             stock=dict(t='Levantamiento %s' % _fdt, items=[dict(l='Agregado de micropavimento', v=round(x['vol'], 2), u='m³')])))
            # frente canteras: lo que falta producir sale del balance (no de la meta antigua)
            _fc = _FRK.get('canteras')
            if _fc:
                _rit = _rs['E35'].value if isinstance(_rs['E35'].value, (int, float)) and _rs['E35'].value > 0 else None
                _hoy = _dtk.date.fromisoformat(EST.get('fecha_corte') or _dtk.date.today().isoformat())
                _det = _ultp is not None and (_hoy - _ultp).days > 3
                _fc['falta'] = round(_pp)
                _fc['falta_lbl'] = 'San Pedro · agregado micro por producir'
                _fc['faltas'] = [dict(lbl='San Pedro · agregado micropavimento por producir', val=round(_pp), und='m³')]
                _fc['avance'] = round(min(1, _stk / _nt), 4) if _nt else 1
                if _rit and _pp > 0:
                    _dd, _d = -(-_pp // _rit), _hoy
                    while _dd > 0:
                        _d += _dtk.timedelta(days=1)
                        if _d.weekday() < 6:
                            _dd -= 1
                    _fc['fin'] = _d.isoformat()
                    _fc['ritmo'] = 'agregado %s m³/día%s' % (_fmk(_rit), ' (detenido)' if _det else '')
                _mt = _fc.get('materiales') or []
                if _mt:
                    _mt[0] = dict(nombre='Agregado micropavimento: stock frente a lo que falta colocar', meta=round(_nt, 1), hecho=round(_stk, 1), und='m³ suelto',
                                  nota='por producir %s m³ · tramo XV 1ra + 2da capa: %s m³' % (_fmk(_pp), _fmk(_nxv)))
                if len(_mt) > 1 and isinstance(_bac, (int, float)) and isinstance(_brec, (int, float)):
                    _mt[1] = dict(_mt[1], nota='stock en cantera %s m³ (acumulado − recibido en planta)%s' % (_fmk(_bac - _brec), (' · falta producir %s m³' % _fmk(_bmeta - _bac)) if isinstance(_bmeta, (int, float)) and _bmeta > _bac else ''))
                _fc['nota'] = ('Santa Cruz: cerrada desde el 09/11. San Pedro: ' + _res[0].lower() + _res[1:] +
                               ((' Producción de agregado detenida desde el %s: cuando se reanude se suma al stock.' % _ultp.strftime('%d/%m')) if _det else '') +
                               ((' A %s m³/día faltan unos %d días de planta.' % (_fmk(_rit), -(-_pp // _rit))) if _rit and _pp > 0 else ''))
            _fm = _FRK.get('micro')
            if _fm:
                _fm['materiales'] = [dict(nombre='Agregado de micropavimento: stock frente a lo que falta colocar', meta=round(_nt, 1), hecho=round(_stk, 1), und='m³ suelto',
                                          nota='por producir %s m³ · %s' % (_fmk(_pp), _dnec))] + [m for m in (_fm.get('materiales') or []) if 'Agregado de micropavimento' not in m.get('nombre', '')]
                _fm['nota'] = (_fm.get('nota') or '').rstrip() + ' ' + _res
    # cantera Santa Cruz: resumen de aporte (acopio zarandeado y cemento)
    _pp = _xfk('CONTROL_PRODUCCION_CANTERA_SANTA_CRUZ.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _ws = _w['RESUMEN APORTE']
        _sa = _labk(_ws, r'^Stock en acopio hoy')
        _ce = _labk(_ws, r'^Stock de cemento hoy$')
        _fe = next((r[2] for r in _ws.iter_rows(min_row=5, max_row=5, values_only=True)), '')
        _it = []
        if _sa is not None:
            _it.append(dict(l='Material zarandeado en acopio', v=_sa, u='m³', s='zarandeado − despachado', bad=_sa < 0))
        if _ce is not None:
            _it.append(dict(l='Cemento en almacén', v=_ce, u='big bags'))
        _STK['santa cruz'] = dict(t=_rek.sub(r'\s*\(.*\)', '', str(_fe or '')), items=_it,
                                  nota='Cantera cerrada desde el 09/11.' + (' El acopio da negativo: se despachó más de lo que figura como zarandeado.' if _sa is not None and _sa < 0 else ''))
        _w.close()
    # planta de concreto de cunetas: lo que falta (no hay registro de stock)
    _pp = _xfk('CF_F-11_CUNETAS_TRAMO_VII.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _fr = next((r for r in _w['MATERIALES'].iter_rows(values_only=True) if r and str(r[0] or '').startswith('FALTA')), None)
        _it = []
        if _fr:
            for _i, _n, _u in ((3, 'Concreto', 'm³'), (4, 'Piedra chancada', 'm³'), (5, 'Arena', 'm³'), (8, 'Cemento', 'big bags')):
                if isinstance(_fr[_i], (int, float)):
                    _it.append(dict(l=_n, v=round(_fr[_i]), u=_u))
        _ul = None
        for _r in _w['PARTE DIARIO'].iter_rows(min_row=7, values_only=True):
            if _r and isinstance(_r[0], _dtk.datetime):
                _ul = _r
        _no = 'No hay stock registrado en la planta: faltan los ingresos de piedra, arena y cemento.'
        if _ul and len(_ul) > 29 and isinstance(_ul[29], (int, float)):
            _no += ' Último parte %s: %s big bags de cemento, %s ml de cuneta.' % (_ul[0].strftime('%d/%m'), _ul[29], _ul[21] if isinstance(_ul[21], (int, float)) else '—')
        _STK['concreto'] = dict(t='Falta para terminar las cunetas (con desperdicio)', items=_it, nota=_no, warn=True)
        _w.close()
    for _sv in _STK.values():
        _sv['t'] = _clnk(_sv.get('t'))
        _sv['nota'] = _clnk(_sv.get('nota'))
        for _iv in _sv.get('items', []):
            _iv['s'] = _clnk(_iv.get('s')) or None
    for _pt in EST.get('puntos', []):
        if _pt.get('nota'):
            _pt['nota'] = _clnk(_rek.sub(r'Ubicaci[oó]n marcada por [^·]*(·\s*)?', '', _pt['nota'])) or None
        _n, _t = _pt.get('nombre', '').lower(), _pt.get('tipo', '').lower()
        _k = None
        if _t.startswith('planta'):
            _k = 'concreto' if ('concreto' in _n or 'concreto' in _t) else ('suelos' if 'suelos' in _n else None)
        elif _t.startswith('cantera'):
            _k = 'san pedro' if 'san pedro' in _n else ('santa cruz' if 'santa cruz' in _n else None)
        if _k and _k in _STK:
            _pt['stock'] = _STK[_k]
except Exception as _e:
    print('mapa stock', _e)
'''

PY_STK = r'''# ---------- mapa: stock en plantas y canteras — parche 28/11 stock puntos v4 (Santa Cruz: total despachado y cemento de la planta)
try:
    import glob as _glk, openpyxl as _oxk, datetime as _dtk, re as _rek, os as _osk

    def _xfk(pat):
        _c = sorted(p for p in _glk.glob(_osk.path.join(ROOT, '**', pat), recursive=True) if 'espaldo' not in p and 'RESPALDO' not in p)
        return _c[0] if _c else None

    def _labk(ws, rx, maxc=14):
        for _r in ws.iter_rows(values_only=True):
            if _r and _r[0] is not None and _rek.search(rx, str(_r[0]), _rek.I):
                for _v in _r[1:maxc]:
                    if isinstance(_v, (int, float)) and not isinstance(_v, bool):
                        return _v
        return None

    def _clnk(s):
        if not s:
            return s
        s = _rek.sub(r'\s*\((?:hoja|seg[uú]n|fuente)[^)]*\)', '', str(s), flags=_rek.I)
        s = _rek.sub(r'seg[uú]n (?:el |la )?(?:cuaderno|parte|reporte|hoja)[^·,.;]*', '', s, flags=_rek.I)
        s = _rek.sub(r'(?:en la |de la )?\bhoja [A-ZÁÉÍÓÚÑ_]{3,}(?: [A-ZÁÉÍÓÚÑ_]{3,})*', '', s)
        s = _rek.sub(r'\s*·\s*(?=·|$)', '', s)
        s = _rek.sub(r'^\s*·\s*', '', s)
        return _rek.sub(r'\s{2,}', ' ', s).strip(' ·')

    _FRK = {f['id']: f for f in EST.get('frentes', [])}
    _STK = {}
    # planta de suelos: saldos del cuaderno de planta (ya calculados para el frente planta)
    _pk = [k for k in ((_FRK.get('planta') or {}).get('prod') or {}).get('kpis', []) if str(k.get('g', '')).startswith('Saldo')]
    if _pk:
        _its = [dict(l=k['l'], v=k['v'], u=k.get('u', ''), s=k.get('s'), bad=bool(k.get('bad'))) for k in _pk]
        _pf = _FRK.get('planta') or {}
        if isinstance(_pf.get('falta'), (int, float)) and _pf['falta'] > 0:
            _ix = next((i + 1 for i, x in enumerate(_its) if 'sin preparar' in x['l'].lower()), len(_its))
            _its.insert(_ix, dict(l='Base por traer a planta', v=round(_pf['falta']), u='m³', s='falta ingresar de San Pedro para terminar el Sector XV'))
        _STK['suelos'] = dict(t=_pk[0].get('g'), items=_its)
    # cantera San Pedro: hoja ACOPIOS (producido − salidas registradas)
    _pp = _xfk('CONTROL_CANTERA_SAN_PEDRO_v2.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _row = next((r for r in _w['ACOPIOS'].iter_rows(min_row=10, max_row=25, values_only=True) if len(r) > 6 and r[2] == 'CANTERA'), None)
        _cons = [r for r in _w['ACOPIOS'].iter_rows(min_row=10, max_row=25, values_only=True) if len(r) > 6 and r[2] == 'CONSUMO']
        _sal = sum(sum(v for v in r[3:6] if isinstance(v, (int, float))) for r in _cons)
        _it = []
        if _row:
            for _i, _n in ((3, 'Agregado micropavimento'), (4, 'Base (emulsión)'), (5, 'Arena')):
                if isinstance(_row[_i], (int, float)):
                    _it.append(dict(l=_n, v=_row[_i], u='m³'))
        _fa = ((_FRK.get('canteras') or {}).get('faltas') or [None])[0]
        _no = ('Sin salidas registradas: estos valores son lo producido, no el stock real que queda en cantera.' if not _sal else '')
        if _fa:
            _no += ' Falta producir %s: %s m³.' % (_fa.get('lbl', ''), '{:,}'.format(round(_fa.get('val') or 0)))
        _STK['san pedro'] = dict(t='Producido − salidas registradas', items=_it, nota=_no.strip(), warn=not _sal)
        _w.close()
    # agregado de micropavimento: levantamiento topográfico + producción posterior − lo colocado después
    _lv = _xfk('STOCK_AGREGADO_MICRO*.xlsx')
    if _lv:
        _wl = _oxk.load_workbook(_lv, data_only=True).worksheets[0]
        _fl, _rows, _hdr = None, [], False
        for _r in _wl.iter_rows(values_only=True):
            _t0 = ' '.join(str(v) for v in _r[:3] if v is not None)
            if _fl is None and _rek.search(r'fecha del levantamiento', _t0, _rek.I):
                _fl = next((v for v in _r if isinstance(v, (_dtk.datetime, _dtk.date))), None)
                continue
            if not _hdr:
                _hdr = any(str(v or '').strip().lower().startswith('ubicaci') for v in _r)
                continue
            if str(_r[0] or '').strip().upper().startswith('TOTAL'):
                break
            if len(_r) > 5 and _r[1] and isinstance(_r[5], (int, float)):
                _rows.append(dict(nom=str(_r[1]).strip(), tipo=str(_r[2] or '').strip().upper(), km=float(_r[3]) if isinstance(_r[3], (int, float)) else None,
                                  lado=str(_r[4] or '').strip().upper(), vol=float(_r[5])))
        _fd0 = _fl.date() if isinstance(_fl, _dtk.datetime) else _fl
        if _rows and _fd0:
            _fmk = lambda v, d=0: ('{:,.%df}' % d).format(v)
            _lev = sum(x['vol'] for x in _rows)
            _spr = [r for r in WB['sp']['PROD_MICROPAVIMENTO'].iter_rows(min_row=11, values_only=True) if isinstance(r[0], _dtk.datetime) and isinstance(r[5], (int, float))]
            _prod = sum(r[5] for r in _spr if r[0].date() > _fd0)
            _ultp = max((r[0].date() for r in _spr if r[5] > 0), default=None)
            _f1, _f2 = WB['mp']['ACOPIOS']['E17'].value or 0, WB['mp']['ACOPIOS']['E18'].value or 0
            _cons = 0
            for r in WB['mp']['TRAMOS'].iter_rows(min_row=14, values_only=True):
                if isinstance(r[0], _dtk.datetime) and r[0].date() > _fd0 and isinstance(r[10], (int, float)):
                    _cons += r[10] * (2 if str(r[4] or '').upper().startswith('AMB') else 1) * (_f2 if '2' in str(r[3] or '') else _f1)
            _nec = []
            for r in WB['mp']['MATERIALES'].iter_rows(min_row=30, max_row=50, values_only=True):
                if r[0] in ('XIII', 'XIV', 'XV') and len(r) > 8 and isinstance(r[8], (int, float)) and r[8] > 0.5:
                    _nec.append(dict(sec=r[0], capa=str(r[1]), ml=round(r[4] or 0), m3=round(r[8], 1)))
            _nt = sum(x['m3'] for x in _nec)
            _nxv = sum(x['m3'] for x in _nec if x['sec'] == 'XV')
            _stk = _lev + _prod - _cons
            _pp = max(0, _nt - _stk)
            _cant = sum(x['vol'] for x in _rows if x['tipo'].startswith('CANTERA')) + _prod
            _fdt = _fd0.strftime('%d/%m')
            EST['agregado_mp'] = dict(fecha=_fd0.isoformat(), lev=round(_lev, 2), prod=round(_prod, 1), cons=round(_cons, 1), stock=round(_stk, 1),
                                      cantera=round(_cant, 2), nec=_nec, nec_total=round(_nt, 1), nec_xv=round(_nxv, 1),
                                      por_producir=round(_pp, 1), lugares=_rows)
            _dnec = ' · '.join('%s %s %s m³' % (x['sec'], x['capa'], _fmk(x['m3'])) for x in _nec)
            _res = 'Agregado de micropavimento: stock %s m³ (cantera + acopios, levantamiento %s%s%s) · falta colocar %s m³ (%s) · por producir %s m³.' % (
                _fmk(_stk), _fdt, (' + %s m³ producidos después' % _fmk(_prod)) if _prod else '', (' − %s m³ colocados después' % _fmk(_cons)) if _cons else '',
                _fmk(_nt), _dnec, _fmk(_pp))
            # cantera San Pedro: agregado micro (levantamiento + producción) y base (acumulado − recibido en planta)
            _rs = WB['sp']['RESUMEN']
            _bac, _bmeta = _rs['G31'].value, _rs['G30'].value
            _brec = next((m.get('hecho') for m in (_FRK.get('planta') or {}).get('materiales', []) if 'ingresado' in str(m.get('nombre', '')).lower()), None)
            _it = [dict(l='Agregado de micropavimento', v=round(_cant, 2), u='m³',
                        s='levantamiento %s' % _fdt + ((' + %s m³ producidos después' % _fmk(_prod)) if _prod else ''))]
            _no = 'Agregado micro en total (cantera + acopios): %s m³ · falta colocar %s m³ · por producir %s m³.' % (_fmk(_stk), _fmk(_nt), _fmk(_pp))
            if isinstance(_bac, (int, float)) and isinstance(_brec, (int, float)):
                _it.append(dict(l='Base (emulsión)', v=round(_bac - _brec), u='m³', s='acumulado %s − recibido en planta %s' % (_fmk(_bac), _fmk(_brec)), bad=(_bac - _brec) < 0))
                if isinstance(_bmeta, (int, float)) and _bmeta > _bac:
                    _no += ' Base: falta producir %s m³.' % _fmk(_bmeta - _bac)
            _STK['san pedro'] = dict(t=None, items=_it, nota=_no)
            # acopios de agregado como puntos del mapa
            for x in _rows:
                if x['tipo'].startswith('ACOPIO') and x['km']:
                    EST.setdefault('puntos', []).append(dict(tipo='Acopio', nombre='Acopio de agregado micro', km=x['km'], lado=x['lado'] if x['lado'] in ('IZQ', 'DER') else '',
                                                             lat=None, lon=None, nota=None, radio=None,
                                                             stock=dict(t='Levantamiento %s' % _fdt, items=[dict(l='Agregado de micropavimento', v=round(x['vol'], 2), u='m³')])))
            # frente canteras: lo que falta producir sale del balance (no de la meta antigua)
            _fc = _FRK.get('canteras')
            if _fc:
                _rit = _rs['E35'].value if isinstance(_rs['E35'].value, (int, float)) and _rs['E35'].value > 0 else None
                _hoy = _dtk.date.fromisoformat(EST.get('fecha_corte') or _dtk.date.today().isoformat())
                _det = _ultp is not None and (_hoy - _ultp).days > 3
                _fc['falta'] = round(_pp)
                _fc['falta_lbl'] = 'San Pedro · agregado micro por producir'
                _fc['faltas'] = [dict(lbl='San Pedro · agregado micropavimento por producir', val=round(_pp), und='m³')]
                _fc['avance'] = round(min(1, _stk / _nt), 4) if _nt else 1
                if _rit and _pp > 0:
                    _dd, _d = -(-_pp // _rit), _hoy
                    while _dd > 0:
                        _d += _dtk.timedelta(days=1)
                        if _d.weekday() < 6:
                            _dd -= 1
                    _fc['fin'] = _d.isoformat()
                    _fc['ritmo'] = 'agregado %s m³/día%s' % (_fmk(_rit), ' (detenido)' if _det else '')
                _mt = _fc.get('materiales') or []
                if _mt:
                    _mt[0] = dict(nombre='Agregado micropavimento: stock frente a lo que falta colocar', meta=round(_nt, 1), hecho=round(_stk, 1), und='m³ suelto',
                                  nota='por producir %s m³ · tramo XV 1ra + 2da capa: %s m³' % (_fmk(_pp), _fmk(_nxv)))
                if len(_mt) > 1 and isinstance(_bac, (int, float)) and isinstance(_brec, (int, float)):
                    _mt[1] = dict(_mt[1], nota='stock en cantera %s m³ (acumulado − recibido en planta)%s' % (_fmk(_bac - _brec), (' · falta producir %s m³' % _fmk(_bmeta - _bac)) if isinstance(_bmeta, (int, float)) and _bmeta > _bac else ''))
                _fc['nota'] = ('Santa Cruz: cerrada desde el 09/11. San Pedro: ' + _res[0].lower() + _res[1:] +
                               ((' Producción de agregado detenida desde el %s: cuando se reanude se suma al stock.' % _ultp.strftime('%d/%m')) if _det else '') +
                               ((' A %s m³/día faltan unos %d días de planta.' % (_fmk(_rit), -(-_pp // _rit))) if _rit and _pp > 0 else ''))
            _fm = _FRK.get('micro')
            if _fm:
                _fm['materiales'] = [dict(nombre='Agregado de micropavimento: stock frente a lo que falta colocar', meta=round(_nt, 1), hecho=round(_stk, 1), und='m³ suelto',
                                          nota='por producir %s m³ · %s' % (_fmk(_pp), _dnec))] + [m for m in (_fm.get('materiales') or []) if 'Agregado de micropavimento' not in m.get('nombre', '')]
                _fm['nota'] = (_fm.get('nota') or '').rstrip() + ' ' + _res
    # cantera Santa Cruz (cerrada): solo el total despachado como información; el cemento es el mismo almacén de la planta de suelos
    _pp = _xfk('CONTROL_PRODUCCION_CANTERA_SANTA_CRUZ.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _de = _labk(_w['RESUMEN APORTE'], r'^Total despachado')
        _w.close()
        _it = []
        if _de is not None:
            _it.append(dict(l='Total despachado', v=round(_de), u='m³', s='solo información'))
        _cp = next((dict(x) for x in (_STK.get('suelos') or {}).get('items', []) if x.get('l', '').lower().startswith('cemento')), None)
        if _cp:
            _cp['l'] = 'Cemento'
            _cp['s'] = ((_cp.get('s') or '') + ' · mismo stock que la planta de suelos').strip(' ·')
            _it.append(_cp)
        _STK['santa cruz'] = dict(t='Cantera cerrada desde el 09/11', items=_it, nota=None)
    # planta de concreto de cunetas: lo que falta (no hay registro de stock)
    _pp = _xfk('CF_F-11_CUNETAS_TRAMO_VII.xlsx')
    if _pp:
        _w = _oxk.load_workbook(_pp, data_only=True, read_only=True)
        _fr = next((r for r in _w['MATERIALES'].iter_rows(values_only=True) if r and str(r[0] or '').startswith('FALTA')), None)
        _it = []
        if _fr:
            for _i, _n, _u in ((3, 'Concreto', 'm³'), (4, 'Piedra chancada', 'm³'), (5, 'Arena', 'm³'), (8, 'Cemento', 'big bags')):
                if isinstance(_fr[_i], (int, float)):
                    _it.append(dict(l=_n, v=round(_fr[_i]), u=_u))
        _ul = None
        for _r in _w['PARTE DIARIO'].iter_rows(min_row=7, values_only=True):
            if _r and isinstance(_r[0], _dtk.datetime):
                _ul = _r
        _no = 'No hay stock registrado en la planta: faltan los ingresos de piedra, arena y cemento.'
        if _ul and len(_ul) > 29 and isinstance(_ul[29], (int, float)):
            _no += ' Último parte %s: %s big bags de cemento, %s ml de cuneta.' % (_ul[0].strftime('%d/%m'), _ul[29], _ul[21] if isinstance(_ul[21], (int, float)) else '—')
        _STK['concreto'] = dict(t='Falta para terminar las cunetas (con desperdicio)', items=_it, nota=_no, warn=True)
        _w.close()
    for _sv in _STK.values():
        _sv['t'] = _clnk(_sv.get('t'))
        _sv['nota'] = _clnk(_sv.get('nota'))
        for _iv in _sv.get('items', []):
            _iv['s'] = _clnk(_iv.get('s')) or None
    for _pt in EST.get('puntos', []):
        if _pt.get('nota'):
            _pt['nota'] = _clnk(_rek.sub(r'Ubicaci[oó]n marcada por [^·]*(·\s*)?', '', _pt['nota'])) or None
        _n, _t = _pt.get('nombre', '').lower(), _pt.get('tipo', '').lower()
        _k = None
        if _t.startswith('planta'):
            _k = 'concreto' if ('concreto' in _n or 'concreto' in _t) else ('suelos' if 'suelos' in _n else None)
        elif _t.startswith('cantera'):
            _k = 'san pedro' if 'san pedro' in _n else ('santa cruz' if 'santa cruz' in _n else None)
        if _k and _k in _STK:
            _pt['stock'] = _STK[_k]
except Exception as _e:
    print('mapa stock', _e)
'''


BASE_FIX = [("[['Km'],['Tramo · lado'],['Metrado','r'],['Hecho','r'],['Falta','r'],['Avance']]", "[['Km'],['Tramo · lado'],['Metrado','r'],['Ejecutado','r'],['Falta','r'],['Avance']]"), ("document.createTextNode('  ·  '+(nt?nt+(nt>1?' tramos':' tramo')+' · ':'')+'hecho '+fmt(S.hecho)+' de '+fmt(S.largo)+' m ('+Math.round(sp*100)+' %) · '+(S.falta>0.5?'faltan '+fmt(S.falta)+' m'+(S.pf?' = '+fmt(S.pf)+' paños':''):'terminado'))", "document.createTextNode('  ·  '+(nt?nt+(nt>1?' tramos':' tramo')+' · ':'')+'ejecutado '+fmt(S.hecho)+' m'+(S.panos?' ('+fmt(S.ph)+' paños)':'')+' de '+fmt(S.largo)+' m'+(S.panos?' ('+fmt(S.panos)+' paños)':'')+' · '+Math.round(sp*100)+' % · '+(S.falta>0.5?'falta '+fmt(S.falta)+' m'+(S.pf?' ('+fmt(S.pf)+' paños)':''):'terminado'))"), ("c.append(el('div','src','Fuente: '+f.fuente+(f.guardado?' · archivo guardado el '+fd(f.guardado):'')));", ''), ("+' · Fuente: Excel de control de cada frente'", ''), ("'Sin restricción anotada: registrarla en la hoja RESTRICCIONES del Excel del frente.'", "'Sin restricción anotada.'"), ("box.append(c);{const rc=typeof recCard==='function'&&recCard(f);if(rc)box.append(rc)}if(f.prod){", 'box.append(c);if(f.prod){')]

BASE_ADD = [("n.append(el('div','nav-sep'));[['maq'", "{const fb=n.querySelector('button');const sb=el('button','gen');sb.dataset.v='sem';sb.append(el('span','nm','Mi semana'),el('span','gr','Decisiones, ruta crítica y 4 semanas'));sb.style.setProperty('--sev','var(--bad)');fb?n.insertBefore(sb,fb):n.append(sb)}n.append(el('div','nav-sep'));[['maq'"), ("else if(VIEW==='maq'&&typeof renderMaq==='function')", "else if(VIEW==='sem'&&typeof renderSem==='function'){RF='todos';renderSem()}else if(VIEW==='maq'&&typeof renderMaq==='function')"), ("if(VIEW==='mapa'||VIEW==='maq'||VIEW==='mat')$('#kpis')", "if(VIEW==='mapa'||VIEW==='maq'||VIEW==='mat'||VIEW==='sem')$('#kpis')"), ("const r=el('tr',(sm==='warn'?'curun':'')+(nk&&kk!==null?' kmt':'')||null);kk=kmn;", "if(nk&&kmn!=null){const K=R.filter(x=>x.desde!=null&&Math.floor(x.desde/1000)===kmn);let kl=0,kh=0,kf=0,kp=0,kph=0,kpf=0;K.forEach(x=>{const tm=String(x.estado||'').toUpperCase().startsWith('TERM');kl+=x.largo||0;kh+=x.hecho||0;kf+=x.falta||0;if(x.panos!=null){const q=tm?0:(x.panos_falta||0);kp+=x.panos;kph+=x.panos-q;kpf+=q}});const kr=el('tr','cukm');const kd=el('td');kd.colSpan=6;kd.style.cssText='background:var(--sunk);font-size:12.5px;color:var(--muted);padding:6px 12px;border-top:1px solid var(--line)';const kb=el('b',null,'Km '+kmn);kb.style.color='var(--ink)';kd.append(kb,document.createTextNode('  ·  ejecutado '+m1(kh)+' m'+(kp?' ('+fmt(kph)+' paños)':'')+' de '+m1(kl)+' m'+(kp?' ('+fmt(kp)+' paños)':'')+'  ·  '+(kf>0.5?'falta '+m1(kf)+' m'+(kp?' ('+fmt(kpf)+' paños)':''):'terminado')));kr.append(kd);if(!CU_OPEN[sec])kr.style.display='none';rows.push(kr);tb.append(kr)}const r=el('tr',(sm==='warn'?'curun':'')+(nk&&kk!==null?' kmt':'')||null);kk=kmn;"), ("if(f.ult)h.append(el('div','eyebrow','Último reporte '+fd(f.ult)));c.append(h);", "if(f.ult)h.append(el('div','eyebrow','Último reporte '+fd(f.ult)));c.append(h);{const mb=typeof mapBtn==='function'&&mapBtn(f);if(mb){const t=l.querySelector('h2');if(t){const rw=el('div','frt');t.replaceWith(rw);rw.append(t,mb)}}}"), ("l.append(el('div','eyebrow',f.grupo),el('h2',null,f.nombre));", "l.append(el('div','eyebrow',f.grupo),el('h2',null,f.nombre));{const RC=(EST.recursos||{})[f.id];if(RC&&RC.encargado){const cz=el('div','capz');cz.append(el('span',null,(RC.cargo||'Capataz')+':'),el('b',null,RC.encargado));l.append(cz)}}"), ('if(f.materiales)box.append(materialesCard(f));v.append(box);', "if(f.materiales)box.append(materialesCard(f));{const rc=typeof recCard==='function'&&recCard(f);if(rc)box.append(rc)}v.append(box);"), ("n.querySelectorAll('button').forEach(b=>{b.setAttribute('aria-current',b.dataset.v===VIEW?'true':'false');b.onclick=()=>go(b.dataset.v)});", "n.append(el('div','nav-sep'));[['maq','Maquinaria','Equipos por frente y total'],['mat','Materiales críticos','Stock, consumo y pedido']].forEach(([id,nm,gr])=>{const b=el('button','gen');b.dataset.v=id;b.append(el('span','nm',nm),el('span','gr',gr));b.style.setProperty('--sev','var(--d4)');n.append(b)});\n  n.querySelectorAll('button').forEach(b=>{b.setAttribute('aria-current',b.dataset.v===VIEW?'true':'false');b.onclick=()=>go(b.dataset.v)});"), ("else if(VIEW==='dia'){RF='todos';renderDia()}", "else if(VIEW==='dia'){RF='todos';renderDia()}else if(VIEW==='maq'&&typeof renderMaq==='function'){RF='todos';renderMaq()}else if(VIEW==='mat'&&typeof renderMat==='function'){RF='todos';renderMat()}"), ("if(VIEW==='mapa')$('#kpis').style.display='none';", "if(VIEW==='mapa'||VIEW==='maq'||VIEW==='mat')$('#kpis').style.display='none';")]

# 29/11 · restricciones en una sola pestaña («Restricciones»), no debajo de cada vista
BASE_FIX += [
    ("if(EST&&VIEW==='general'){rsum.append(rxSummaryCard())}", "if(EST&&VIEW==='rx'){rsum.append(rxSummaryCard())}"),
    ("b.onclick=()=>{RF=f.id;renderRx();$('#kb').scrollIntoView({behavior:'smooth'})}", "b.onclick=()=>{window.RXF=f.id;go('rx')}"),
]
BASE_ADD += [
    ("$('#nfr').textContent=EST?EST.frentes.length:'';", "{if(!n.querySelector('[data-v=\"rx\"]')){const rb=el('button','gen');rb.dataset.v='rx';rb.append(el('span','nm','Restricciones'),el('span','gr','Todas en un solo lugar, por frente'));rb.style.setProperty('--sev','var(--warn)');rb.setAttribute('aria-current',VIEW==='rx'?'true':'false');rb.onclick=()=>go('rx');const sb=n.querySelector('[data-v=\"sem\"]');sb?sb.after(rb):n.prepend(rb)}}$('#nfr').textContent=EST?EST.frentes.length:'';"),
    ("else{VIEW='general';renderGeneral()}", "else if(VIEW==='rx'){RF=window.RXF||'todos';window.RXF=null;$('#view').textContent=''}else{VIEW='general';renderGeneral()}"),
    ("function renderRx(){\n  const ch=$('#rchips');", "function renderRx(){\n  {const rs=$('#rsec');if(rs)rs.style.display=VIEW==='rx'?'':'none';if(VIEW==='rx')$('#kpis').style.display='none'}\n  const ch=$('#rchips');"),
    ("if(f){RF=f.id;renderFrente(f)}", "if(f){RF=f.id;renderFrente(f);{const n=openRx(f.id).length;const c=el('div','card');c.style.cssText='padding:12px 16px;display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap';c.append(el('div',null,n?(n+(n>1?' restricciones abiertas':' restricción abierta')+' en este frente'):'Sin restricciones abiertas en este frente'));const b=el('button','chip neu','Ver restricciones →');b.style.cursor='pointer';b.onclick=()=>{window.RXF=f.id;go('rx')};c.append(b);$('#view').append(c)}}"),
]

# 30/11 · mapa: obras complementarias (disipador, emboquillado) en rombo color vino, distintas de alcantarillas y pases
BASE_ADD += [
    ("""'<span style="width:'+w+'px;height:11px;transform:translate(-50%,-50%) rotate('+ang+'deg);'+mkBar(MACT.alc[1],p)+'"></span>'""",
     """(/complementaria/i.test((o.tipo||'')+' '+(o.clase||''))?'<span style="width:15px;height:15px;transform:translate(-50%,-50%) rotate(45deg);'+mkBar('#831843',p)+'"></span>':'<span style="width:'+w+'px;height:11px;transform:translate(-50%,-50%) rotate('+ang+'deg);'+mkBar(MACT.alc[1],p)+'"></span>')"""),
]
BASE_FIX += [
    ("if(MSEL.has('alc'))it('','· alcantarilla: barra que cruza la vía')}",
     "if(MSEL.has('alc'))it('','· alcantarilla y pase de agua: barra rosada que cruza la vía');if(MSEL.has('alc'))it('<b class=\"mp-mk\" style=\"width:10px;height:10px;transform:rotate(45deg);background:#831843;border-color:#831843\"></b>','obra complementaria: rombo vino (disipador, emboquillado)')}"),
]

# 30/11 · vista «Plan de cierre»: curva S de avance físico, metas por semana y PPC (reunión los domingos)
BASE_ADD += [
    ("$('#nfr').textContent=EST?EST.frentes.length:'';\n}\nfunction renderKpis(){",
     "$('#nfr').textContent=EST?EST.frentes.length:'';\n{if(!n.querySelector('[data-v=\"plan\"]')){const pb=el('button','gen');pb.dataset.v='plan';pb.append(el('span','nm','Plan de cierre'),el('span','gr','Curva S, metas por semana y PPC'));pb.style.setProperty('--sev','var(--navy)');pb.setAttribute('aria-current',VIEW==='plan'?'true':'false');pb.onclick=()=>go('plan');const sb=n.querySelector('[data-v=\"sem\"]');sb?sb.after(pb):n.prepend(pb)}}\n}\nfunction renderKpis(){"),
    ("else if(VIEW==='rx'){", "else if(VIEW==='plan'&&typeof renderPlan==='function'){RF='todos';renderPlan()}else if(VIEW==='rx'){"),
]

# 01/12 · sin el diagrama lineal «Esta semana en campo» en base, imprimación y micro (se ve en el mapa)
BASE_FIX += [
    ("if(f.prod.nochart&&f.mapa_sem)box.append(weekMapCard(f));", ""),
    ("if(f.mapa_sem&&!(f.prod&&f.prod.nochart))box.append(weekMapCard(f));", ""),
]

PY_REC_V1 = r'''# ---------- frentes: capataz, equipos y personal — parche 29/11 equipos y personal
try:
    import glob as _glr, openpyxl as _oxr, os as _osr, unicodedata as _udr

    def _fidr(s):
        s = _udr.normalize('NFD', str(s or '')).encode('ascii', 'ignore').decode().lower()
        for k, v in (('corte', 'corte'), ('ensanche', 'corte'), ('imprim', 'imprimacion'), ('micro', 'micro'), ('cuneta', 'cunetas'),
                     ('alcantar', 'alcantarillas'), ('pase', 'alcantarillas'), ('muro', 'muros'), ('bolsacreto', 'muros'),
                     ('planta', 'planta'), ('cantera', 'canteras'), ('base', 'base'), ('suelo', 'base'), ('estabiliz', 'base')):
            if k in s:
                return v
        return None
    _pr = sorted(p for p in _glr.glob(_osr.path.join(ROOT, '**', 'EQUIPOS_Y_PERSONAL_POR_FRENTE*.xlsx'), recursive=True) if '~$' not in p and 'respaldo' not in p.lower())
    _RC = {}
    if _pr:
        _wbr = _oxr.load_workbook(_pr[0], data_only=True)
        for _ws in _wbr.worksheets:
            _hd = None
            for _r in _ws.iter_rows(values_only=True):
                _r = list(_r) + [None] * 8
                if _hd is None:
                    _t = [str(v or '').strip().lower() for v in _r]
                    if _t[0] == 'n°' and 'frente' in _t:
                        _hd = _t
                    continue
                _f = _fidr(_r[_hd.index('frente')])
                if not _f:
                    continue
                _d = _RC.setdefault(_f, dict(cargo=None, encargado=None, equipos=[], personal=[]))
                if 'nombre' in _hd:
                    _nm = str(_r[_hd.index('nombre')] or '').strip()
                    if _nm:
                        _d['encargado'] = _nm
                        _d['cargo'] = str(_r[_hd.index('cargo')] or '').strip() or 'Capataz' if 'cargo' in _hd else 'Capataz'
                elif 'descripción' in _hd or 'descripcion' in _hd:
                    _i = _hd.index('descripción') if 'descripción' in _hd else _hd.index('descripcion')
                    _ds = str(_r[_i] or '').strip()
                    if not _ds:
                        continue
                    _tp = str(_r[_hd.index('tipo')] or '').strip().lower() if 'tipo' in _hd else 'equipo'
                    _n = _r[_hd.index('cantidad')] if 'cantidad' in _hd else None
                    _c = str(_r[_hd.index('código / placa')] or '').strip() if 'código / placa' in _hd else ''
                    _o = str(_r[_hd.index('observación')] or '').strip() if 'observación' in _hd else ''
                    _d['personal' if _tp.startswith('pers') else 'equipos'].append(dict(d=_ds, n=int(_n) if isinstance(_n, (int, float)) else None, c=_c or None, obs=_o or None))
    EST['recursos'] = _RC
    for _q in EST.get('equipos', []) or []:
        _q['fid'] = _fidr(_q.get('frente'))
except Exception as _e:
    print('equipos y personal', _e)
'''

PY_REC = r'''# ---------- frentes: capataz, equipos y personal — parche 29/11 equipos y personal
try:
    import glob as _glr, openpyxl as _oxr, os as _osr, unicodedata as _udr

    def _fidr(s):
        s = _udr.normalize('NFD', str(s or '')).encode('ascii', 'ignore').decode().lower()
        for k, v in (('corte', 'corte'), ('ensanche', 'corte'), ('imprim', 'imprimacion'), ('micro', 'micro'), ('cuneta', 'cunetas'),
                     ('alcantar', 'alcantarillas'), ('pase', 'alcantarillas'), ('muro', 'muros'), ('bolsacreto', 'muros'),
                     ('planta', 'planta'), ('cantera', 'canteras'), ('base', 'base'), ('suelo', 'base'), ('estabiliz', 'base')):
            if k in s:
                return v
        return None
    _pr = sorted(p for p in _glr.glob(_osr.path.join(ROOT, '**', 'EQUIPOS_Y_PERSONAL_POR_FRENTE*.xlsx'), recursive=True) if '~$' not in p and 'respaldo' not in p.lower())
    _RC = {}
    if _pr:
        _wbr = _oxr.load_workbook(_pr[0], data_only=True)
        for _ws in _wbr.worksheets:
            _hd = None
            for _r in _ws.iter_rows(values_only=True):
                _r = list(_r) + [None] * 8
                if _hd is None:
                    _t = [str(v or '').strip().lower() for v in _r]
                    if _t[0] == 'n°' and 'frente' in _t:
                        _hd = _t
                    continue
                _f = _fidr(_r[_hd.index('frente')])
                if not _f:
                    continue
                _d = _RC.setdefault(_f, dict(cargo=None, encargado=None, equipos=[], personal=[]))
                if 'nombre' in _hd:
                    _nm = str(_r[_hd.index('nombre')] or '').strip()
                    if _nm:
                        _d['encargado'] = _nm
                        _d['cargo'] = str(_r[_hd.index('cargo')] or '').strip() or 'Capataz' if 'cargo' in _hd else 'Capataz'
                elif 'descripción' in _hd or 'descripcion' in _hd:
                    _i = _hd.index('descripción') if 'descripción' in _hd else _hd.index('descripcion')
                    _ds = str(_r[_i] or '').strip()
                    if not _ds:
                        continue
                    _tp = str(_r[_hd.index('tipo')] or '').strip().lower() if 'tipo' in _hd else 'equipo'
                    _ic = next((_hd.index(k) for k in ('tenemos', 'cantidad') if k in _hd), None)
                    _in = next((_hd.index(k) for k in ('necesitamos', 'necesario') if k in _hd), None)
                    _n = _r[_ic] if _ic is not None else None
                    _ne = _r[_in] if _in is not None else None
                    _c = str(_r[_hd.index('código / placa')] or '').strip() if 'código / placa' in _hd else ''
                    _o = str(_r[_hd.index('observación')] or '').strip() if 'observación' in _hd else ''
                    _d['personal' if _tp.startswith('pers') else 'equipos'].append(dict(d=_ds, n=int(_n) if isinstance(_n, (int, float)) else None,
                        nec=int(_ne) if isinstance(_ne, (int, float)) else None, c=_c or None, obs=_o or None))
    EST['recursos'] = _RC
    for _q in EST.get('equipos', []) or []:
        _q['fid'] = _fidr(_q.get('frente'))
except Exception as _e:
    print('equipos y personal', _e)
'''

PY_MAT_V1 = r'''# ---------- materiales críticos — parche 29/11 materiales criticos
try:
    import glob as _glm, openpyxl as _oxm, os as _osm, re as _rem, datetime as _dtm, math as _mtm
    _FM = {f.get('id'): f for f in EST.get('frentes', [])}
    _hoy = _dtm.date.fromisoformat(str(EST.get('fecha_corte') or _dtm.date.today().isoformat())[:10])
    _DO = EST.get('dia_obs', {}) or {}

    def _num(t):
        try:
            return float(str(t).replace(' ', '').replace(',', ''))
        except Exception:
            return None

    def _serie(fid, pat, dias=14):
        _v = []
        for k, o in sorted((_DO.get(fid) or {}).items()):
            try:
                d = _dtm.date.fromisoformat(k)
            except Exception:
                continue
            if (_hoy - d).days > dias or d > _hoy:
                continue
            tot = 0
            for t in (o.get('partes') or []):
                for m in _rem.findall(pat, t):
                    x = _num(m)
                    if x:
                        tot += x
            if tot:
                _v.append(tot)
        return sum(_v) / len(_v) if _v else None

    def _kpi(fid, lab):
        for k in ((_FM.get(fid) or {}).get('prod') or {}).get('kpis') or []:
            if lab.lower() in str(k.get('l', '')).lower():
                return k
        return None

    def _matf(fid, lab):
        for m in (_FM.get(fid) or {}).get('materiales') or []:
            if lab.lower() in str(m.get('nombre', '')).lower():
                return m
        return None
    # --- registro (parámetros, stock, pedidos)
    _PAR, _STK, _PED = {}, {}, []
    _pm = sorted(p for p in _glm.glob(_osm.path.join(ROOT, '**', 'PEDIDO_MATERIALES_CRITICOS*.xlsx'), recursive=True) if '~$' not in p and 'respaldo' not in p.lower())
    if _pm:
        _wbm = _oxm.load_workbook(_pm[0], data_only=True)
        for _ws in _wbm.worksheets:
            _hd = None
            for _r in _ws.iter_rows(values_only=True):
                _r = list(_r) + [None] * 10
                if _hd is None:
                    _t = [str(v or '').strip().lower() for v in _r]
                    if _t[0] == 'n°' and 'material' in _t:
                        _hd = _t
                    continue
                _g = lambda k: _r[_hd.index(k)] if k in _hd else None
                _mt = str(_g('material') or '').strip()
                if not _mt:
                    continue
                _ti = _ws.title.upper()
                if _ti.startswith('PAR'):
                    _PAR[_mt] = dict(und=_g('unidad'), frente=_g('frente'), destino=_g('destino (descarga)'), envio=_g('se envía en'), cap=_g('capacidad por envío'),
                                     lead=_g('días de anticipación'), minimo=_g('stock mínimo'))
                elif _ti.startswith('STOCK'):
                    _f = _g('fecha')
                    if isinstance(_f, (_dtm.datetime, _dtm.date)) and isinstance(_g('stock'), (int, float)):
                        _f = _f.date() if isinstance(_f, _dtm.datetime) else _f
                        if _mt not in _STK or _f >= _STK[_mt][0]:
                            _STK[_mt] = (_f, float(_g('stock')))
                elif _ti.startswith('PED'):
                    _f = _g('fecha de llegada')
                    if isinstance(_f, (_dtm.datetime, _dtm.date)):
                        _f = _f.date() if isinstance(_f, _dtm.datetime) else _f
                        _PED.append(dict(mat=_mt, fecha=_f.isoformat(), env=_g('envíos'), cant=_g('cantidad'), destino=_g('destino'), estado=str(_g('estado') or 'Pedido')))
    _IT = []

    def _add(nombre, und, stock=None, stock_f=None, consumo=None, falta=None, nota=None):
        p = _PAR.get(nombre, {})
        if nombre in _STK and (stock is None or stock_f is None or _STK[nombre][0] >= stock_f):
            stock_f, stock = _STK[nombre]
        cap = p.get('cap') if isinstance(p.get('cap'), (int, float)) and p.get('cap') > 0 else None
        lead = p.get('lead') if isinstance(p.get('lead'), (int, float)) else 3
        mn = p.get('minimo') if isinstance(p.get('minimo'), (int, float)) else 0
        dias = (stock / consumo) if (stock is not None and consumo) else None
        prog = [x for x in _PED if x['mat'] == nombre and x['fecha'] >= _hoy.isoformat() and not x['estado'].lower().startswith('lleg')]
        prog_c = sum((x['cant'] if isinstance(x['cant'], (int, float)) else ((x['env'] or 0) * (cap or 0))) for x in prog)
        nec7 = min(consumo * 7, falta) if (consumo and falta is not None) else (consumo * 7 if consumo else None)
        pedir = None
        if nec7 is not None:
            q = max(0.0, nec7 + mn - (stock or 0) - prog_c)
            if falta is not None:
                q = min(q, max(0.0, falta - (stock or 0) - prog_c))
            pedir = dict(cant=round(q), env=(_mtm.ceil(q / cap) if cap and q > 0 else (0 if q <= 0 else None)))
            if dias is not None:
                pedir['antes'] = (_hoy + _dtm.timedelta(days=max(0, int(dias - lead)))).isoformat()
        _IT.append(dict(nombre=nombre, und=und or p.get('und'), frente=p.get('frente'), destino=p.get('destino'), envio=p.get('envio'), cap=cap, lead=lead, minimo=mn or None,
                        stock=round(stock) if stock is not None else None, stock_f=stock_f.isoformat() if stock_f else None,
                        consumo=round(consumo) if consumo else None, dias=round(dias, 1) if dias is not None else None,
                        falta=round(falta) if falta is not None else None, falta_env=(_mtm.ceil(falta / cap) if (falta and cap) else None),
                        prog=sorted(prog, key=lambda x: x['fecha']), prog_c=round(prog_c) if prog_c else 0, pedir=pedir, nota=nota))
    # CQS-1hp: lo que falta de agregado × dosis real (gal por m³ de agregado de los partes)
    _ag = EST.get('agregado_mp') or {}
    _ge = _serie('micro', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal', 21)
    _ga = _serie('micro', r'(?:Agregado|Arena[^0-9]{0,8})\s+([\d][\d\s.,]*)\s*m3', 21)
    _dos = (_ge / _ga) if (_ge and _ga) else 50.0
    _add('Emulsión CQS-1hp', 'gal', consumo=_serie('micro', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal'),
         falta=(_ag.get('nec_total') or 0) * _dos if _ag.get('nec_total') else None, nota='%.0f gal por m³ de agregado' % _dos)
    # Líquido de imprimación: ml que faltan × ancho × tasa
    _anch = 3.0
    _fi = 0.0
    for _c in (_FM.get('imprimacion') or {}).get('pend_res') or []:
        _ml = (_c.get('li') or 0) + (_c.get('ld') or 0)
        _ts = 1.0 if 'imprim' in str(_c.get('capa', '')).lower() else 0.5
        _fi += _ml * _anch * _ts / 3.785
    _add('Líquido de imprimación', 'gal', consumo=_serie('imprimacion', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal'), falta=_fi or None,
         nota='imprimación 1.0 l/m² en el XIV · riego de liga 0.5 l/m² en el XV')
    # CSS-1h: planta de suelos
    _k = _kpi('planta', 'Emulsión en el tanque')
    _m = _matf('planta', 'Emulsión CSS')
    _st = _k.get('v') if _k else None
    _al = _num((_rem.search(r'alcanza\s+([\d.,]+)\s*d', str(_k.get('s', ''))) or [None, None])[1]) if _k else None
    _sf = _rem.search(r'al\s+(\d{1,2})/(\d{1,2})', str((_k or {}).get('g', '')))
    _sfd = _dtm.date(_hoy.year, int(_sf.group(2)), int(_sf.group(1))) if _sf else _hoy
    _add('Emulsión CSS-1h', 'gal', stock=_st, stock_f=_sfd, consumo=(_st / _al) if (_st and _al) else None,
         falta=max(0.0, (_m.get('meta') or 0) - (_m.get('hecho') or 0)) if _m else None)
    # Cemento planta de suelos: 116 big bags para 14,401 m³ de mezcla del XV
    _kc = _kpi('planta', 'Cemento')
    _mb = _matf('planta', 'Base emulsión preparada')
    _rit = _num((_rem.search(r'([\d.,]+)\s*m', str((_FM.get('planta') or {}).get('ritmo', ''))) or [None, None])[1])
    _dbb = 116 / 14400.57
    _scf = _rem.search(r'al\s+(\d{1,2})/(\d{1,2})', str((_kc or {}).get('s', '')))
    _add('Cemento (planta de suelos)', 'big bags', stock=_kc.get('v') if _kc else None,
         stock_f=_dtm.date(_hoy.year, int(_scf.group(2)), int(_scf.group(1))) if _scf else None,
         consumo=(_rit * _dbb) if _rit else None, falta=max(0.0, ((_mb.get('meta') or 0) - (_mb.get('hecho') or 0)) * _dbb) if _mb else None)
    # Cemento cunetas: lo que falta según la planta de concreto
    _fc = None
    for _p in EST.get('puntos', []) or []:
        if 'concreto' in str(_p.get('nombre', '')).lower():
            for _x in ((_p.get('stock') or {}).get('items') or []):
                if 'cemento' in str(_x.get('l', '')).lower():
                    _fc = _x.get('v')
    _add('Cemento (cunetas)', 'big bags', consumo=_serie('cunetas', r'[Cc]emento\s+([\d.,]+)\s*big'), falta=_fc)
    EST['matcrit'] = dict(fecha=_hoy.isoformat(), items=_IT)
except Exception as _e:
    print('materiales criticos', _e)
'''

PY_MAT_V2 = r'''# ---------- materiales críticos — parche 29/11 materiales criticos
try:
    import glob as _glm, openpyxl as _oxm, os as _osm, re as _rem, datetime as _dtm, math as _mtm
    _FM = {f.get('id'): f for f in EST.get('frentes', [])}
    _hoy = _dtm.date.fromisoformat(str(EST.get('fecha_corte') or _dtm.date.today().isoformat())[:10])
    _DO = EST.get('dia_obs', {}) or {}

    def _num(t):
        try:
            return float(str(t).replace(' ', '').replace(',', ''))
        except Exception:
            return None

    def _serie(fid, pat, dias=14):
        _v = []
        for k, o in sorted((_DO.get(fid) or {}).items()):
            try:
                d = _dtm.date.fromisoformat(k)
            except Exception:
                continue
            if (_hoy - d).days > dias or d > _hoy:
                continue
            tot = 0
            for t in (o.get('partes') or []):
                for m in _rem.findall(pat, t):
                    x = _num(m)
                    if x:
                        tot += x
            if tot:
                _v.append(tot)
        return sum(_v) / len(_v) if _v else None

    def _kpi(fid, lab):
        for k in ((_FM.get(fid) or {}).get('prod') or {}).get('kpis') or []:
            if lab.lower() in str(k.get('l', '')).lower():
                return k
        return None

    def _matf(fid, lab):
        for m in (_FM.get(fid) or {}).get('materiales') or []:
            if lab.lower() in str(m.get('nombre', '')).lower():
                return m
        return None
    # --- registro (parámetros, stock, pedidos)
    _PAR, _STK, _PED = {}, {}, []
    _pm = sorted(p for p in _glm.glob(_osm.path.join(ROOT, '**', 'PEDIDO_MATERIALES_CRITICOS*.xlsx'), recursive=True) if '~$' not in p and 'respaldo' not in p.lower())
    if _pm:
        _wbm = _oxm.load_workbook(_pm[0], data_only=True)
        for _ws in _wbm.worksheets:
            _hd = None
            for _r in _ws.iter_rows(values_only=True):
                _r = list(_r) + [None] * 10
                if _hd is None:
                    _t = [str(v or '').strip().lower() for v in _r]
                    if _t[0] == 'n°' and 'material' in _t:
                        _hd = _t
                    continue
                _g = lambda k: _r[_hd.index(k)] if k in _hd else None
                _mt = str(_g('material') or '').strip()
                if not _mt:
                    continue
                _ti = _ws.title.upper()
                if _ti.startswith('PAR'):
                    _PAR[_mt] = dict(und=_g('unidad'), frente=_g('frente'), destino=_g('destino (descarga)'), envio=_g('se envía en'), cap=_g('capacidad por envío'),
                                     lead=_g('días de anticipación'), minimo=_g('stock mínimo'), fijo=_g('consumo fijo por semana'), adel=_g('adelanto de la semana siguiente'))
                elif _ti.startswith('STOCK'):
                    _f = _g('fecha')
                    if isinstance(_f, (_dtm.datetime, _dtm.date)) and isinstance(_g('stock'), (int, float)):
                        _f = _f.date() if isinstance(_f, _dtm.datetime) else _f
                        if _mt not in _STK or _f >= _STK[_mt][0]:
                            _STK[_mt] = (_f, float(_g('stock')))
                elif _ti.startswith('PED'):
                    _f = _g('fecha de llegada')
                    if isinstance(_f, (_dtm.datetime, _dtm.date)):
                        _f = _f.date() if isinstance(_f, _dtm.datetime) else _f
                        _PED.append(dict(mat=_mt, fecha=_f.isoformat(), env=_g('envíos'), cant=_g('cantidad'), destino=_g('destino'), estado=str(_g('estado') or 'Pedido')))
    _IT = []

    def _add(nombre, und, stock=None, stock_f=None, consumo=None, falta=None, nota=None, suma_fijo=False, tope=True):
        p = _PAR.get(nombre, {})
        if nombre in _STK and (stock is None or stock_f is None or _STK[nombre][0] >= stock_f):
            stock_f, stock = _STK[nombre]
        _n = lambda k: p.get(k) if isinstance(p.get(k), (int, float)) else None
        cap = _n('cap') if (_n('cap') or 0) > 0 else None
        lead = _n('lead') if _n('lead') is not None else 3
        mn = _n('minimo') or 0
        fijo = _n('fijo')
        adel = _n('adel') or 0
        if adel > 1:
            adel = adel / 100
        cauto = consumo
        if fijo:
            consumo = ((consumo or 0) + fijo / 6) if suma_fijo else fijo / 6
        csem = consumo * 6 if consumo else None
        dias = (stock / consumo) if (stock is not None and consumo) else None
        prog = [x for x in _PED if x['mat'] == nombre and x['fecha'] > _hoy.isoformat() and not x['estado'].lower().startswith('lleg')]
        _pc = lambda x: x['cant'] if isinstance(x['cant'], (int, float)) else ((x['env'] or 0) * (cap or 0))
        prog_c = sum(_pc(x) for x in prog)
        # semana: desde mañana hasta el sábado (días de trabajo lunes a sábado)
        _d = _hoy + _dtm.timedelta(days=1)
        _sem = []
        while True:
            if _d.weekday() != 6:
                _sem.append(_d)
            if _d.weekday() == 5:
                break
            _d += _dtm.timedelta(days=1)
        plan, pedir = [], None
        if consumo:
            s = stock if stock is not None else 0.0
            lim = None
            if tope and falta is not None:
                lim = max(0.0, falta - (stock or 0) - prog_c)
            tot = 0.0
            pp = {}

            def _llega(d, q):
                nonlocal s, tot
                if lim is not None:
                    q = min(q, lim - tot)
                if q <= 0:
                    return False
                if cap:
                    q = cap
                s += q
                tot += q
                pp[d] = pp.get(d, 0) + q
                return True
            for d in _sem:
                s += sum(_pc(x) for x in prog if x['fecha'] == d.isoformat())
                while s - consumo < mn:
                    if not _llega(d, (mn + consumo - s) if not cap else cap):
                        break
                s -= consumo
            meta_fin = mn + adel * (consumo * 6)
            dfin = [d for d in _sem if d.weekday() == 4] or _sem[-1:]
            while _sem and s < meta_fin - 1e-6:
                if not _llega(dfin[0], (meta_fin - s) if not cap else cap):
                    break
            if not cap and pp:
                pp = {min(pp): sum(pp.values())}
            for d in sorted(pp):
                q = pp[d]
                plan.append(dict(fecha=d.isoformat(), cant=round(q), env=(round(q / cap) if cap else None)))
            pedir = dict(cant=round(tot), env=(round(tot / cap) if cap else None))
            if plan:
                pedir['antes'] = (_dtm.date.fromisoformat(plan[0]['fecha']) - _dtm.timedelta(days=int(lead))).isoformat()
                if pedir['antes'] < _hoy.isoformat():
                    pedir['antes'] = _hoy.isoformat()
        _IT.append(dict(nombre=nombre, und=und or p.get('und'), frente=p.get('frente'), destino=p.get('destino'), envio=p.get('envio'), cap=cap, lead=lead, minimo=mn or None,
                        stock=round(stock) if stock is not None else None, stock_f=stock_f.isoformat() if stock_f else None,
                        consumo=round(consumo, 1) if consumo else None, consumo_sem=round(csem) if csem else None, dias=round(dias, 1) if dias is not None else None,
                        falta=round(falta) if falta is not None else None, falta_env=(_mtm.ceil(falta / cap) if (falta and cap) else None), adel=adel or None,
                        prog=sorted(prog, key=lambda x: x['fecha']), prog_c=round(prog_c) if prog_c else 0, plan=plan, pedir=pedir,
                        semana=[_sem[0].isoformat(), _sem[-1].isoformat()] if _sem else None,
                        nota=nota if not (fijo and suma_fijo and cauto) else 'base ≈ %d + otros frentes %d %s por semana' % (round(cauto * 6), round(fijo), und or '')))

    # CQS-1hp: lo que falta de agregado × dosis real (gal por m³ de agregado de los partes)
    _ag = EST.get('agregado_mp') or {}
    _ge = _serie('micro', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal', 21)
    _ga = _serie('micro', r'(?:Agregado|Arena[^0-9]{0,8})\s+([\d][\d\s.,]*)\s*m3', 21)
    _dos = (_ge / _ga) if (_ge and _ga) else 50.0
    _add('Emulsión CQS-1hp', 'gal', consumo=_serie('micro', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal'),
         falta=(_ag.get('nec_total') or 0) * _dos if _ag.get('nec_total') else None, nota='%.0f gal por m³ de agregado' % _dos)
    # Líquido de imprimación: ml que faltan × ancho × tasa
    _anch = 3.0
    _fi = 0.0
    for _c in (_FM.get('imprimacion') or {}).get('pend_res') or []:
        _ml = (_c.get('li') or 0) + (_c.get('ld') or 0)
        _ts = 1.0 if 'imprim' in str(_c.get('capa', '')).lower() else 0.5
        _fi += _ml * _anch * _ts / 3.785
    _add('Líquido de imprimación', 'gal', consumo=_serie('imprimacion', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal'), falta=_fi or None,
         nota='imprimación 1.0 l/m² en el XIV · riego de liga 0.5 l/m² en el XV')
    # CSS-1h: planta de suelos
    _k = _kpi('planta', 'Emulsión en el tanque')
    _m = _matf('planta', 'Emulsión CSS')
    _st = _k.get('v') if _k else None
    _al = _num((_rem.search(r'alcanza\s+([\d.,]+)\s*d', str(_k.get('s', ''))) or [None, None])[1]) if _k else None
    _sf = _rem.search(r'al\s+(\d{1,2})/(\d{1,2})', str((_k or {}).get('g', '')))
    _sfd = _dtm.date(_hoy.year, int(_sf.group(2)), int(_sf.group(1))) if _sf else _hoy
    _add('Emulsión CSS-1h', 'gal', stock=_st, stock_f=_sfd, consumo=(_st / _al) if (_st and _al) else None,
         falta=max(0.0, (_m.get('meta') or 0) - (_m.get('hecho') or 0)) if _m else None)
    # Cemento planta de suelos: 116 big bags para 14,401 m³ de mezcla del XV
    _kc = _kpi('planta', 'Cemento')
    _mb = _matf('planta', 'Base emulsión preparada')
    _rit = _num((_rem.search(r'([\d.,]+)\s*m', str((_FM.get('planta') or {}).get('ritmo', ''))) or [None, None])[1])
    _dbb = 116 / 14400.57
    _scf = _rem.search(r'al\s+(\d{1,2})/(\d{1,2})', str((_kc or {}).get('s', '')))
    _add('Cemento (planta de suelos)', 'big bags', stock=_kc.get('v') if _kc else None,
         stock_f=_dtm.date(_hoy.year, int(_scf.group(2)), int(_scf.group(1))) if _scf else None,
         consumo=(_rit * _dbb) if _rit else None, falta=max(0.0, ((_mb.get('meta') or 0) - (_mb.get('hecho') or 0)) * _dbb) if _mb else None, suma_fijo=True, tope=False)
    # Cemento cunetas: lo que falta según la planta de concreto
    _fc = None
    for _p in EST.get('puntos', []) or []:
        if 'concreto' in str(_p.get('nombre', '')).lower():
            for _x in ((_p.get('stock') or {}).get('items') or []):
                if 'cemento' in str(_x.get('l', '')).lower():
                    _fc = _x.get('v')
    _add('Cemento (cunetas)', 'big bags', consumo=_serie('cunetas', r'[Cc]emento\s+([\d.,]+)\s*big'), falta=_fc)
    EST['matcrit'] = dict(fecha=_hoy.isoformat(), items=_IT)
except Exception as _e:
    print('materiales criticos', _e)
'''


PY_MAT_V3 = r'''# ---------- materiales críticos — parche 29/11 materiales criticos v3 (bachadas por día y envíos para la semana siguiente)
try:
    import glob as _glm, openpyxl as _oxm, os as _osm, re as _rem, datetime as _dtm, math as _mtm
    _FM = {f.get('id'): f for f in EST.get('frentes', [])}
    _hoy = _dtm.date.fromisoformat(str(EST.get('fecha_corte') or _dtm.date.today().isoformat())[:10])
    _DO = EST.get('dia_obs', {}) or {}

    def _num(t):
        try:
            return float(str(t).replace(' ', '').replace(',', ''))
        except Exception:
            return None

    def _serie(fid, pat, dias=14):
        _v = []
        for k, o in sorted((_DO.get(fid) or {}).items()):
            try:
                d = _dtm.date.fromisoformat(k)
            except Exception:
                continue
            if (_hoy - d).days > dias or d > _hoy:
                continue
            tot = 0
            for t in (o.get('partes') or []):
                for m in _rem.findall(pat, t):
                    x = _num(m)
                    if x:
                        tot += x
            if tot:
                _v.append(tot)
        return sum(_v) / len(_v) if _v else None

    def _kpi(fid, lab):
        for k in ((_FM.get(fid) or {}).get('prod') or {}).get('kpis') or []:
            if lab.lower() in str(k.get('l', '')).lower():
                return k
        return None

    def _matf(fid, lab):
        for m in (_FM.get(fid) or {}).get('materiales') or []:
            if lab.lower() in str(m.get('nombre', '')).lower():
                return m
        return None
    # --- registro (parámetros, stock, pedidos)
    _PAR, _STK, _PED = {}, {}, []
    _pm = sorted(p for p in _glm.glob(_osm.path.join(ROOT, '**', 'PEDIDO_MATERIALES_CRITICOS*.xlsx'), recursive=True) if '~$' not in p and 'respaldo' not in p.lower())
    if _pm:
        _wbm = _oxm.load_workbook(_pm[0], data_only=True)
        for _ws in _wbm.worksheets:
            _hd = None
            for _r in _ws.iter_rows(values_only=True):
                _r = list(_r) + [None] * 10
                if _hd is None:
                    _t = [str(v or '').strip().lower() for v in _r]
                    if _t[0] == 'n°' and 'material' in _t:
                        _hd = _t
                    continue
                _g = lambda k: _r[_hd.index(k)] if k in _hd else None
                _mt = str(_g('material') or '').strip()
                if not _mt:
                    continue
                _ti = _ws.title.upper()
                if _ti.startswith('PAR'):
                    _PAR[_mt] = dict(und=_g('unidad'), frente=_g('frente'), destino=_g('destino (descarga)'), envio=_g('se envía en'), cap=_g('capacidad por envío'),
                                     lead=_g('días de anticipación'), minimo=_g('stock mínimo'), fijo=_g('consumo fijo por semana'), adel=_g('adelanto de la semana siguiente'),
                                     bach=_g('bachadas por día'), pbach=_g('cantidad por bachada'), adenv=_g('envíos para la semana siguiente'))
                elif _ti.startswith('STOCK'):
                    _f = _g('fecha')
                    if isinstance(_f, (_dtm.datetime, _dtm.date)) and isinstance(_g('stock'), (int, float)):
                        _f = _f.date() if isinstance(_f, _dtm.datetime) else _f
                        if _mt not in _STK or _f >= _STK[_mt][0]:
                            _STK[_mt] = (_f, float(_g('stock')))
                elif _ti.startswith('PED'):
                    _f = _g('fecha de llegada')
                    if isinstance(_f, (_dtm.datetime, _dtm.date)):
                        _f = _f.date() if isinstance(_f, _dtm.datetime) else _f
                        _PED.append(dict(mat=_mt, fecha=_f.isoformat(), env=_g('envíos'), cant=_g('cantidad'), destino=_g('destino'), estado=str(_g('estado') or 'Pedido')))
    _IT = []

    def _add(nombre, und, stock=None, stock_f=None, consumo=None, falta=None, nota=None, suma_fijo=False, tope=True, pb_auto=None, real_txt=None):
        p = _PAR.get(nombre, {})
        if nombre in _STK and (stock is None or stock_f is None or _STK[nombre][0] >= stock_f):
            stock_f, stock = _STK[nombre]
        _n = lambda k: p.get(k) if isinstance(p.get(k), (int, float)) else None
        cap = _n('cap') if (_n('cap') or 0) > 0 else None
        lead = _n('lead') if _n('lead') is not None else 3
        mn = _n('minimo') or 0
        fijo = _n('fijo')
        adel = _n('adel') or 0
        if adel > 1:
            adel = adel / 100
        adenv = int(_n('adenv') or 0)
        bach = _n('bach')
        pb = _n('pbach') or pb_auto
        cauto = consumo
        proy = None
        if bach and pb:
            consumo = bach * pb
            proy = dict(bach=round(bach, 1), pb=round(pb))
            if cauto:
                nota = (real_txt or 'Ritmo real de las últimas 2 semanas: {real:,.0f} {und} por día').format(real=cauto, und=und or '', nb=cauto / pb, bach=bach, ag=bach * 10)
        elif fijo:
            consumo = ((consumo or 0) + fijo / 6) if suma_fijo else fijo / 6
        csem = consumo * 6 if consumo else None
        dias = (stock / consumo) if (stock is not None and consumo) else None
        prog = [x for x in _PED if x['mat'] == nombre and x['fecha'] > _hoy.isoformat() and not x['estado'].lower().startswith('lleg')]
        _pc = lambda x: x['cant'] if isinstance(x['cant'], (int, float)) else ((x['env'] or 0) * (cap or 0))
        prog_c = sum(_pc(x) for x in prog)
        # semana: desde mañana hasta el sábado (días de trabajo lunes a sábado)
        _d = _hoy + _dtm.timedelta(days=1)
        _sem = []
        while True:
            if _d.weekday() != 6:
                _sem.append(_d)
            if _d.weekday() == 5:
                break
            _d += _dtm.timedelta(days=1)
        plan, pedir = [], None
        if consumo:
            s = stock if stock is not None else 0.0
            lim = None
            if tope and falta is not None:
                lim = max(0.0, falta - (stock or 0) - prog_c)
            tot = 0.0
            pp, ps = {}, {}

            def _llega(d, q, sig=False, libre=False):
                nonlocal s, tot
                if lim is not None and not libre:
                    q = min(q, lim - tot)
                if q <= 0:
                    return False
                if cap:
                    q = cap
                s += q
                tot += q
                pp[d] = pp.get(d, 0) + q
                if sig:
                    ps[d] = ps.get(d, 0) + q
                return True
            for d in _sem:
                s += sum(_pc(x) for x in prog if x['fecha'] == d.isoformat())
                while s - consumo < mn:
                    if not _llega(d, (mn + consumo - s) if not cap else cap):
                        break
                s -= consumo
            meta_fin = mn + adel * (consumo * 6)
            dfin = [d for d in _sem if d.weekday() == 4] or _sem[-1:]
            while _sem and s < meta_fin - 1e-6:
                if not _llega(dfin[0], (meta_fin - s) if not cap else cap, sig=True):
                    break
            # envíos fijos que llegan el viernes (a más tardar el sábado) para la semana siguiente
            _resta = (falta - consumo * len(_sem)) if falta is not None else None
            if _sem and adenv and (_resta is None or _resta > 0):
                for _i in range(adenv):
                    _llega(dfin[0], cap or consumo * 6, sig=True, libre=True)
            if not cap and pp:
                _d0 = min(pp)
                pp, ps = {_d0: sum(pp.values())}, ({_d0: sum(ps.values())} if ps else {})
            for d in sorted(pp):
                q = pp[d]
                _pl = dict(fecha=d.isoformat(), cant=round(q), env=(round(q / cap) if cap else None))
                if ps.get(d):
                    _pl['sig'] = round(ps[d] / cap) if cap else round(ps[d])
                plan.append(_pl)
            pedir = dict(cant=round(tot), env=(round(tot / cap) if cap else None))
            if plan:
                pedir['antes'] = (_dtm.date.fromisoformat(plan[0]['fecha']) - _dtm.timedelta(days=int(lead))).isoformat()
                if pedir['antes'] < _hoy.isoformat():
                    pedir['antes'] = _hoy.isoformat()
        _IT.append(dict(nombre=nombre, und=und or p.get('und'), frente=p.get('frente'), destino=p.get('destino'), envio=p.get('envio'), cap=cap, lead=lead, minimo=mn or None,
                        stock=round(stock) if stock is not None else None, stock_f=stock_f.isoformat() if stock_f else None,
                        consumo=round(consumo, 1) if consumo else None, consumo_sem=round(csem) if csem else None, dias=round(dias, 1) if dias is not None else None,
                        falta=round(falta) if falta is not None else None, falta_env=(_mtm.ceil(falta / cap) if (falta and cap) else None), adel=adel or None, adel_env=adenv or None, proy=proy,
                        prog=sorted(prog, key=lambda x: x['fecha']), prog_c=round(prog_c) if prog_c else 0, plan=plan, pedir=pedir,
                        semana=[_sem[0].isoformat(), _sem[-1].isoformat()] if _sem else None,
                        nota=nota if not (fijo and suma_fijo and cauto) else 'base ≈ %d + otros frentes %d %s por semana' % (round(cauto * 6), round(fijo), und or '')))

    # CQS-1hp: lo que falta de agregado × dosis real (gal por m³ de agregado de los partes)
    _ag = EST.get('agregado_mp') or {}
    _ge = _serie('micro', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal', 21)
    _ga = _serie('micro', r'(?:Agregado|Arena[^0-9]{0,8})\s+([\d][\d\s.,]*)\s*m3', 21)
    _dos = (_ge / _ga) if (_ge and _ga) else 50.0
    _add('Emulsión CQS-1hp', 'gal', consumo=_serie('micro', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal'),
         falta=(_ag.get('nec_total') or 0) * _dos if _ag.get('nec_total') else None, nota='%.0f gal por m³ de agregado' % _dos,
         pb_auto=_dos * 10, real_txt='Ritmo real de las últimas 2 semanas: {real:,.0f} gal por día (≈ {nb:.0f} bachadas) · a {bach:.0f} bachadas por día van {ag:,.0f} m³ de agregado por día')
    # Líquido de imprimación: ml que faltan × ancho × tasa
    _anch = 3.0
    _fi = 0.0
    for _c in (_FM.get('imprimacion') or {}).get('pend_res') or []:
        _ml = (_c.get('li') or 0) + (_c.get('ld') or 0)
        _ts = 1.0 if 'imprim' in str(_c.get('capa', '')).lower() else 0.5
        _fi += _ml * _anch * _ts / 3.785
    _add('Líquido de imprimación', 'gal', consumo=_serie('imprimacion', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal'), falta=_fi or None,
         nota='imprimación 1.0 l/m² en el XIV · riego de liga 0.5 l/m² en el XV')
    # CSS-1h: planta de suelos
    _k = _kpi('planta', 'Emulsión en el tanque')
    _m = _matf('planta', 'Emulsión CSS')
    _st = _k.get('v') if _k else None
    _al = _num((_rem.search(r'alcanza\s+([\d.,]+)\s*d', str(_k.get('s', ''))) or [None, None])[1]) if _k else None
    _sf = _rem.search(r'al\s+(\d{1,2})/(\d{1,2})', str((_k or {}).get('g', '')))
    _sfd = _dtm.date(_hoy.year, int(_sf.group(2)), int(_sf.group(1))) if _sf else _hoy
    _add('Emulsión CSS-1h', 'gal', stock=_st, stock_f=_sfd, consumo=(_st / _al) if (_st and _al) else None,
         falta=max(0.0, (_m.get('meta') or 0) - (_m.get('hecho') or 0)) if _m else None)
    # Cemento planta de suelos: 116 big bags para 14,401 m³ de mezcla del XV
    _kc = _kpi('planta', 'Cemento')
    _mb = _matf('planta', 'Base emulsión preparada')
    _rit = _num((_rem.search(r'([\d.,]+)\s*m', str((_FM.get('planta') or {}).get('ritmo', ''))) or [None, None])[1])
    _dbb = 116 / 14400.57
    _scf = _rem.search(r'al\s+(\d{1,2})/(\d{1,2})', str((_kc or {}).get('s', '')))
    _add('Cemento (planta de suelos)', 'big bags', stock=_kc.get('v') if _kc else None,
         stock_f=_dtm.date(_hoy.year, int(_scf.group(2)), int(_scf.group(1))) if _scf else None,
         consumo=(_rit * _dbb) if _rit else None, falta=max(0.0, ((_mb.get('meta') or 0) - (_mb.get('hecho') or 0)) * _dbb) if _mb else None, suma_fijo=True, tope=False)
    # Cemento cunetas: lo que falta según la planta de concreto
    _fc = None
    for _p in EST.get('puntos', []) or []:
        if 'concreto' in str(_p.get('nombre', '')).lower():
            for _x in ((_p.get('stock') or {}).get('items') or []):
                if 'cemento' in str(_x.get('l', '')).lower():
                    _fc = _x.get('v')
    _add('Cemento (cunetas)', 'big bags', consumo=_serie('cunetas', r'[Cc]emento\s+([\d.,]+)\s*big'), falta=_fc)
    EST['matcrit'] = dict(fecha=_hoy.isoformat(), items=_IT)
except Exception as _e:
    print('materiales criticos', _e)
'''


PY_MAT = r'''# ---------- materiales críticos — parche 29/11 materiales criticos v4 (bachadas, envíos para la semana siguiente y descarga)
try:
    import glob as _glm, openpyxl as _oxm, os as _osm, re as _rem, datetime as _dtm, math as _mtm
    _FM = {f.get('id'): f for f in EST.get('frentes', [])}
    _hoy = _dtm.date.fromisoformat(str(EST.get('fecha_corte') or _dtm.date.today().isoformat())[:10])
    _DO = EST.get('dia_obs', {}) or {}

    def _num(t):
        try:
            return float(str(t).replace(' ', '').replace(',', ''))
        except Exception:
            return None

    def _serie(fid, pat, dias=14):
        _v = []
        for k, o in sorted((_DO.get(fid) or {}).items()):
            try:
                d = _dtm.date.fromisoformat(k)
            except Exception:
                continue
            if (_hoy - d).days > dias or d > _hoy:
                continue
            tot = 0
            for t in (o.get('partes') or []):
                for m in _rem.findall(pat, t):
                    x = _num(m)
                    if x:
                        tot += x
            if tot:
                _v.append(tot)
        return sum(_v) / len(_v) if _v else None

    def _kpi(fid, lab):
        for k in ((_FM.get(fid) or {}).get('prod') or {}).get('kpis') or []:
            if lab.lower() in str(k.get('l', '')).lower():
                return k
        return None

    def _matf(fid, lab):
        for m in (_FM.get(fid) or {}).get('materiales') or []:
            if lab.lower() in str(m.get('nombre', '')).lower():
                return m
        return None
    # --- registro (parámetros, stock, pedidos)
    _PAR, _STK, _PED = {}, {}, []
    _pm = sorted(p for p in _glm.glob(_osm.path.join(ROOT, '**', 'PEDIDO_MATERIALES_CRITICOS*.xlsx'), recursive=True) if '~$' not in p and 'respaldo' not in p.lower())
    if _pm:
        _wbm = _oxm.load_workbook(_pm[0], data_only=True)
        for _ws in _wbm.worksheets:
            _hd = None
            for _r in _ws.iter_rows(values_only=True):
                _r = list(_r) + [None] * 10
                if _hd is None:
                    _t = [str(v or '').strip().lower() for v in _r]
                    if _t[0] == 'n°' and 'material' in _t:
                        _hd = _t
                    continue
                _g = lambda k: _r[_hd.index(k)] if k in _hd else None
                _mt = str(_g('material') or '').strip()
                if not _mt:
                    continue
                _ti = _ws.title.upper()
                if _ti.startswith('PAR'):
                    _PAR[_mt] = dict(und=_g('unidad'), frente=_g('frente'), destino=_g('destino (descarga)'), envio=_g('se envía en'), cap=_g('capacidad por envío'),
                                     lead=_g('días de anticipación'), minimo=_g('stock mínimo'), fijo=_g('consumo fijo por semana'), adel=_g('adelanto de la semana siguiente'),
                                     bach=_g('bachadas por día'), pbach=_g('cantidad por bachada'), adenv=_g('envíos para la semana siguiente'), traslado=_g('traslado al frente'))
                elif _ti.startswith('STOCK'):
                    _f = _g('fecha')
                    if isinstance(_f, (_dtm.datetime, _dtm.date)) and isinstance(_g('stock'), (int, float)):
                        _f = _f.date() if isinstance(_f, _dtm.datetime) else _f
                        if _mt not in _STK or _f >= _STK[_mt][0]:
                            _STK[_mt] = (_f, float(_g('stock')))
                elif _ti.startswith('PED'):
                    _f = _g('fecha de llegada')
                    if isinstance(_f, (_dtm.datetime, _dtm.date)):
                        _f = _f.date() if isinstance(_f, _dtm.datetime) else _f
                        _PED.append(dict(mat=_mt, fecha=_f.isoformat(), env=_g('envíos'), cant=_g('cantidad'), destino=_g('destino'), estado=str(_g('estado') or 'Pedido')))
    _IT = []

    def _add(nombre, und, stock=None, stock_f=None, consumo=None, falta=None, nota=None, suma_fijo=False, tope=True, pb_auto=None, real_txt=None):
        p = _PAR.get(nombre, {})
        if nombre in _STK and (stock is None or stock_f is None or _STK[nombre][0] >= stock_f):
            stock_f, stock = _STK[nombre]
        _n = lambda k: p.get(k) if isinstance(p.get(k), (int, float)) else None
        cap = _n('cap') if (_n('cap') or 0) > 0 else None
        lead = _n('lead') if _n('lead') is not None else 3
        mn = _n('minimo') or 0
        fijo = _n('fijo')
        adel = _n('adel') or 0
        if adel > 1:
            adel = adel / 100
        adenv = int(_n('adenv') or 0)
        bach = _n('bach')
        pb = _n('pbach') or pb_auto
        cauto = consumo
        proy = None
        if bach and pb:
            consumo = bach * pb
            proy = dict(bach=round(bach, 1), pb=round(pb))
            if cauto:
                nota = (real_txt or 'Ritmo real de las últimas 2 semanas: {real:,.0f} {und} por día').format(real=cauto, und=und or '', nb=cauto / pb, bach=bach, ag=bach * 10)
        elif fijo:
            consumo = ((consumo or 0) + fijo / 6) if suma_fijo else fijo / 6
        csem = consumo * 6 if consumo else None
        dias = (stock / consumo) if (stock is not None and consumo) else None
        prog = [x for x in _PED if x['mat'] == nombre and x['fecha'] > _hoy.isoformat() and not x['estado'].lower().startswith('lleg')]
        _pc = lambda x: x['cant'] if isinstance(x['cant'], (int, float)) else ((x['env'] or 0) * (cap or 0))
        prog_c = sum(_pc(x) for x in prog)
        # semana: desde mañana hasta el sábado (días de trabajo lunes a sábado)
        _d = _hoy + _dtm.timedelta(days=1)
        _sem = []
        while True:
            if _d.weekday() != 6:
                _sem.append(_d)
            if _d.weekday() == 5:
                break
            _d += _dtm.timedelta(days=1)
        plan, pedir = [], None
        if consumo:
            s = stock if stock is not None else 0.0
            lim = None
            if tope and falta is not None:
                lim = max(0.0, falta - (stock or 0) - prog_c)
            tot = 0.0
            pp, ps = {}, {}

            def _llega(d, q, sig=False, libre=False):
                nonlocal s, tot
                if lim is not None and not libre:
                    q = min(q, lim - tot)
                if q <= 0:
                    return False
                if cap:
                    q = cap
                s += q
                tot += q
                pp[d] = pp.get(d, 0) + q
                if sig:
                    ps[d] = ps.get(d, 0) + q
                return True
            for d in _sem:
                s += sum(_pc(x) for x in prog if x['fecha'] == d.isoformat())
                while s - consumo < mn:
                    if not _llega(d, (mn + consumo - s) if not cap else cap):
                        break
                s -= consumo
            meta_fin = mn + adel * (consumo * 6)
            dfin = [d for d in _sem if d.weekday() == 4] or _sem[-1:]
            while _sem and s < meta_fin - 1e-6:
                if not _llega(dfin[0], (meta_fin - s) if not cap else cap, sig=True):
                    break
            # envíos fijos que llegan el viernes (a más tardar el sábado) para la semana siguiente
            _resta = (falta - consumo * len(_sem)) if falta is not None else None
            if _sem and adenv and (_resta is None or _resta > 0):
                for _i in range(adenv):
                    _llega(dfin[0], cap or consumo * 6, sig=True, libre=True)
            if not cap and pp:
                _d0 = min(pp)
                pp, ps = {_d0: sum(pp.values())}, ({_d0: sum(ps.values())} if ps else {})
            for d in sorted(pp):
                q = pp[d]
                _pl = dict(fecha=d.isoformat(), cant=round(q), env=(round(q / cap) if cap else None))
                if ps.get(d):
                    _pl['sig'] = round(ps[d] / cap) if cap else round(ps[d])
                plan.append(_pl)
            pedir = dict(cant=round(tot), env=(round(tot / cap) if cap else None))
            if plan:
                pedir['antes'] = (_dtm.date.fromisoformat(plan[0]['fecha']) - _dtm.timedelta(days=int(lead))).isoformat()
                if pedir['antes'] < _hoy.isoformat():
                    pedir['antes'] = _hoy.isoformat()
        _IT.append(dict(nombre=nombre, und=und or p.get('und'), frente=p.get('frente'), destino=p.get('destino'), traslado=p.get('traslado'), envio=p.get('envio'), cap=cap, lead=lead, minimo=mn or None,
                        stock=round(stock) if stock is not None else None, stock_f=stock_f.isoformat() if stock_f else None,
                        consumo=round(consumo, 1) if consumo else None, consumo_sem=round(csem) if csem else None, dias=round(dias, 1) if dias is not None else None,
                        falta=round(falta) if falta is not None else None, falta_env=(_mtm.ceil(falta / cap) if (falta and cap) else None), adel=adel or None, adel_env=adenv or None, proy=proy,
                        prog=sorted(prog, key=lambda x: x['fecha']), prog_c=round(prog_c) if prog_c else 0, plan=plan, pedir=pedir,
                        semana=[_sem[0].isoformat(), _sem[-1].isoformat()] if _sem else None,
                        nota=nota if not (fijo and suma_fijo and cauto) else 'base ≈ %d + alcantarillas %d %s por semana' % (round(cauto * 6), round(fijo), und or '')))

    # CQS-1hp: lo que falta de agregado × dosis real (gal por m³ de agregado de los partes)
    _ag = EST.get('agregado_mp') or {}
    _ge = _serie('micro', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal', 21)
    _ga = _serie('micro', r'(?:Agregado|Arena[^0-9]{0,8})\s+([\d][\d\s.,]*)\s*m3', 21)
    _dos = (_ge / _ga) if (_ge and _ga) else 50.0
    _add('Emulsión CQS-1hp', 'gal', consumo=_serie('micro', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal'),
         falta=(_ag.get('nec_total') or 0) * _dos if _ag.get('nec_total') else None, nota='%.0f gal por m³ de agregado' % _dos,
         pb_auto=_dos * 10, real_txt='Ritmo real de las últimas 2 semanas: {real:,.0f} gal por día (≈ {nb:.0f} bachadas) · a {bach:.0f} bachadas por día van {ag:,.0f} m³ de agregado por día')
    # Líquido de imprimación: ml que faltan × ancho × tasa
    _anch = 3.0
    _fi = 0.0
    for _c in (_FM.get('imprimacion') or {}).get('pend_res') or []:
        _ml = (_c.get('li') or 0) + (_c.get('ld') or 0)
        _ts = 1.0 if 'imprim' in str(_c.get('capa', '')).lower() else 0.5
        _fi += _ml * _anch * _ts / 3.785
    _add('Líquido de imprimación', 'gal', consumo=_serie('imprimacion', r'Emulsi[oó]n\s+([\d][\d\s.,]*)\s*gal'), falta=_fi or None,
         nota='imprimación 1.0 l/m² en el XIV · riego de liga 0.5 l/m² en el XV')
    # CSS-1h: planta de suelos
    _k = _kpi('planta', 'Emulsión en el tanque')
    _m = _matf('planta', 'Emulsión CSS')
    _st = _k.get('v') if _k else None
    _al = _num((_rem.search(r'alcanza\s+([\d.,]+)\s*d', str(_k.get('s', ''))) or [None, None])[1]) if _k else None
    _sf = _rem.search(r'al\s+(\d{1,2})/(\d{1,2})', str((_k or {}).get('g', '')))
    _sfd = _dtm.date(_hoy.year, int(_sf.group(2)), int(_sf.group(1))) if _sf else _hoy
    _add('Emulsión CSS-1h', 'gal', stock=_st, stock_f=_sfd, consumo=(_st / _al) if (_st and _al) else None,
         falta=max(0.0, (_m.get('meta') or 0) - (_m.get('hecho') or 0)) if _m else None)
    # Cemento planta de suelos: 116 big bags para 14,401 m³ de mezcla del XV
    _kc = _kpi('planta', 'Cemento')
    _mb = _matf('planta', 'Base emulsión preparada')
    _rit = _num((_rem.search(r'([\d.,]+)\s*m', str((_FM.get('planta') or {}).get('ritmo', ''))) or [None, None])[1])
    _dbb = 116 / 14400.57
    _scf = _rem.search(r'al\s+(\d{1,2})/(\d{1,2})', str((_kc or {}).get('s', '')))
    _add('Cemento (planta de suelos)', 'big bags', stock=_kc.get('v') if _kc else None,
         stock_f=_dtm.date(_hoy.year, int(_scf.group(2)), int(_scf.group(1))) if _scf else None,
         consumo=(_rit * _dbb) if _rit else None, falta=max(0.0, ((_mb.get('meta') or 0) - (_mb.get('hecho') or 0)) * _dbb) if _mb else None, suma_fijo=True, tope=False)
    # Cemento cunetas: lo que falta según la planta de concreto
    _fc = None
    for _p in EST.get('puntos', []) or []:
        if 'concreto' in str(_p.get('nombre', '')).lower():
            for _x in ((_p.get('stock') or {}).get('items') or []):
                if 'cemento' in str(_x.get('l', '')).lower():
                    _fc = _x.get('v')
    _add('Cemento (cunetas)', 'big bags', consumo=_serie('cunetas', r'[Cc]emento\s+([\d.,]+)\s*big'), falta=_fc)
    EST['matcrit'] = dict(fecha=_hoy.isoformat(), items=_IT)
except Exception as _e:
    print('materiales criticos', _e)
'''


PY_CLN = r'''# ---------- tablero: textos sin fuentes ni notas internas — parche 29/11 limpiar fuentes
try:
    import re as _rcl
    _CL = [
        (r'^Seg[uú]n\s+(?:el\s+|la\s+)?(?:reporte|parte|cuaderno)(?:\s+\d{1,2}/\d{1,2}(?:/\d{2,4})?)?(?:\s*\([^)]*\))?(?:\s+y\s+(?:el\s+)?cuaderno)?\s*:\s*', ''),
        (r'^Parte\s+(?:del\s+)?(?:capataz|WhatsApp)\s+\d{1,2}/\d{1,2}(?:/\d{2,4})?(?:\s+\d{1,2}:\d{2})?(?:\s*\([^)]*\))?\s*[:·]\s*', ''),
        (r'^Parte\s+fechado\s+', ''),
        (r'^Reporte\s+\d{1,2}/\d{1,2}(?:/\d{2,4})?(?:\s*\([^)]*\))?\s*[:·]\s*', ''),
        (r'\s*\((?:dato|confirmado|confirmaci[oó]n|indicaci[oó]n)\s+(?:de|por)\s+Crhistian[^)]*\)', ''),
        (r'\s*,?\s*\(?seg[uú]n\s+(?:la\s+confirmaci[oó]n\s+de\s+|el\s+criterio\s+de\s+)?Crhistian(?:\s+(?:el|del)?\s*\d{1,2}/\d{1,2})?\s*\)?', ''),
        (r'\s*,?\s*seg[uú]n\s+(?:el\s+|la\s+|los\s+)?(?:cuaderno|residente|parte|reporte|metrado|levantamiento|capataz)(?:\s+de\s+planta)?(?:\s+\(\d{1,2}/\d{1,2}(?:/\d{2,4})?\))?(?:\s+y\s+(?:el\s+)?cuaderno)?', ''),
        (r'\s*\((?:el\s+)?parte\s+(?:dice|indica|reporta)[^)]*\)', ''),
        (r'\s*·?\s*(?:el\s+)?[Pp]arte\s+(?:dice|indica)\s+[^·;.]*[;.]?', ''),
        (r'\s*[—–-]\s*CONFIRMAR[^.·;]*', ''),
        (r'\s*·?\s*\(?(?:por\s+)?[Cc]onfirmar(?:\s+(?:si|con|el|la|año|fecha|falla|placa|estado|descripci[oó]n)[^·;.)]*)?\)?', ''),
        (r'\s*·?\s*OJO:[^·]*', ''),
        (r'\s*\(no figura en el reporte[^)]*\)', ''),
        (r'^Levantamiento\s+(\d{1,2}/\d{1,2})$', r'al \1'),
        (r'\s*·?\s*placa\s+le[ií]da[^·]*', ''),
        (r'\s*\(en S-\d+,\s*verificar\)', ''),
        (r'\(Crhistian,\s*\d{1,2}/\d{1,2},\s*', '('),
        (r'\s*\((?:parte de|aclarado por|indicaci[oó]n de)\s+[^)]*\)', ''),
        (r',\s*Crhistian\)', ')'),
        (r'\s*\(Crhistian[^)]*\)', ''),
        (r'^Crhistian,\s*\d{1,2}/\d{1,2}:\s*', ''),
        (r'\s*\([A-Z]{1,2}\d{1,3}\)', ''),
        (r'\s*\b[A-Z]{1,2}\d{1,3}\s+ajustad[oa][^·]*', ''),
        (r'\s*[—–-]\s*al cerrar, ajustar [A-Z]{1,2}\d{1,3}[^·]*', ''),
        (r'\s*·?\s*Control por pasos en hoja [^·]*', ''),
        (r'\s*\((?:hoja|Excel)\s+[^)]*\)', ''),
        (r'\b[Ll]evantamiento\s+(\d{1,2}/\d{1,2})', r'al \1'),
        (r'\s*\(corregido[^)]*\)', ''),
        (r'^Metrado(?:\s+OA)?:\s*', ''),
    ]
    _CLC = [(_rcl.compile(a), b) for a, b in _CL]

    def _cln(s):
        if not isinstance(s, str) or s.startswith('data:') or len(s) < 6:
            return s
        t = s
        for rx, rp in _CLC:
            t = rx.sub(rp, t)
        if _rcl.search(r'[Vv]erificar|\bdice\b|se tom[oó]|^⚠', t):
            _sg = [g for g in _rcl.split(r'\s+·\s+', t) if not _rcl.search(r'[Vv]erificar|\bdice\b|se tom[oó]|^\s*⚠', g)]
            t = ' · '.join(_sg)
        t = t.replace('sin dato todavía: el capataz lo reporta en el parte de cada día', 'sin dato')
        if t == s:
            return s
        t = _rcl.sub(r'\s*·\s*(?:·\s*)+', ' · ', t)
        t = _rcl.sub(r'^\s*[·;,:]\s*|\s*[·;,]\s*$', '', t)
        t = _rcl.sub(r'\(\s*\)', '', t)
        t = _rcl.sub(r',\s*([:.;])', r'\1', t)
        t = _rcl.sub(r'\s{2,}', ' ', t).strip()
        return (t[:1].upper() + t[1:]) if t and s[:1].isupper() else t

    def _clw(o):
        if isinstance(o, dict):
            for k in list(o):
                if k in ('fuente', 'guardado', 'partes', 'foto'):
                    continue
                o[k] = _clw(o[k])
            return o
        if isinstance(o, list):
            r = [_clw(v) for v in o]
            return [v for v in r if not (isinstance(v, str) and (not v.strip() or v.lstrip().startswith('⚠')))]
        return _cln(o)
    _clw(EST)
except Exception as _e:
    print('limpiar fuentes', _e)
'''


PY_VAL = r'''# ---------- mapa: tramos a valorizar — parche 28/11 tramos a valorizar
try:
    import glob as _glv, openpyxl as _oxv, datetime as _dtv, os as _osv
    _best = None
    for _pv in _glv.glob(_osv.path.join(ROOT, '**', 'TRAMOS_A_VALORIZAR*.xlsx'), recursive=True):
        if '~$' in _pv or 'respaldo' in _pv.lower():
            continue
        try:
            _wv = _oxv.load_workbook(_pv, data_only=True).worksheets[0]
        except Exception:
            continue
        _mes, _hdr, _tv = None, None, []
        for _r in _wv.iter_rows(values_only=True):
            _r = list(_r) + [None] * 14
            if _hdr is None:
                for _i, _v in enumerate(_r[:-1]):
                    if isinstance(_v, str) and _v.strip().lower().startswith('mes a valorizar') and isinstance(_r[_i + 1], (_dtv.datetime, _dtv.date)):
                        _mes = _r[_i + 1]
                if str(_r[0] or '').strip() == 'N°' and any('del' in str(v or '').lower() for v in _r):
                    _hdr = [str(v or '').strip().lower() for v in _r]
                continue
            _a, _b = _r[6], _r[7]
            if not (isinstance(_a, (int, float)) and isinstance(_b, (int, float)) and _b > _a):
                continue
            _p = _r[2]
            if isinstance(_p, str):
                try:
                    _p = float(_p.replace('%', '').strip()) / 100
                except Exception:
                    _p = None
            elif isinstance(_p, (int, float)) and _p > 1:
                _p = _p / 100
            _fc = _r[10]
            _tv.append(dict(comp=str(_r[1] or '').strip() or None, pct=_p, ruta=str(_r[3] or '').strip() or None, tramo=str(_r[4] or '').strip() or None,
                            sector=str(_r[5] or '').strip() or None, a=float(_a), b=float(_b), obs=str(_r[9] or '').strip() or None,
                            fecha=_fc.strftime('%Y-%m-%d') if isinstance(_fc, (_dtv.datetime, _dtv.date)) else (str(_fc).strip() if _fc else None),
                            nota=str(_r[11] or '').strip() or None))
        if not _tv:
            continue
        _key = (_mes.strftime('%Y-%m') if _mes else '', _osv.path.getmtime(_pv))
        if _best is None or _key > _best[0]:
            _M = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'setiembre', 'octubre', 'noviembre', 'diciembre']
            _best = (_key, dict(mes=(_M[_mes.month - 1].capitalize() + ' ' + str(_mes.year)) if _mes else None, tramos=_tv))
    if _best:
        EST['valorizar'] = _best[1]
except Exception as _e:
    print('mapa valorizar', _e)
'''


PY_EQ = r'''# ---------- mapa: equipos malogrados — parche 28/11 equipos malogrados
try:
    import glob as _gle, openpyxl as _oxe, datetime as _dte, os as _ose, base64 as _b64e
    _pe = sorted(p for p in _gle.glob(_ose.path.join(ROOT, '**', 'EQUIPOS_MALOGRADOS*.xlsx'), recursive=True) if 'respaldo' not in p.lower() and '~$' not in p)
    _EQ = []
    if _pe:
        _dir = _ose.path.join(_ose.path.dirname(_pe[0]), 'FOTOS EQUIPOS MALOGRADOS')

        def _fotoe(nm):
            if not nm:
                return None
            nm = str(nm).strip()
            _c = _ose.path.join(_dir, nm)
            if _ose.path.isdir(_c):
                _fs = sorted(f for f in _ose.listdir(_c) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')))
                _c = _ose.path.join(_c, _fs[0]) if _fs else None
            elif not _ose.path.isfile(_c):
                _m = sorted(f for f in (_ose.listdir(_dir) if _ose.path.isdir(_dir) else []) if f.lower().startswith(_ose.path.splitext(nm)[0].lower()))
                _c = _ose.path.join(_dir, _m[0]) if _m else None
            if not _c or not _ose.path.isfile(_c):
                return None
            try:
                from PIL import Image as _Ime, ImageOps as _IOe
                import io as _ioe
                _im0 = _Ime.open(_c)
                try:
                    _g = _im0.getexif().get_ifd(0x8825)
                    _dm = lambda v: float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600
                    _GPS[nm] = ((-1 if _g[1] == 'S' else 1) * _dm(_g[2]), (-1 if _g[3] == 'W' else 1) * _dm(_g[4]))
                except Exception:
                    pass
                _im = _IOe.exif_transpose(_im0).convert('RGB')
                _im.thumbnail((1000, 1000))
                _bf = _ioe.BytesIO()
                _im.save(_bf, 'JPEG', quality=72, optimize=True)
                return 'data:image/jpeg;base64,' + _b64e.b64encode(_bf.getvalue()).decode()
            except Exception:
                if _ose.path.getsize(_c) < 450000:
                    return 'data:image/%s;base64,' % ('png' if _c.lower().endswith('.png') else 'jpeg') + _b64e.b64encode(open(_c, 'rb').read()).decode()
                return None

        _GPS = {}
        _ws = _oxe.load_workbook(_pe[0], data_only=True).worksheets[0]
        _ini = False
        for _r in _ws.iter_rows(values_only=True):
            if not _ini:
                _ini = bool(_r) and str(_r[0] or '').strip() == 'N°' and any('falla' in str(v or '').lower() for v in _r)
                continue
            _r = list(_r) + [None] * 16
            if not ((_r[3] or _r[4]) and _r[5]):
                continue
            _fe = _r[1]
            _EQ.append(dict(
                fecha=_fe.strftime('%Y-%m-%d') if isinstance(_fe, (_dte.datetime, _dte.date)) else None,
                frente=str(_r[2] or '').strip() or None, equipo=str(_r[3] or '').strip() or None, codigo=str(_r[4] or '').strip() or None,
                falla=str(_r[5]).strip(), km=float(_r[6]) if isinstance(_r[6], (int, float)) else None,
                lado=str(_r[7] or '').strip().upper() or None, lugar=str(_r[8] or '').strip() or None,
                lat=float(_r[9]) if isinstance(_r[9], (int, float)) else None, lon=float(_r[10]) if isinstance(_r[10], (int, float)) else None,
                resp=str(_r[11] or '').strip() or None, estado=str(_r[12] or 'Inoperativo').strip(),
                fecha_op=_r[13].strftime('%Y-%m-%d') if isinstance(_r[13], (_dte.datetime, _dte.date)) else None,
                foto=_fotoe(_r[14]), obs=str(_r[15] or '').strip() or None))
            _q = _EQ[-1]
            if _q['lat'] is None and _q['km'] is None and not _q['lugar'] and str(_r[14] or '').strip() in _GPS:
                _q['lat'], _q['lon'] = _GPS[str(_r[14]).strip()]     # sin ubicación en el Excel: se usa el GPS de la foto
    EST['equipos'] = _EQ
except Exception as _e:
    print('mapa equipos', _e)
'''


DD_OLD = """            _dd(_fid, d, f"{capa}{_ld(r[cL])} km {_kf(r[cI])} → {_kf(r[cFi])} ({abs(r[cFi] - r[cI]):,.0f} m)" + (f" · {tipo}" if tipo else ''))
"""
DD_NEW = """            _lg = r[_c('long')] if _c('long') is not None else None   # parche 29/11 longitud escrita a mano (curvas)
            if isinstance(_lg, (int, float)) and abs(_lg - abs(r[cFi] - r[cI])) > 1:
                _ob = ' '.join(str(x) for x in r if isinstance(x, str)).lower()
                _ds = 'en curvas' if 'curva' in _ob else 'en tramos sueltos'
                _lo = 'ambos lados' if 'AMBOS' in str(r[cL] or '').upper() else _ld(r[cL])
                _dd(_fid, d, f"{capa}{_lo} · {_lg:,.0f} m {_ds} entre km {_kf(min(r[cI], r[cFi]))} y {_kf(max(r[cI], r[cFi]))}" + (f" · {tipo}" if tipo else ''))
            else:
                _dd(_fid, d, f"{capa}{_ld(r[cL])} km {_kf(r[cI])} → {_kf(r[cFi])} ({abs(r[cFi] - r[cI]):,.0f} m)" + (f" · {tipo}" if tipo else ''))
"""

LG_A0 = "_cov, _dias, MP_ULT = {}, {}, None\n"
LG_N0 = """_cov, _dias, MP_ULT = {}, {}, None
_MP_LC = None   # parche 30/11 longitud real en producción de micro (curvas / sobreancho)
for _hr in WB['mp']['TRAMOS'].iter_rows(min_row=1, max_row=13, values_only=True):
    for _ci, _hv in enumerate(_hr):
        if _MP_LC is None and isinstance(_hv, str) and _hv.strip().lower().startswith('long'):
            _MP_LC = _ci
_MP_FIX = {('2026-11-27', 268200.0, 272560.0): 450.0, ('2026-11-28', 254050.0, 254200.0): 350.0, ('2026-11-28', 256000.0, 265450.0): 150.0}
"""
LG_A1 = "    _dias[r[0].date()] = _dias.get(r[0].date(), 0) + (b - a) * (2 if r[4] == 'AMBOS' else 1)\n"
LG_N1 = """    _lgm = r[_MP_LC] if _MP_LC is not None and _MP_LC < len(r) else None
    if not (isinstance(_lgm, (int, float)) and _lgm > 0):
        _lgm = _MP_FIX.get((r[0].date().isoformat(), a, b))
    _dias[r[0].date()] = _dias.get(r[0].date(), 0) + (_lgm if _lgm else (b - a) * (2 if r[4] == 'AMBOS' else 1))
"""

PY_ACO = """# ---------- mapa: acopio de base Ccochapata — parche 01/12 acopio base
try:
    import openpyxl as _oxa, datetime as _dta
    _fa = os.path.join(ROOT, '09 Control por frentes', 'BASE ESTABILIZADA TRAMO VII', 'ACOPIO_BASE_EMULSION_CCOCHAPATA.xlsx')
    if os.path.exists(_fa):
        _wa = _oxa.load_workbook(_fa, data_only=True)['REGISTRO']
        _h = next(r for r in range(1, 40) if _wa.cell(r, 1).value == 'Fecha')
        _cap = _wa.cell(_h - 2, 3).value or 1600
        _vj = _wa.cell(_h - 2, 8).value or 15
        _ing = _sal = 0
        _ult = None
        _vi_u = 0
        for _r in range(_h + 1, _h + 201):
            _d = _wa.cell(_r, 1).value
            if not isinstance(_d, _dta.datetime):
                continue
            _m3 = _wa.cell(_r, 4).value or _vj
            _ing += (_wa.cell(_r, 3).value or 0) * _m3
            _sal += (_wa.cell(_r, 6).value or 0) * _m3
            _ult = _d
            _vi_u = _wa.cell(_r, 3).value or 0
        _stk = _ing - _sal
        for _p in EST.get('puntos', []) or []:
            if 'propuesto 2' in str(_p.get('nombre', '')).lower() or 'ccochapata' in str(_p.get('nombre', '')).lower() and _p.get('tipo') == 'Acopio':
                _p['nombre'] = 'Acopio de base emulsión Ccochapata'
                _p['stock'] = dict(t='Acopio de base emulsión' + (' · al ' + _ult.strftime('%d/%m') if _ult else ''), items=[
                    dict(l='Base emulsión en acopio', v=round(_stk), u='m³', s='%d %% de la capacidad (%s m³)' % (round(_stk / _cap * 100), format(int(_cap), ',')), bad=_stk > _cap),
                    dict(l='Ingresado desde la planta', v=round(_ing), u='m³', s='%d viajes · último día %d viajes' % (round(_ing / _vj), _vi_u)),
                    dict(l='Salida a vía', v=round(_sal), u='m³', s='%d viajes' % round(_sal / _vj))], nota=None)
except Exception as _e:
    print('acopio ccochapata', _e)
"""
ACO_A = "json.dump(dict(estado=EST, restricciones=RX), open(OUT, 'w')"


def patch_py(s):
    if 'parche 27/11 mapa · v4' not in s:
        if PY_ADD_V3 in s:
            s = s.replace(PY_ADD_V3, PY_ADD, 1)
        elif PY_ADD_V2 in s:
            s = s.replace(PY_ADD_V2, PY_ADD, 1)
        elif PY_OLD in s:
            s = s.replace(PY_OLD, PY_ADD, 1)
        else:
            assert s.count(PY_A) == 1, 'ancla json.dump final'
            s = s.replace(PY_A, PY_ADD + PY_A, 1)
    if 'parche 28/11 stock puntos v4' not in s:
        if PY_STK_V3 in s:
            s = s.replace(PY_STK_V3, PY_STK, 1)
        elif PY_STK_V2 in s:
            s = s.replace(PY_STK_V2, PY_STK, 1)
        elif PY_STK_OLD in s:
            s = s.replace(PY_STK_OLD, PY_STK, 1)
        else:
            assert s.count(PY_A) == 1, 'ancla json.dump final'
            s = s.replace(PY_A, PY_STK + PY_A, 1)
    if 'parche 28/11 equipos malogrados' not in s:
        assert s.count(PY_A) == 1, 'ancla json.dump final'
        s = s.replace(PY_A, PY_EQ + PY_A, 1)
    if 'parche 28/11 tramos a valorizar' not in s:
        assert s.count(PY_A) == 1, 'ancla json.dump final'
        s = s.replace(PY_A, PY_VAL + PY_A, 1)
    if 'parche 29/11 equipos y personal' not in s:
        assert s.count(PY_A) == 1, 'ancla json.dump final'
        s = s.replace(PY_A, PY_REC + PY_A, 1) if 'parche 29/11 limpiar fuentes' not in s else s.replace(PY_CLN, PY_REC + PY_CLN, 1)
    if PY_REC_V1 in s:
        s = s.replace(PY_REC_V1, PY_REC, 1)
    if PY_MAT_V1 in s:
        s = s.replace(PY_MAT_V1, PY_MAT, 1)
    if PY_MAT_V2 in s:
        s = s.replace(PY_MAT_V2, PY_MAT, 1)
    if PY_MAT_V3 in s:
        s = s.replace(PY_MAT_V3, PY_MAT, 1)
    if 'parche 29/11 materiales criticos' not in s:
        assert s.count(PY_A) == 1, 'ancla json.dump final'
        s = s.replace(PY_A, PY_MAT + PY_A, 1) if 'parche 29/11 limpiar fuentes' not in s else s.replace(PY_CLN, PY_MAT + PY_CLN, 1)
    if 'parche 29/11 limpiar fuentes' not in s:
        assert s.count(PY_A) == 1, 'ancla json.dump final'
        s = s.replace(PY_A, PY_CLN + PY_A, 1)
    if DD_OLD in s and 'parche 29/11 longitud escrita a mano' not in s:
        s = s.replace(DD_OLD, DD_NEW, 1)
    if 'parche 30/11 longitud real' not in s and LG_A0 in s and LG_A1 in s:
        s = s.replace(LG_A0, LG_N0, 1).replace(LG_A1, LG_N1, 1)
    if 'parche 01/12 acopio base' not in s and s.count(ACO_A) == 1:
        s = s.replace(ACO_A, PY_ACO + ACO_A, 1)
    return s


def patch_html(h):
    for _a, _b in BASE_FIX:
        h = h.replace(_a, _b)
    for _a, _b in BASE_ADD:
        if _b not in h:
            h = h.replace(_a, _b)
    if '/*mapa-v42*/' not in h:
        for old in ('/*mapa-v41*/', '/*mapa-v40*/', '/*mapa-v39*/', '/*mapa-v38*/', '/*mapa-v37*/', '/*mapa-v36*/', '/*mapa-v35*/', '/*mapa-v34*/', '/*mapa-v33*/', '/*mapa-v32*/', '/*mapa-v31*/', '/*mapa-v30*/', '/*mapa-v29*/', '/*mapa-v28*/', '/*mapa-v27*/', '/*mapa-v26*/', '/*mapa-v25*/', '/*mapa-v24*/', '/*mapa-v23*/', '/*mapa-v22*/', '/*mapa-v21*/', '/*mapa-v20*/', '/*mapa-v19*/', '/*mapa-v18*/', '/*mapa-v17*/', '/*mapa-v16*/', '/*mapa-v15*/', '/*mapa-v14*/', '/*mapa-v13*/', '/*mapa-v12*/', '/*mapa-v11*/', '/*mapa-v10*/', '/*mapa-v9*/', '/*mapa-v8*/', '/*mapa-v7*/', '/*mapa-v6*/', '/*mapa-v5*/', '/*mapa-v4*/', '/*mapa-v3*/', '/*mapa-v2*/', '/*mapa-v1*/'):     # versiones anteriores: se reemplazan enteras
            if old in h:
                i = h.index(old)
                j = h.index('function alertsCard(){', i)
                h = h[:i] + h[j:]
        assert h.count('function alertsCard(){') == 1
        h = h.replace('function alertsCard(){', FN + 'function alertsCard(){', 1)
    if KP_X in h:
        h = h.replace(KP_X, KP_N, 1)
    for o, n in ((NAV_O, NAV_N), (RD_O, RD_N), (KP_O, KP_N)):
        if n not in h:
            assert h.count(o) == 1, o[:40]
            h = h.replace(o, n, 1)
    return h



def patch_bt(s):
    """build_tablero.py: las restricciones del corte salen solo de la tabla de la hoja PLAN SEMANAL del F-12 (sin las fijas del motor)."""
    i = s.find("    'co': [['Voladura de la roca fija T-24")
    if i < 0:
        return s
    j = s.find("]],\n", i)
    if j < 0:
        return s
    return s[:i] + "    'co': [],   # restricciones del corte: tabla de la hoja PLAN SEMANAL del F-12\n" + s[j + 4:]


BT_BASE = ("    'base': [['Voladura del corte: la base emulsión solo avanza si el corte libera el km 284 (T-23).', 'Residente / Corte', '', 'PENDIENTE'],\n"
           "             ['Cambio de cuchillas de las motoniveladoras.', 'Equipos', '', 'PENDIENTE']],\n")



BT_MP = ("    'mp': [['Replanteo del componente de mejoramiento.', 'Topografía', '', 'PENDIENTE'],\n"
         "           ['Cambio de llantas de la excavadora neumática.', 'Equipos', '', 'PENDIENTE'],\n"
         "           ['Faltarán 4 viajes de arena y piedra.', 'Producción / cantera', '', 'PENDIENTE']],\n")


def patch_bt_mp(s):
    """build_tablero.py: restricciones vigentes del micropavimento (29/11)."""
    if BT_MP in s:
        return s
    i = s.find("    'mp': [[")
    if i < 0:
        return s
    j = s.find("]],\n", i)
    if j < 0:
        return s
    return s[:i] + BT_MP + s[j + 4:]

def patch_bt_base(s):
    """build_tablero.py: restricciones vigentes de la base estabilizada (29/11)."""
    if BT_BASE in s:
        return s
    i = s.find("    'base': [[")
    if i < 0:
        return s
    j = s.find("]],\n", i)
    if j < 0:
        return s
    return s[:i] + BT_BASE + s[j + 4:]


def aplicar(motor):
    motor, msg = Path(motor), []
    aqui = Path(__file__).resolve().parent
    for nom, fn in (('dash_data.py', patch_py), ('tablero.html', patch_html), ('build_tablero.py', lambda x: patch_bt_mp(patch_bt_base(patch_bt(x))))):
        f = motor / nom
        a = f.read_text(encoding='utf8')
        b = fn(a)
        if b != a:
            f.write_text(b, encoding='utf8')
            msg.append(nom)
    # archivos que acompañan: eje (assets del motor), Leaflet (junto a cada index.html) y la plantilla de puntos (no se pisa)
    cop = [(aqui / 'eje_tramo7.json', motor / 'assets' / 'eje_tramo7.json')]
    for d in (motor, motor.parent):
        cop += [(aqui / 'leaflet.js', d / 'leaflet.js'), (aqui / 'leaflet.css', d / 'leaflet.css')]
    for src, dst in cop:
        if src.exists() and (not dst.exists() or dst.read_bytes() != src.read_bytes()):
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dst)
            msg.append(dst.name)
    pm = motor.parent / 'PUNTOS_MAPA.xlsx'
    if (aqui / 'PUNTOS_MAPA.xlsx').exists() and not pm.exists():
        shutil.copy(aqui / 'PUNTOS_MAPA.xlsx', pm)
        msg.append(pm.name)
    # 27/11: Crhistian pidió quitar los dos puntos de descarga que venían precargados (solo esos dos nombres)
    QUITAR = {'Descarga de cemento · Pte. Vicuñitas', 'Descarga de imprimación'}
    try:
        import openpyxl
        wb = openpyxl.load_workbook(pm)
        ws = wb.worksheets[0]
        n = 0
        for r in range(5, ws.max_row + 1):
            if str(ws.cell(r, 3).value or '').strip() in QUITAR:
                for c in range(2, 9):
                    ws.cell(r, c).value = None
                n += 1
        # 28/11: tipo nuevo «Planta de concreto» en la lista desplegable de la columna B
        nv = 0
        for dv in ws.data_validations.dataValidation:
            if dv.type == 'list' and 'Cantera' in str(dv.formula1):
                f0 = str(dv.formula1)
                if 'Planta de concreto' not in f0:
                    f0 = f0.replace('Planta,', 'Planta,Planta de concreto,')
                if 'Alojamiento' not in f0:
                    f0 = f0.replace('Campamento,', 'Campamento,Alojamiento,')
                if f0 != str(dv.formula1):
                    dv.formula1 = f0
                    nv += 1
        # 28/11: columnas J «capacidad» y K «perímetro»; acopios propuestos 1 y 2 del km 282+500 (una sola vez)
        na = 0
        import copy as _cp
        for col, tit in ((10, 'CAPACIDAD (m³, opcional)'), (11, 'PERÍMETRO (lat,lon; …, opcional)')):
            if not ws.cell(4, col).value:
                ws.cell(4, col).value = tit
                for a in ('font', 'fill', 'alignment', 'border'):
                    setattr(ws.cell(4, col), a, _cp.copy(getattr(ws['I4'], a)))
                for r in range(5, 65):
                    for a in ('font', 'fill', 'alignment', 'border'):
                        setattr(ws.cell(r, col), a, _cp.copy(getattr(ws.cell(r, 9), a)))
                ws.column_dimensions['J' if col == 10 else 'K'].width = 16 if col == 10 else 40
                na += 1
        flag = Path(motor) / '_parches_aplicados' / '.acopios_base_2811b'
        if not flag.exists():
            NUEVOS = [(('Acopio propuesto 1', 'Acopio propuesto de base 1 (comunidad)'),
                       ('Acopio', 'Acopio propuesto 1', '282+480', 'IZQ', -14.725651, -74.071685,
                        'Terreno de la comunidad · base con emulsión, pila de 2.5 a 3 m', None, '2,100 – 2,400', '-14.725377,-74.071824;-14.725481,-74.071721;-14.725570,-74.071598;-14.725666,-74.071476;-14.725747,-74.071384;-14.725810,-74.071330;-14.725801,-74.071506;-14.725792,-74.071706;-14.725789,-74.071877;-14.725614,-74.071877;-14.725444,-74.071874')),
                      (('Acopio propuesto 2', 'Acopio propuesto de base 2 (privado)'),
                       ('Acopio', 'Acopio propuesto 2', '282+520', 'IZQ', -14.72522, -74.071476,
                        'Propiedad privada · base con emulsión, pila de 2.5 a 3 m', None, '1,500 – 1,700', '-14.724970,-74.071540;-14.725022,-74.071476;-14.725110,-74.071399;-14.725199,-74.071346;-14.725303,-74.071326;-14.725463,-74.071295;-14.725377,-74.071445;-14.725318,-74.071568;-14.725254,-74.071667'))]
            for nombres, fila in NUEVOS:
                r = next((r for r in range(5, 65) if str(ws.cell(r, 3).value or '').strip() in nombres), None)
                if r is None:
                    r = next((r for r in range(5, 65) if not ws.cell(r, 3).value), None)
                if r is None:
                    break
                for c, v in zip(range(2, 12), fila):
                    ws.cell(r, c).value = v
                na += 1
            flag.parent.mkdir(parents=True, exist_ok=True)
            flag.write_text('ok', encoding='utf8')
        if n or nv or na:
            wb.save(pm)
            msg.append(f'PUNTOS_MAPA.xlsx (-{n} descargas, +{nv} lista, +{na} acopios/capacidad)')
    except Exception:
        pass
    return msg


if __name__ == '__main__':
    import sys
    p = sys.argv[1]
    h = patch_html(open(p, encoding='utf8').read())
    open(p, 'w', encoding='utf8').write(h)
    print('ok')

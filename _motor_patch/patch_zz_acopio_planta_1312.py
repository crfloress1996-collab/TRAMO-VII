"""Parche 13/12 — Stock del acopio de base emulsión Ccochapata desde la hoja «ACOPIO CCOCHAPATA» del
CONTROL_PRODUCCION_PLANTA_SUELOS_SANTA_CRUZ.xlsx (control que lleva el encargado de planta):
stock = saldo inicial (AG6, «al dd/mm» en AB6) + ingresos al acopio posteriores (registro del acopio) − salidas a vía
de la hoja (viajes y m³ por fila). Si la hoja no existe o no tiene saldo inicial, queda el cálculo anterior.
Se aplica sobre dash_data.py."""
from pathlib import Path

MARCA = '# acopio-pl-v1'
A1 = "        _stk = _ing - _sal\n"
B1 = A1 + r"""        _ACO_PL = None  # acopio-pl-v1: control de la planta (hoja ACOPIO CCOCHAPATA)
        try:
            _wbp = WB.get('pl')
            _wp = _wbp['ACOPIO CCOCHAPATA'] if _wbp is not None and 'ACOPIO CCOCHAPATA' in _wbp.sheetnames else None
            if _wp is not None and isinstance(_wp['AG6'].value, (int, float)):
                _m0 = re.search(r'al (\d{1,2})/(\d{1,2})', str(_wp['AB6'].value or ''))
                _f0 = _dta.date(2026, int(_m0.group(2)), int(_m0.group(1))) if _m0 else None
                _s0 = float(_wp['AG6'].value)
                _sl = {}
                for _r in range(13, 513):
                    _d = _wp.cell(_r, 2).value
                    if not isinstance(_d, _dta.datetime):
                        continue
                    _nv = _wp.cell(_r, 27).value
                    if not isinstance(_nv, (int, float)):
                        _nv = sum(1 for _c in range(7, 27) if _wp.cell(_r, _c).value not in (None, ''))
                    _vm = _wp.cell(_r, 28).value
                    if not isinstance(_vm, (int, float)):
                        _vm = _nv * (_wp.cell(_r, 6).value or _vj)
                    _x = _sl.setdefault(_d.date(), [0, 0])
                    _x[0] += _nv
                    _x[1] += _vm
                _ia = 0
                for _r in range(_h + 1, _h + 201):
                    _d = _wa.cell(_r, 1).value
                    if isinstance(_d, _dta.datetime) and _f0 and _d.date() > _f0:
                        _ia += (_wa.cell(_r, 3).value or 0) * (_wa.cell(_r, 4).value or _vj)
                _so = sum(v[1] for v in _sl.values())
                _sv = sum(v[0] for v in _sl.values())
                _stk = _s0 + _ia - _so
                _ud = max(_sl) if _sl else _f0
                if _ud:
                    _ult = _dta.datetime.combine(_ud, _dta.time())
                _ACO_PL = dict(s0=_s0, f0=_f0, ia=_ia, so=_so, sv=_sv, uv=(_sl[_ud][0] if _sl else 0), d1=(min(_sl) if _sl else None))
        except Exception as _e3:
            print('acopio hoja planta', _e3)
"""
A2 = "                    dict(l='Salida a vía', v=round(_sal), u='m³', s='%d viajes' % round(_sal / _vj))], nota=None)\n"
B2 = A2 + r"""                if _ACO_PL:  # acopio-pl-v1
                    _fx0 = _ACO_PL['f0'].strftime('%d/%m') if _ACO_PL['f0'] else ''
                    _it = [_p['stock']['items'][0], dict(l='Saldo en acopio al ' + _fx0, v=round(_ACO_PL['s0']), u='m³', s='punto de partida del control de planta')]
                    if _ACO_PL['ia'] > 0.5:
                        _it.append(dict(l='Ingresado desde la planta (desde el ' + _fx0 + ')', v=round(_ACO_PL['ia']), u='m³', s='%d viajes' % round(_ACO_PL['ia'] / _vj)))
                    _it.append(dict(l='Salida a vía' + (' (desde el ' + _ACO_PL['d1'].strftime('%d/%m') + ')' if _ACO_PL['d1'] else ''), v=round(_ACO_PL['so']), u='m³', s='%d viajes · último día %d viajes' % (round(_ACO_PL['sv']), round(_ACO_PL['uv']))))
                    _p['stock']['items'] = _it
"""


def patch_dd(s):
    if MARCA in s or A1 not in s or A2 not in s:
        return s
    return s.replace(A1, B1, 1).replace(A2, B2, 1)


def aplicar(motor):
    f = Path(motor) / 'dash_data.py'
    if not f.exists():
        return []
    a = f.read_text(encoding='utf8')
    b = patch_dd(a)
    if b == a:
        return []
    f.write_text(b, encoding='utf8')
    return ['dash_data.py (stock acopio Ccochapata desde la hoja de la planta)']

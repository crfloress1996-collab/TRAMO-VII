"""Parche 11/12 (v2 12/12, v3 13/12: textos cortos «apert. / empal.») — Micropavimento en el TABLERO: el avance del día es TODO lo colocado (apertura + empalme),
como pide Crhistian («para nuestro tablero cuenta todo»). Debajo de cada día se muestra el desglose «apertura X ml · empalme Y ml».
(La regla «avance = solo apertura» queda solo en el botón «Reporte del día», que es el reporte para el grupo.)
Si encuentra la v1 (avance = solo apertura) la revierte primero. Se aplica sobre dash_data.py."""
from pathlib import Path

MARCA = '# mp-ap-v3'
V1 = [('_cov, _dias, MP_ULT = {}, {}, None\n', "_cov, _dias, MP_ULT = {}, {}, None\n_dtot = {}  # mp-ap-v1  total del día (apertura + empalme)\n_MPAP_DESDE = __import__('datetime').date(2026, 12, 7)  # regla apertura/empalme desde la semana del 07/12\n"), ("    _dias[r[0].date()] = _dias.get(r[0].date(), 0) + (_lgm if _lgm else (b - a) * (2 if r[4] == 'AMBOS' else 1))\n", "    _lgv = (_lgm if _lgm else (b - a) * (2 if r[4] == 'AMBOS' else 1))\n    _dtot[r[0].date()] = _dtot.get(r[0].date(), 0) + _lgv\n    if r[0].date() < _MPAP_DESDE or not str(r[5] or '').strip().lower().startswith('empalme'):   # el empalme no suma al avance\n        _dias[r[0].date()] = _dias.get(r[0].date(), 0) + _lgv\n"), ('serie(\'Micropavimento colocado (suma de lados)\', \'ml\', MP_D, METAS[\'micro\'], rep=MP_REP, sub={k: f"{v:g} jaladas" for k, v in MP_J.items()},', 'serie(\'Micropavimento colocado (suma de lados)\', \'ml\', MP_D, METAS[\'micro\'], rep=MP_REP, sub={k: \' · \'.join(x for x in ((f"{MP_J[k]:g} jaladas" if k in MP_J else \'\'), (f"total del día {_dtot.get(k, 0):,.0f} ml (empalme {_dtot.get(k, 0) - _dias.get(k, 0):,.0f} ml)" if _dtot.get(k, 0) - _dias.get(k, 0) > 0.5 else \'\')) if x) or None for k in set(MP_J) | set(_dtot)},')]
REEMPLAZOS = [
    ("_cov, _dias, MP_ULT = {}, {}, None\n",
     "_cov, _dias, MP_ULT = {}, {}, None\n_demp = {}  " + MARCA + "  empalme del día (el avance del tablero cuenta apertura + empalme)\n"),
    ("    _dias[r[0].date()] = _dias.get(r[0].date(), 0) + (_lgm if _lgm else (b - a) * (2 if r[4] == 'AMBOS' else 1))\n",
     "    _lgv = (_lgm if _lgm else (b - a) * (2 if r[4] == 'AMBOS' else 1))\n"
     "    _dias[r[0].date()] = _dias.get(r[0].date(), 0) + _lgv\n"
     "    if str(r[5] or '').strip().lower().startswith('empalme'):\n"
     "        _demp[r[0].date()] = _demp.get(r[0].date(), 0) + _lgv\n"),
    ("serie('Micropavimento colocado (suma de lados)', 'ml', MP_D, METAS['micro'], rep=MP_REP, sub={k: f\"{v:g} jaladas\" for k, v in MP_J.items()},",
     "serie('Micropavimento colocado (suma de lados)', 'ml', MP_D, METAS['micro'], rep=MP_REP, "
     "sub={k: ' · '.join(x for x in ((f\"{MP_J[k]:g} jaladas\" if k in MP_J else ''), "
     "(f\"apert. {_dias.get(k, 0) - _demp.get(k, 0):,.0f} · empal. {_demp.get(k, 0):,.0f}\" if _demp.get(k, 0) > 0.5 else '')) if x) or None "
     "for k in set(MP_J) | set(_demp)},"),
]


V2_SUB = ("apertura {_dias.get(k, 0) - _demp.get(k, 0):,.0f} ml · empalme {_demp.get(k, 0):,.0f} ml", "_demp = {}  # mp-ap-v2")
V3_SUB = ("apert. {_dias.get(k, 0) - _demp.get(k, 0):,.0f} · empal. {_demp.get(k, 0):,.0f}", "_demp = {}  # mp-ap-v3")


def patch_dd(s):
    if MARCA in s:
        return s
    if '# mp-ap-v2' in s:  # v2 -> v3: textos cortos para el gráfico
        for a, b in zip(V2_SUB, V3_SUB):
            s = s.replace(a, b, 1)
        return s
    if '# mp-ap-v1' in s:  # revierte la v1
        for a, b in V1:
            s = s.replace(b, a, 1)
        if '# mp-ap-v1' in s:
            return s
    if any(a not in s for a, _ in REEMPLAZOS):
        return s
    for a, b in REEMPLAZOS:
        s = s.replace(a, b, 1)
    return s


def aplicar(motor):
    f = Path(motor) / 'dash_data.py'
    if not f.exists():
        return []
    a = f.read_text(encoding='utf8')
    b = patch_dd(a)
    if b == a:
        return []
    f.write_text(b, encoding='utf8')
    return ['dash_data.py (micro: avance del tablero = apertura + empalme)']

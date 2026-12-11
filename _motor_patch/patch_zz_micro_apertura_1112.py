"""Parche 11/12 — Micropavimento: el AVANCE del día es solo la APERTURA (tramos «Nuevo»); el EMPALME no suma al avance
(regla de Crhistian). El total colocado del día (apertura + empalme) se muestra aparte, debajo del avance de cada día:
«total del día N ml (empalme M ml)». Se aplica sobre dash_data.py."""
from pathlib import Path

MARCA = '# mp-ap-v1'
REEMPLAZOS = [
    ("_cov, _dias, MP_ULT = {}, {}, None\n",
     "_cov, _dias, MP_ULT = {}, {}, None\n_dtot = {}  " + MARCA + "  total del día (apertura + empalme)\n"
     "_MPAP_DESDE = __import__('datetime').date(2026, 12, 7)  # regla apertura/empalme desde la semana del 07/12\n"),
    ("    _dias[r[0].date()] = _dias.get(r[0].date(), 0) + (_lgm if _lgm else (b - a) * (2 if r[4] == 'AMBOS' else 1))\n",
     "    _lgv = (_lgm if _lgm else (b - a) * (2 if r[4] == 'AMBOS' else 1))\n"
     "    _dtot[r[0].date()] = _dtot.get(r[0].date(), 0) + _lgv\n"
     "    if r[0].date() < _MPAP_DESDE or not str(r[5] or '').strip().lower().startswith('empalme'):   # el empalme no suma al avance\n"
     "        _dias[r[0].date()] = _dias.get(r[0].date(), 0) + _lgv\n"),
    ("serie('Micropavimento colocado (suma de lados)', 'ml', MP_D, METAS['micro'], rep=MP_REP, sub={k: f\"{v:g} jaladas\" for k, v in MP_J.items()},",
     "serie('Micropavimento colocado (suma de lados)', 'ml', MP_D, METAS['micro'], rep=MP_REP, "
     "sub={k: ' · '.join(x for x in ((f\"{MP_J[k]:g} jaladas\" if k in MP_J else ''), "
     "(f\"total del día {_dtot.get(k, 0):,.0f} ml (empalme {_dtot.get(k, 0) - _dias.get(k, 0):,.0f} ml)\" if _dtot.get(k, 0) - _dias.get(k, 0) > 0.5 else '')) if x) or None "
     "for k in set(MP_J) | set(_dtot)},"),
]


def patch_dd(s):
    if MARCA in s:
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
    return ['dash_data.py (micro: avance = apertura; empalme aparte)']

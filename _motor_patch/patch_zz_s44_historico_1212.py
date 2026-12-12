"""Parche 12/12 — build_tablero.py busca el SISTEMA_CONTROL_PRODUCCION_S44_PE32.xlsx en la carpeta 01 CONTROL y, si ya
se movió a «06 Histórico (semanas anteriores)», lo lee de ahí. (El .bat fallaba con FileNotFoundError al mover la S-44.)"""
from pathlib import Path

MARCA = '# s44-hist-v1'
A = "    's44': 'SISTEMA_CONTROL_PRODUCCION_S44_PE32.xlsx',\n"
B = ("    's44': next((p for p in ('SISTEMA_CONTROL_PRODUCCION_S44_PE32.xlsx', "
     "'06 Histórico (semanas anteriores)/SISTEMA_CONTROL_PRODUCCION_S44_PE32.xlsx') "
     "if os.path.exists(os.path.join(ROOT, p))), 'SISTEMA_CONTROL_PRODUCCION_S44_PE32.xlsx'),  " + MARCA + "\n")


def aplicar(motor):
    f = Path(motor) / 'build_tablero.py'
    if not f.exists():
        return []
    s = f.read_text(encoding='utf8')
    if MARCA in s or A not in s:
        return []
    f.write_text(s.replace(A, B, 1), encoding='utf8')
    return ['build_tablero.py (S-44 desde Histórico)']

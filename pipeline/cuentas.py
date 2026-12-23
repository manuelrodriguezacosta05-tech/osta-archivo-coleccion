"""Libro de cuentas para la web: lo que apunta el mod (cuentas.tsv) y el saldo que guarda cada copia de las partidas."""
import datetime
import json
import os
import struct
from pathlib import Path

from config import DATA, SAVES, mods_dir

FILE = DATA / 'cuentas.json'
COPIAS = Path(os.environ.get('OSTA_PARTIDAS') or Path.home() / 'OstaPartidas')
TIENDA = {'StoresNew': 'Tiendas', 'Stores': 'Tiendas', 'Market': 'Mercado', 'Fair': 'Feria', 'FrenchStores': 'Tiendas de Francia',
          'FrenchMarket': 'Mercado francés', 'BalkanStores': 'Balcanes', 'Bazaar': 'Bazar', 'Airport': 'Aeropuerto', 'AfghanAirport': 'Aeropuerto de Kabul',
          'Highway': 'Carretera', 'Dealership': 'Concesionario', 'Home': 'Casa de Estonia', 'FrenchHotel': 'Casa de Francia', 'AfghanHotel': 'Casa de Afganistán'}


def balance(blob):
    i = blob.find(b'BankBalance\0')
    if i < 0:
        return None
    j = blob.find(b'Int64Property\0', i, i + 60)
    return struct.unpack_from('<q', blob, j + 23)[0] if j > 0 else None


def saldos(carpeta=COPIAS, actual=SAVES):
    """[[segundos, céntimos]]: un punto por copia y el de ahora."""
    out = []
    for d in sorted(carpeta.iterdir()) if carpeta.is_dir() else []:
        try:
            at = int(datetime.datetime.strptime(d.name, '%Y-%m-%d_%H-%M-%S').timestamp())
            value = balance((d / 'Save1Stats.sav').read_bytes())
        except (ValueError, OSError):
            continue
        if value is not None:
            out.append([at, value])
    now = actual / 'Save1Stats.sav'
    if now.exists() and (value := balance(now.read_bytes())) is not None:
        out.append([int(now.stat().st_mtime), value])
    return out


def apuntes(path):
    """[segundos, mapa, día, céntimos, saldo, concepto, cosa] de la partida 1. Una línea a medias se salta."""
    out = []
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines() if path and path.exists() else []:
        try:
            at, save, mapa, dia, cents, left, que, cosa = (line.split('\t') + [''])[:8]
            if save == '1':
                out.append([int(at), mapa, int(dia), int(cents), int(left), que, cosa])
        except ValueError:
            continue
    return out


def merged(old, mods=None):
    mods = mods or mods_dir()
    rows = {json.dumps(r, ensure_ascii=False): r for r in [*old.get('apuntes', []), *apuntes(mods and mods / 'OstaCheatMenu/cuentas.tsv')]}
    points = {p[0]: p for p in [*old.get('saldos', []), *saldos()]}
    points = [points[k] for k in sorted(points)]
    keep = [p for i, p in enumerate(points) if i in (0, len(points) - 1) or p[1] != points[i - 1][1] or p[1] != points[i + 1][1]]
    return {'saldos': keep, 'apuntes': sorted(rows.values(), key=lambda r: r[0])}


def web(data):
    """La línea del saldo, los totales por concepto y los últimos apuntes, el más reciente primero."""
    rows = [r for r in data['apuntes'] if r[3]]
    line = sorted([*data['saldos'], *([r[0], r[4]] for r in data['apuntes'])])
    total = {}
    for r in rows:
        if r[5] != 'Ajuste':
            t = total.setdefault(r[5], [0, 0, 0])
            t[0 if r[3] > 0 else 1] += abs(r[3])
            t[2] += 1
    return {'linea': line, 'conceptos': [[k, *v] for k, v in sorted(total.items(), key=lambda x: -(x[1][0] + x[1][1]))],
            'apuntes': [[r[0], TIENDA.get(r[1], r[1]), r[2], r[3], r[4], r[5], r[6]] for r in rows[::-1][:200]]}


if __name__ == '__main__':
    demo = {'saldos': [[1, 100], [2, 100], [3, 100], [5, 40]], 'apuntes': [[4, 'Market', 2, -60, 40, 'Compras', 'Pala'], [6, 'Home', 2, 500, 540, 'Ajuste', '']]}
    out = web(demo)
    assert out['conceptos'] == [['Compras', 0, 60, 1]] and out['linea'][-1] == [6, 540] and out['apuntes'][1][1] == 'Mercado'
    assert balance(b'xxBankBalance\0\x0e\0\0\0Int64Property\0' + b'\0' * 4 + b'\x08\0\0\0\0' + struct.pack('<q', 297622)) == 297622
    data = merged({})
    print(len(data['saldos']), 'saldos', len(data['apuntes']), 'apuntes', web(data)['linea'][-1])

"""Diario de excavación: lee lo que apunta el mod en cada visita (diario.tsv) y lo junta con lo ya publicado.

Las visitas antiguas usan la hora de inicio. Las nuevas incluyen una marca adicional para detectar colisiones."""
import os
import warnings
from pathlib import Path

from config import DATA, mods_dir

FILE = DATA / 'diario.json'
LISTAS = ('items', 'retos', 'averiguadas', 'fiestas')
COUNTRY = {'Pine': 'Estonia', 'Birch': 'Estonia', 'Aspen': 'Estonia', 'Ardennes': 'Francia', 'Livno': 'Balcanes',
           'Khost': 'Afganistán', 'Sangin': 'Afganistán'}


def source():
    if os.environ.get('OSTA_DIARIO'):
        return Path(os.environ['OSTA_DIARIO'])
    mods = mods_dir()
    return mods and mods / 'OstaCheatMenu/diario.tsv'


def read(path):
    """Las visitas en las que se desenterró algo. Una línea a medias (cierre del juego) se salta."""
    visits, dia = {}, 1  # el mismo día que enseña el reloj del juego: avanza al dormir o al aguantar la noche
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines() if path and path.exists() else []:
        try:
            at, vid, kind, *a = line.split('\t')
            at, vid = int(at), int(vid)
            if kind in ('dormir', 'amanece'):
                dia += 1
            elif kind == 'visita':
                if vid in visits:
                    warnings.warn(f'Dos visitas con la misma hora {vid}: se juntan')
                    continue
                visits[vid] = {'id': vid, 'map': a[0], 'total': int(a[1]), 'end': at, 'items': [], 'retos': [], 'letter': None, 'exp': None, 'gift': None, 'dia': dia}
                if len(a) >= 3:
                    visits[vid]['token'] = a[2]
            elif kind in ('averigua', 'fiesta'):  # pasan sin visita en curso: se le suman a la última en la que salió algo
                con = [v for v in visits.values() if v['items']]
                if con:
                    con[-1].setdefault('averiguadas' if kind == 'averigua' else 'fiestas', []).append(a[-1])
            elif vid in visits:
                v = visits[vid]
                if kind == 'objeto':
                    v['items'].append([a[0], int(float(a[1])), int(a[2]), int(a[3]), *a[4:6]])  # ruta, céntimos, nuevo, roto y, desde la 1.21, hora y tiempo
                elif kind == 'reto':
                    v['retos'].append(a[0])
                elif kind == 'carta':
                    v['letter'] = [int(a[0]), a[1]]
                elif kind == 'expedicion':
                    if int(a[1]) not in (1, 2, 3):
                        warnings.warn(f'Capítulo inválido en visita {vid}')
                        continue
                    v['exp'] = [a[0], int(a[1]), a[2]]  # historia, capítulo, pieza
                elif kind == 'historia':
                    v.setdefault('historias', []).append([a[0], a[1], int(a[2])])  # clave, quién era y con cuántas piezas
                elif kind == 'conjunto':
                    v.setdefault('conjuntos', []).append([a[0], a[1], int(a[2])])  # clave, qué era y con cuántas piezas
                elif kind == 'gran':
                    v['gran'] = [int(a[0]), a[1]]  # capítulo de la gran expedición y pieza
                elif kind == 'entrega':
                    v['gift'] = [a[0], int(a[1])]  # historia, céntimos; se apunta días después: no alarga la visita
                    continue
                v['end'] = max(v['end'], at)
        except (ValueError, IndexError, OverflowError):
            continue
    return [v for v in visits.values() if v['items']]


def merged(old, path=None):
    """El TSV es acumulativo. Una copia corta nunca puede borrar eventos posteriores."""
    visits = {v['id']: dict(v) for v in old}
    for incoming in read(path or source()):
        vid = incoming['id']
        if vid not in visits:
            visits[vid] = incoming
            continue
        row = visits[vid]
        for field in ('map', 'total', 'token', 'exp', 'gran', 'gift', 'letter', 'items', 'retos', 'averiguadas', 'fiestas', 'dia'):
            a, b = row.get(field), incoming.get(field)
            if b is None or a == b:
                continue
            if field in LISTAS and a is not None:
                if a[:len(b)] == b:
                    continue
                if b[:len(a)] == a:
                    row[field] = b
                    continue
            if a is not None:  # nunca frena la web: gana la lista más larga y, si no, lo ya publicado
                if field != 'dia':
                    warnings.warn(f'Visita {vid}: no coincide {field} con lo publicado')
                if field not in LISTAS or len(b) <= len(a):
                    continue
            row[field] = b
        row['end'] = max(row['end'], incoming['end'])
    return sorted(visits.values(), key=lambda v: -v['id'])


def web(visits, catalogue, universe):
    names = {i['path'].split(' ', 1)[-1]: i['name'] for i in universe['items']}
    names.update({c['id']: c['name'] for c in catalogue})
    known = {c['id'] for c in catalogue}
    best = {}
    for v in visits:
        best[v['map']] = max(best.get(v['map'], 0), len(v['items']))
    out = []
    for v in visits:
        items = [{'id': p if p in known else None, 'name': names.get(p) or p.rsplit('.', 1)[-1].removesuffix('_C'),
                  'price': c, 'new': bool(n), 'broken': bool(b), **({'como': ', '.join(filter(None, x))} if x else {})} for p, c, n, b, *x in v['items']]
        out.append({'id': v['id'], 'map': v['map'], 'country': COUNTRY.get(v['map'], 'Mapa nuevo'), 'dia': v.get('dia', 1), 'total': v['total'],
                    'minutes': max(1, round((v['end'] - v['id']) / 60)), 'value': sum(i['price'] for i in items),
                    'record': len(items) == best[v['map']] and sum(o['map'] == v['map'] for o in visits) > 1,
                    'retos': v['retos'], 'letter': v['letter'] and {'ok': bool(v['letter'][0]), 'name': v['letter'][1]},
                    'items': sorted(items, key=lambda i: -i['price'])})
    return out


if __name__ == '__main__':
    import tempfile
    p = Path(tempfile.mkdtemp()) / 'd.tsv'
    it = '/Game/Items/Receivers/MG34.MG34_C'
    p.write_text(f'100\t100\tvisita\tPine\t267\n160\t100\tobjeto\t{it}\t31500\t1\t0\n220\t100\treto\tEncuentra 2 armas\n'
                 f'400\t100\tcarta\t0\tCerámica\n400\t100\tfin\n450\t0\tdormir\t900\t1\n500\t500\tvisita\tPine\t250\n900\t900\tvisita\tKhost\t200\n'
                 f'950\t900\tobjeto\t{it}\t17500\t0\t1\n960\t900\tobj', encoding='utf-8')
    v = merged([{'id': 50, 'map': 'Pine', 'total': 9, 'end': 60, 'items': [[it, 1, 0, 0]] * 2, 'retos': [], 'letter': None}], p)
    assert [x['id'] for x in v] == [900, 100, 50] and merged(v, p) == v  # sin la visita vacía; repetir no duplica
    w = web(v, [{'id': it, 'name': 'MG 34'}], {'items': []})
    assert w[1]['minutes'] == 5 and w[1]['value'] == 31500 and w[1]['letter'] == {'ok': False, 'name': 'Cerámica'}
    assert [x['record'] for x in w] == [False, False, True] and w[0]['items'][0] == {'id': it, 'name': 'MG 34', 'price': 17500, 'new': False, 'broken': True}
    assert merged(v, Path('no-existe')) == v and [x['dia'] for x in w] == [2, 1, 1]
    with warnings.catch_warnings(record=True) as seen:  # una contradicción avisa, pero no frena la web
        warnings.simplefilter('always')
        x = merged([{**v[1], 'map': 'Khost', 'items': [[it, 7, 0, 0]] * 3}], p)
        assert seen and x[1]['map'] == 'Khost' and len(x[1]['items']) == 3
    p.write_text(f'100\t100\tvisita\tPine\t9\n160\t100\tobjeto\t{it}\t500\t0\t0\t14:20\tcon lluvia\n170\t100\tobjeto\t{it}\t500\t0\t0\t14:30\t\n', encoding='utf-8')
    x = web(merged([], p), [], {'items': []})[0]['items']
    assert [i['como'] for i in x] == ['14:20, con lluvia', '14:30']
    print('diario: bien ·', source())

"""Diario de excavación: lee lo que apunta el mod en cada visita (diario.tsv) y lo junta con lo ya publicado.

Cada línea es «hora, visita, tipo, datos…». Una visita se identifica por la hora a la que empezó, así que las de
los dos ordenadores se juntan sin pisarse."""
import os
from pathlib import Path

from config import DATA, game_manifest

FILE = DATA / 'diario.json'
COUNTRY = {'Pine': 'Estonia', 'Birch': 'Estonia', 'Aspen': 'Estonia', 'Ardennes': 'Francia', 'Livno': 'Balcanes',
           'Khost': 'Afganistán', 'Sangin': 'Afganistán'}


def source():
    if os.environ.get('OSTA_DIARIO'):
        return Path(os.environ['OSTA_DIARIO'])
    m = game_manifest()
    return m and m.parent / 'common/Osta/Osta/Binaries/Win64/ue4ss/Mods/OstaCheatMenu/diario.tsv'


def read(path):
    """Las visitas en las que se desenterró algo. Una línea a medias (cierre del juego) se salta."""
    visits = {}
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines() if path and path.exists() else []:
        try:
            at, vid, kind, *a = line.split('\t')
            at, vid = int(at), int(vid)
            if kind == 'visita':
                visits[vid] = {'id': vid, 'map': a[0], 'total': int(a[1]), 'end': at, 'items': [], 'retos': [], 'letter': None, 'exp': None, 'gift': None}
            elif vid in visits:
                v = visits[vid]
                if kind == 'objeto':
                    v['items'].append([a[0], int(float(a[1])), int(a[2]), int(a[3])])  # ruta, céntimos, nuevo, roto
                elif kind == 'reto':
                    v['retos'].append(a[0])
                elif kind == 'carta':
                    v['letter'] = [int(a[0]), a[1]]
                elif kind == 'expedicion':
                    v['exp'] = [a[0], int(a[1]), a[2]]  # historia, capítulo, pieza
                elif kind == 'entrega':
                    v['gift'] = [a[0], int(a[1])]  # historia, céntimos; se apunta días después: no alarga la visita
                    continue
                v['end'] = max(v['end'], at)
        except (ValueError, IndexError):
            continue
    return [v for v in visits.values() if v['items']]


def merged(old, path=None):
    all_ = {v['id']: v for v in old}
    all_.update({v['id']: v for v in read(path or source())})
    return sorted(all_.values(), key=lambda v: -v['id'])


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
                  'price': c, 'new': bool(n), 'broken': bool(b)} for p, c, n, b in v['items']]
        out.append({'id': v['id'], 'map': v['map'], 'country': COUNTRY.get(v['map'], 'Mapa nuevo'), 'total': v['total'],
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
                 f'400\t100\tcarta\t0\tCerámica\n400\t100\tfin\n500\t500\tvisita\tPine\t250\n900\t900\tvisita\tKhost\t200\n'
                 f'950\t900\tobjeto\t{it}\t17500\t0\t1\n960\t900\tobj', encoding='utf-8')
    v = merged([{'id': 50, 'map': 'Pine', 'total': 9, 'end': 60, 'items': [[it, 1, 0, 0]] * 2, 'retos': [], 'letter': None}], p)
    assert [x['id'] for x in v] == [900, 100, 50] and merged(v, p) == v  # sin la visita vacía; repetir no duplica
    w = web(v, [{'id': it, 'name': 'MG 34'}], {'items': []})
    assert w[1]['minutes'] == 5 and w[1]['value'] == 31500 and w[1]['letter'] == {'ok': False, 'name': 'Cerámica'}
    assert [x['record'] for x in w] == [False, False, True] and w[0]['items'][0] == {'id': it, 'name': 'MG 34', 'price': 17500, 'new': False, 'broken': True}
    assert merged(v, Path('no-existe')) == v
    print('diario: bien ·', source())

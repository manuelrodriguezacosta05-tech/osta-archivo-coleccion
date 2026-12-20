"""Guía para el menú del juego: los datos de la web resumidos en un fichero Lua que lee el mod OstaCheatMenu.

El mod sólo muestra texto; todo se decide aquí. Se comprueba solo:  python -X utf8 pipeline/guide.py
"""
import collections
import json

from config import DATA, DOCS

FILE = 'guia-juego.lua'
NO_HOUSE = 'Por asignar'
LAST = ['Herramientas', 'Cajas y vitrinas', 'Mobiliario', 'Objetos cotidianos', 'Alimentos']  # lo que no es colección, al final


def some(names, limit=4):
    names = list(dict.fromkeys(names))
    return ', '.join(names[:limit]) + (f' y {len(names) - limit} más' if len(names) > limit else '')


def plural(n, one, many):
    return f'{n} {one if n == 1 else many}'


def lua(v):
    if isinstance(v, dict):
        return '{' + ',\n'.join(f'[{lua(k)}]={lua(x)}' for k, x in v.items()) + '}'
    if isinstance(v, (list, tuple)):
        return '{' + ',\n'.join(map(lua, v)) + '}'
    if isinstance(v, str):  # los saltos y comillas de JSON valen en Lua; los demás controles no aparecen en los datos
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, int):
        return str(v)
    raise TypeError(type(v))


def place(row):
    if row['display_house'] == NO_HOUSE:
        return 'Exponer: casa por decidir'
    return f'Exponer: {row["display_house"]} · {row["section"]}'


def build(payload, universe):
    rows, catalogue, variants = payload['inventory'], payload['catalogue'], payload['variants']
    by_ref = {r['ref']: r for r in rows}
    by_path = collections.defaultdict(list)
    for r in rows:
        by_path[r['class'].split(' ', 1)[1]].append(r)
    by_model = collections.defaultdict(list)
    for v in variants:
        by_model[v['id'].split('|')[0]].append(v)
    fits = collections.defaultdict(list)
    for n in universe['items']:
        for p in n['natural']:
            fits[p['path'].split(' ', 1)[-1]].append(n['name'])
    mounted = collections.Counter(p for r in rows for p in str(r.get('parts') or '').split('; ') if p)

    items, build_list, missing, move = {}, [], [], []
    for c in catalogue:
        own, opts = by_path.get(c['id'], []), by_model[c['id']]
        if own:
            health = collections.Counter(r['health_group'] for r in own)
            state = [plural(health['good'], 'en buen estado', 'en buen estado')] if health['good'] else []
            state += [plural(health['incomplete'], 'incompleto', 'incompletos')] if health['incomplete'] else []
            rest = len(own) - health['good'] - health['incomplete']
            state += [f'{rest} por reparar'] if rest else []
            houses = collections.Counter(r['origin'] for r in own)
            lines = [f'Tienes {len(own)}: ' + ', '.join(state),
                     'Guardado en: ' + ', '.join(f'{h} {n}' for h, n in houses.items()), place(own[0])]
        else:
            lines = ['No lo tienes', place(c)]
        targets = [v for v in opts if v['target']]
        can = [v['target']['name'] for v in targets if v['state'] == 'buildable']
        lack = [v['target']['name'] for v in targets if v['state'] == 'missing']
        if can:
            lines.append('Puedes montarle: ' + some(can))
        if own and lack:
            lines.append('Opciones que te faltan: ' + some(lack))
        items[c['id']] = [c['name'], '\n'.join(lines)]

        if c['name'].endswith(' Parent'):  # plantilla interna del juego, no un objeto
            continue
        if not own:
            missing.append([c['category'], c['name'], 'No tienes ninguno'])
        elif lack:
            missing.append([c['category'], c['name'], 'Te falta: ' + some(lack)])

    for path in set(by_path) | set(fits):
        if path in items:
            continue
        own = by_path.get(path, [])
        name = own[0]['name'] if own else next((n['name'] for n in universe['items'] if n['path'].split(' ', 1)[-1] == path), path.split('.')[-1][:-2])
        lines = [f'Tienes {plural(len(own), "suelto", "sueltos")}' if own else 'No tienes ninguno suelto']
        if mounted[name]:
            lines[0] += f' y {plural(mounted[name], "montado", "montados")}'
        if own:
            houses = collections.Counter(r['origin'] for r in own)
            lines.append('Guardado en: ' + ', '.join(f'{h} {n}' for h, n in houses.items()))
        if fits[path]:
            lines.append('Sirve para: ' + some(fits[path]))
        items[path] = [name, '\n'.join(lines)]

    for v in variants:
        if v['state'] != 'buildable':
            continue
        plan = v['plan']
        base = by_ref.get(plan['ref'])
        parts = [f'{a["name"]} ({by_ref[a["refs"][0]]["origin"]})' for slot in plan['available'] for a in slot['available'][:1]]
        where = f'Base en {base["origin"]}. ' if base else ''
        build_list.append([v['category'], v['title'], where + 'Ponle: ' + some(parts)])

    pending = collections.Counter()
    for r in rows:
        if r['display_selected'] and r['display_house'] not in (NO_HOUSE, r['origin']):
            pending[r['group'], r['name'], r['origin'], r['display_house'], r['section']] += 1
    for (group, name, origin, house, section), n in pending.items():
        move.append(['Armas y lanzadores' if group == 'Armas' else group, name + (f' x{n}' if n > 1 else ''), f'De {origin} a {house} · {section}'])

    lists = {'montar': build_list, 'falta': missing, 'mover': move}
    for key, rows_ in lists.items():
        unique = {tuple(x): x for x in rows_}.values()  # el juego repite nombre en variantes del mismo objeto
        lists[key] = sorted(unique, key=lambda x: (LAST.index(x[0]) if x[0] in LAST else -1, x[0], x[1].casefold()))
    # Para cada pieza: cuántas hay sueltas en cada casa, cuántas rotas y en qué objetos van montadas.
    parts = collections.defaultdict(lambda: {'casa': collections.Counter(), 'rota': collections.Counter(), 'en': []})
    for path in fits:
        for r in by_path.get(path, []):
            parts[path]['rota' if r['damaged'] else 'casa'][r['origin']] += 1
    for r in rows:
        for p in r['mounted']:
            parts[p['path'].split(' ', 1)[-1]]['en'].append(f"{r['name']} ({r['origin']})")
    for v in parts.values():
        v['en'] = some(v['en'], 2)
    return {'rev': payload['meta']['revision'], 'items': items, 'piezas': dict(parts), **lists}


def write(payload, universe, path=DATA / FILE):
    guide = build(payload, universe)
    path.write_text(f'-- {guide["rev"]}\nreturn {lua(guide)}\n', encoding='utf-8', newline='\n')
    return guide


if __name__ == '__main__':
    payload = json.loads((DOCS / 'data.json').read_text(encoding='utf-8'))
    g = write(payload, json.loads((DATA / 'universe.json').read_text(encoding='utf-8')))
    assert len(g['montar']) == len({v['title'] for v in payload['variants'] if v['state'] == 'buildable'})
    assert {x[1] for x in g['falta'] if x[2] == 'No tienes ninguno'} == {c['name'] for c in payload['catalogue'] if c['owned'] == 0 and not c['name'].endswith(' Parent')}
    assert all(r['class'].split(' ', 1)[1] in g['items'] for r in payload['inventory'])
    assert sum(sum(v['casa'].values()) + sum(v['rota'].values()) for v in g['piezas'].values()) == sum(r['class'].split(' ', 1)[1] in g['piezas'] for r in payload['inventory'])
    assert not any(ord(ch) < 32 and ch != '\n' for n, t in g['items'].values() for ch in n + t)
    print({k: len(v) for k, v in g.items() if k != 'rev'}, (DATA / FILE).stat().st_size, 'bytes')
    for k in ('montar', 'falta', 'mover'):
        print(k, dict(collections.Counter(x[0] for x in g[k])), g[k][:3], g[k][-2:])
    for p, (n, t) in g['items'].items():
        if n in ('Frolovka', 'Frolovka Bolt', '6B2', 'BAR M1918A2'):
            print('##', n, '\n' + t)

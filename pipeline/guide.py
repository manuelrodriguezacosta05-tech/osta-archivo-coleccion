"""Guía para el menú del juego: los datos de la web resumidos en un fichero Lua que lee el mod OstaCheatMenu.

El mod sólo muestra texto; todo se decide aquí. Se comprueba solo:  python -X utf8 pipeline/guide.py
"""
import collections
import json

import diario
import expediciones
import gran
import conjuntos
import epocas
import idioma
import placas
import series
from config import COCHE, DATA, DOCS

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
    if isinstance(v, bool):  # antes que int: True en Lua es una variable vacía
        return str(v).lower()
    if isinstance(v, int):
        return str(v)
    raise TypeError(type(v))


def place(row):
    if row['display_house'] == NO_HOUSE:
        return 'Exponer: casa por decidir'
    return f'Exponer: {row["display_house"]} · {row["section"]}'


def shopping(rows, universe):
    """Pieza -> objetos míos a los que aún les hace falta, descontando las sueltas que ya tengo.

    Cada entrada es [nombre (casa), cuántas piezas más le faltarían después, cuántos objetos iguales]."""
    natural = {n['path'].split(' ', 1)[-1]: n['natural'] for n in universe['items']}
    by_name = collections.defaultdict(set)
    for n in universe['items']:
        by_name[n.get('name', '').strip()].add(n['path'].split(' ', 1)[-1])
    spare = collections.Counter(r['class'].split(' ', 1)[1] for r in rows if not r['damaged'])
    slots = []
    for r in rows:
        if r['damaged'] or not r['missing']:
            continue
        parts = natural.get(r['class'].split(' ', 1)[1], [])
        for slot in r['missing'].split('; '):
            names = {x.strip() for x in slot.split(' / ')}
            paths = {p['path'].split(' ', 1)[-1] for p in parts if p['name'].strip() in names}
            slots.append((r, sorted(paths or set().union(*(by_name[x] for x in names)))))
    open_ = []
    for r, paths in sorted(slots, key=lambda x: (len(x[1]) or 99, x[0]['ref'])):  # los que menos alternativas tienen eligen antes
        mine = next((p for p in paths if spare[p]), None)
        if mine:
            spare[mine] -= 1
        else:
            open_.append((r, paths))
    left = collections.Counter(r['ref'] for r, _ in open_)
    need = collections.defaultdict(collections.Counter)
    for r, paths in open_:
        for p in paths:
            need[p][f"{r['name']} ({r['origin']})", left[r['ref']] - 1] += 1
    return {p: [[name, rest, n] for (name, rest), n in sorted(v.items(), key=lambda x: (x[0][1], -x[1], x[0][0]))] for p, v in need.items()}


def sets(s):
    """Las series para el juego: la lista, en qué serie está cada objeto, las medallas y el rango."""
    rows, where = [], {}
    for x in sorted(s['sets'], key=lambda x: (x['to_next'] == 0, x['to_next'], x['title'].casefold())):  # la medalla más cercana, primero
        count = f"{x['title']} · {x['good']} de {x['total']}"
        repair = [m['name'] for m in x['models'] if m['state'] == 'repair']
        lack = [m['name'] for m in x['models'] if m['state'] == 'missing']
        text = [f"{x['to_next']} más para {series.MEDALS[next(n for n in (1, 2, 3) if series.level(x['good'] + x['to_next'], x['total']) == n)].lower()}"] if x['to_next'] else ['Serie completa']
        text += ['Por arreglar: ' + some(repair, 2)] if repair else []
        text += ['Te falta: ' + some(lack, 3)] if lack else []
        rows.append([series.MEDALS[x['medal']], count, '. '.join(text)])
        for m in x['models']:
            if m['state'] != 'good':
                where.setdefault(m['id'], count)
    later = s['next']
    return {'series': rows, 'enserie': where, 'medallas': {x['title']: x['medal'] for x in s['sets']} | {series.GIFTS: s['gifts']['medal']},
            'rango': [s['level'], s['rank'], s['points'], f"{plural(later['points'] - s['points'], 'punto', 'puntos')} para {later['rank']}" if later else 'Rango máximo']}


def stories(universe):
    visits = json.loads(diario.FILE.read_text(encoding='utf-8')) if diario.FILE.exists() else []
    done = expediciones.finished(visits)
    return {'expediciones': expediciones.build(universe, done), 'gran': gran.build(universe, visits)}


def spawnable(universe):
    """Todos los objetos de la versión actual, para el generador del menú. Los de 'errors' existen, pero el
    exportador no pudo leer sus datos."""
    return sorted({i['asset'] for i in universe['items']} |
                  {e['asset'] if isinstance(e, dict) else e for e in universe.get('errors', [])})


def build(payload, universe):
    english, source, names, named = payload['catalogue'], universe, idioma.nombres(universe), idioma.rutas(universe)  # las placas y las rutas se deciden con los nombres del juego
    payload, universe = idioma.traducir(payload, names), idioma.traducir(universe, names)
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
        items[c['id']] = [named.get(c['id'], c['name']), '\n'.join(lines)]

        if c['name'].endswith(' Parent'):  # plantilla interna del juego, no un objeto
            continue
        if not own:
            missing.append([c['category'], named.get(c['id'], c['name']), 'No tienes ninguno'])
        elif lack:
            missing.append([c['category'], named.get(c['id'], c['name']), 'Te falta: ' + some(lack)])

    for path in sorted(set(by_path) | set(fits)):
        if path in items:
            continue
        own = by_path.get(path, [])
        name = named.get(path) or (own[0]['name'] if own else next((n['name'] for n in universe['items'] if n['path'].split(' ', 1)[-1] == path), path.split('.')[-1][:-2]))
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
        move.append(['Armas y lanzadores' if group == 'Armas' else group, name + (f' x{n}' if n > 1 else ''), f'{"Va en el coche: déjalo en" if origin == COCHE else "De " + origin + " a"} {house} · {section}'])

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
    # Para el aviso de compra: cuántos tengo (sueltos y montados), cuántos en buen estado y si es pieza de colección.
    mounted_path = collections.Counter(p['path'].split(' ', 1)[-1] for r in rows for p in r['mounted'])
    everyday = {c['id'] for c in catalogue if c['category'] in LAST}
    for path, item in items.items():
        own = by_path.get(path, [])
        item += [len(own) + mounted_path[path], sum(r['health_group'] == 'good' for r in own), int(path not in everyday),
                 # Por casa: en buen estado, incompletos y rotos. El juego cuenta en vivo la casa donde estás y suma las demás.
                 {h: [sum(r['health_group'] == k for r in own if r['origin'] == h) for k in ('good', 'incomplete', 'repair')]
                  for h in {r['origin'] for r in own}}]
    modelos, fechas = epocas.tablas(source, {c['id']: c['year'] for c in catalogue})
    return {'rev': payload['meta']['revision'], 'objetos': spawnable(universe), 'mapas': universe.get('maps', []), 'comprar': shopping(rows, universe), 'items': items, 'piezas': dict(parts), **lists, **sets(payload['series']),
            'regiones': diario.COUNTRY, 'nombres': named, 'propios': dict.fromkeys(idioma.sin_nombre(), 1), 'placas': placas.build(english, source, {c['id']: c['name'] for c in catalogue} | named), 'fechas': fechas, 'epocas': modelos, 'conjuntos': conjuntos.tabla(source, modelos, fechas), **stories(universe), **expediciones.scenes()}


def write(payload, universe, path=DATA / FILE):
    guide = build(payload, universe)
    import hashlib
    body = lua(guide)
    digest = hashlib.sha256(body.encode()).hexdigest()[:16]
    tmp = path.with_suffix('.lua.tmp')
    tmp.write_text(f'-- {guide["rev"]} {digest}\nreturn {body}\n', encoding='utf-8', newline='\n')
    tmp.replace(path)
    return guide


if __name__ == '__main__':
    payload = json.loads((DOCS / 'data.json').read_text(encoding='utf-8'))
    universe = json.loads((DATA / 'universe.json').read_text(encoding='utf-8'))
    es = idioma.nombres(universe)
    g = write(payload, universe)
    assert g['nombres'] and all(p in g['items'] and g['items'][p][0] == n for p, n in g['nombres'].items() if p in g['items'])
    assert len(g['montar']) == len({v['title'] for v in payload['variants'] if v['state'] == 'buildable'})
    assert {x[1] for x in g['falta'] if x[2] == 'No tienes ninguno'} == {es.get(c['name'], c['name']) for c in payload['catalogue'] if c['owned'] == 0 and not c['name'].endswith(' Parent')}
    assert all(r['class'].split(' ', 1)[1] in g['items'] for r in payload['inventory'])
    assert sum(sum(v['casa'].values()) + sum(v['rota'].values()) for v in g['piezas'].values()) == sum(r['class'].split(' ', 1)[1] in g['piezas'] for r in payload['inventory'])
    assert not any(ord(ch) < 32 and ch != '\n' for n, t, *_ in g['items'].values() for ch in n + t)
    assert len(g['objetos']) > 1500 and 'Receivers/PPS43' in g['objetos'] and 'Food/Caviar' in g['objetos']
    assert {'Pine', 'Birch', 'Aspen', 'Ardennes', 'Livno', 'Khost', 'Sangin'} <= set(g['mapas']) and 'Home' not in g['mapas']
    # Caso conocido: dos armas sin cargador y uno suelto -> sólo hace falta para una; la otra pieza no se alcanza.
    u = {'items': [{'path': 'X /A', 'natural': [{'name': 'Cargador', 'path': 'X /C'}, {'name': 'Culata', 'path': 'X /K'}]}]}
    gun = lambda ref, missing: {'ref': ref, 'name': ref, 'origin': 'Estonia', 'class': 'X /A', 'damaged': False, 'missing': missing}
    mag = {**gun('m', ''), 'class': 'X /C'}
    assert shopping([gun('1', 'Cargador'), gun('2', 'Cargador; Culata'), mag], u) == {'/K': [['2 (Estonia)', 1, 1]], '/C': [['2 (Estonia)', 1, 1]]}
    assert shopping([gun('1', 'Cargador')], u) == {'/C': [['1 (Estonia)', 0, 1]]}
    assert all(c[0] for s in g['expediciones'] for c in s['caps'][:2])
    assert not any('Parent' in g['items'][p][0] for s in g['expediciones'] for c in s['caps'] for p in c[0] if p in g['items'])
    assert g['gran']['gran'] is True and lua([True, False, 1]) == '{true,\nfalse,\n1}'
    assert len(g['series']) == len(g['medallas']) - 1 == len(series.SERIES) and g['rango'][2] == sum(g['medallas'].values()) + payload['series']['gifts']['n']
    print({k: len(v) for k, v in g.items() if k != 'rev'}, (DATA / FILE).stat().st_size, 'bytes')
    for k in ('montar', 'falta', 'mover'):
        print(k, dict(collections.Counter(x[0] for x in g[k])), g[k][:3], g[k][-2:])
    for p, (n, t, *_) in g['items'].items():
        if n in ('Frolovka', 'Frolovka Bolt', '6B2', 'BAR M1918A2'):
            print('##', n, '\n' + t)

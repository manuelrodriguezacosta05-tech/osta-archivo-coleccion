"""Texto de las placas que el mod pone junto a las armas expuestas: nombre, país y año, y lo que distingue esa variante.

Para cada arma se listan las piezas que la hacen distinta de otra igual (la culata plegable, el cañón corto, el tambor…);
el mod mira cuáles lleva puestas. La pieza corriente de cada modelo no se comenta. Se comprueba solo:
python -X utf8 pipeline/placas.py
"""
import collections
import json
import re

from config import DATA, DOCS

# Tipo de pieza: palabras al final del nombre en el juego, en español, y género para los adjetivos.
# El orden es el de importancia: en la placa solo caben dos.
KINDS = [(r'(?:Upper Receiver)', 'Cajón', 'o'), (r'Stock', 'Culata', 'a'), (r'Barrel', 'Cañón', 'o'), (r'(?:Suppressor|Suppresor)', 'Silenciador', 'o'),
         (r'(?:Handguards?|Foregrip)', 'Guardamanos', 'o'), (r'Drum Magazine', 'Tambor', 'o'), (r'(?:Bayonet)', 'Bayoneta', 'a'),
         (r'Rocket', 'Cohete', 'o'), (r'(?:Magazine|PMAG)', 'Cargador', 'o'), (r'Slide', 'Corredera', 'a'), (r'(?:Pistol Grip|Grips?)', 'Empuñadura', 'a'),
         (r'Dust Cover', 'Tapa', 'a'), (r'Bolt', 'Cerrojo', 'o'), (r'(?:Ammo )?Box', 'Caja de munición', 'a'), (r'Bipod', 'Bípode', 'o'), (r'Tripod', 'Trípode', 'o'),
         (r'(?:Grenade Launcher|GP-25)', 'Lanzagranadas', 'o'), (r'Anti Aircraft Sight', 'Mira antiaérea', 'a'), (r'Grenade', 'Granada', 'a')]
SCOPE = 1.5  # las miras van justo detrás de la culata
WORDS = [(r'Bosnian', 'bosni{g}'), (r'Border ?guard(?: Green)?', 'verde de guardafronteras'), (r'Khyber Pass Custom', 'artesanal del Khyber'), (r'Later Ribbed', 'estriad{g} tardí{g}'),
         (r'Early Ribbed', 'estriad{g} tempran{g}'), (r'Early Simple', 'lis{g} tempran{g}'), (r'Constant Curve', 'de curva continua'), (r'Custom Plastic Knob', 'con pomo de plástico'),
         (r'Dark AG4S', 'AG-4S oscuro'), (r'Beaverbarf', 'jaspead{g}'), (r'Black Rubber Fencing', 'de esgrima negra'), (r'Gray Rubber Fencing', 'de esgrima gris'),
         (r'Sling Swivel', 'con anilla para correa'), (r'Spear Point', 'de punta de lanza'), (r'Chisel Point', 'de punta de cincel'), (r'Chromed Parade', 'cromada de gala'),
         (r'Brass Handle', 'con puño de latón'), (r'Plastic Grips', 'con cachas de plástico'), (r'Wood Grips', 'con cachas de madera'), (r'Single Rib', 'de un nervio'), (r'Two Rib', 'de dos nervios'),
         (r'Folding Wire', 'plegable de alambre'), (r'Wire', 'de alambre'), (r'Sawn-Off', 'recortad{g}'), (r'Early', 'tempran{g}'), (r'Late', 'tardí{g}'), (r'Updated', 'mejorad{g}'), (r'Wood', 'de madera'),
         (r'(?:Polymer|Plastic)', 'de polímero'), (r'Plum', 'ciruela'), (r'Bakelite', 'de baquelita'), (r'Steel', 'de acero'), (r'Aluminium', 'de aluminio'), (r'Collapsible', 'extensible'),
         (r'Short', 'cort{g}'), (r'Smooth', 'lis{g}'), (r'Ribbed', 'estriad{g}'), (r'Black', 'negr{g}'), (r'BLK', 'negr{g}'), (r'FDE', 'arena'), (r'Tan', 'arena'), (r'Green', 'verde'), (r'Unblued', 'sin pavonar'), (r'Dress', 'de gala'),
         (r'Hooked', 'con gancho'), (r'Skeletonized', 'de esqueleto'), (r'Split', 'partid{g}'), (r'Fixed', 'fij{g}'), (r'Waffle', 'de rejilla'), (r'Slabside', 'de caras planas'), (r'Sidestamp', 'con marca lateral'),
         (r'Chinese', 'chin{g}'), (r'Romanian', 'ruman{g}'), (r'Hungarian', 'húngar{g}'), (r'Belgian', 'belga'), (r'East German', 'de Alemania Oriental'), (r'Lily', 'con lirio'), (r'Custom', 'a medida'),
         (r'(\d+)[- ]?(?:rnd|rd|Round)', r'de \1 cartuchos'), (r'(\d+)-Slot', r'de \1 ranuras'), (r'Combo', ''), (r'Grips', '')]
# Nombres que no se entienden solos o donde la pieza corriente también dice algo a simple vista.
EXACT = {'M1 Carbine Stock': 'Culata fija', 'M1A1 Carbine Stock': 'Culata plegable de paracaidista', 'IZh-43 Barrel': 'Cañón largo', 'IZh-43 Short Barrel': 'Cañón corto', 'IZ-180 Stock': 'Culata IZ-180',
         'AKS-74 stock': 'Culata plegable', 'AKS-74U stock': 'Culata plegable de AKS-74U', 'Early AKS stock': 'Culata plegable temprana', 'G3 Stock': 'Culata fija', 'PPSh-41 Magazine': 'Cargador curvo', 'M1891 Obrez Stock': 'Culata recortada (obrez)',
         'Thompson Foregrip': 'Empuñadura delantera', 'Ersatz bayonet': 'Bayoneta ersatz (de emergencia)', 'Blokadnik Bayonet': 'Bayoneta del bloqueo de Leningrado', 'Bramit Mosin Suppressor': 'Silenciador Bramit',
         'M1D Garand Flashhider': 'Apagallamas M1D', 'AR-15 Carryhandle': 'Asa de transporte', 'M82A1CQ Barrel': 'Cañón corto (CQ)', 'CAR15 Stock': 'Culata CAR-15', 'East German PSO-1': 'Visor PSO-1 de Alemania Oriental',
         '30rnd Pmag': 'Cargador PMAG de 30 cartuchos', 'M4 Plum RIS Handguard': 'Guardamanos RIS ciruela', 'M4 RIS Handguard': 'Guardamanos RIS',
         '7.62 AK PMAG': 'Cargador PMAG', 'Steel 5.45 AK Magazine': 'Cargador de acero', 'Romanian 40rnd 5.45 AK Magazine': 'Cargador rumano de 40 cartuchos', '10rnd 7.62 AK Magazine': 'Cargador de 10 cartuchos',
         'Belgian Nagant Grips': 'Cachas belgas', 'G36 Red Dot': 'Visor de punto rojo', 'BAR Carryhandle': 'Asa de transporte', 'PG-2 Grenade': 'Granada PG-2'}
# Otros nombres con que el juego llama a la misma arma en sus piezas.
ALIAS = {'Karabiner 98 kurz': ['Karabiner 98'], 'Leningrad PPD40': ['PPD-40'], 'Vladivostok PPD40': ['PPD-40'], 'Gewehr 98M': ['Gewehr 98'], 'SMLE Mk III': ['SMLE'], 'Berdan No.2': ['Berdan']}
PLAIN = {'Cargador', 'Cerrojo', 'Tapa', 'Empuñadura', 'Corredera', 'Cajón', 'Culata', 'Cañón', 'Guardamanos'}  # sin adjetivo no distinguen nada


def key(path):
    return path.split(' ', 1)[-1]


def label(part, weapon, optional=False, usual=False):
    """(importancia, texto) de una pieza montada en un arma, o None si es la corriente.

    usual: es la que más lleva ese modelo; decir solo de qué arma viene (el M38 sale con cerrojo de M91/30) no la distingue."""
    part = ' '.join(part.split())
    n, kind, g, rest = next(((i, k, g, re.sub(r'\b' + rx + r'\b', ' ', part, flags=re.I)) for i, (rx, k, g) in enumerate(KINDS)
                             if re.search(r'\b' + rx + r'\b', part, re.I)), (SCOPE, 'Visor', 'o', re.sub(r'\bscope\b', '', part, flags=re.I)))
    if part in EXACT:
        return n, EXACT[part]
    if 'Bramit' in part:
        return n, 'Silenciador Bramit'
    first = weapon.split(' ')[0]
    for name in (weapon, *ALIAS.get(weapon, []), *([first] if any(ch.isdigit() for ch in first) or first.isupper() else [])):  # "PK Dust Cover" en una PK no dice nada nuevo
        rest = re.sub(r'(?<![\w/-])' + re.escape(name) + r'(?![\w/-])', ' ', rest, flags=re.I)
    if 'AK' in weapon or weapon.startswith(('RPK', 'M70', 'M92', 'Type', 'PM md', 'AMD', 'Milled', 'MPi')):
        rest = re.sub(r'(?<![\w/-])(?:AKM/AK74|AK-?74|AKM|AK|AKS)(?![\w/-])', ' ', rest)
    rest = re.sub(r'(?<![\w/-])(?:Mosin|AR15|AR-15|RPK|Zastava(?: M70)?|MP-133/153|M1 Thompson)(?![\w/-])', ' ', rest)
    said = []
    for rx, es in WORDS:
        m = re.search(r'(?<![\w/-])' + rx + r'(?![\w/-])', rest, re.I)
        if m:
            said.append(m.expand(es) if '\\' in es else es.format(g=g))
            rest = rest[:m.start()] + ' ' + rest[m.end():]
    rest = ' '.join(rest.split())
    if usual and not said and kind in PLAIN:
        return None
    if rest:
        said.insert(0, rest if kind in ('Visor', 'Bayoneta', 'Cohete', 'Lanzagranadas', 'Granada') or re.match(r'(Izhmash|Tula|Molot|FN|HK|MOE|CTR|SOPMOD|PRS|RIS|M203|MK16|NT4|RC2|Vladivostok|TsNII|SWS|B10U|STANAG|A2)', rest) else 'de ' + rest)
    said = [x for x in said if x]
    if not said:
        return (n, 'Con ' + kind.lower()) if kind == 'Tambor' or optional and kind not in PLAIN else None
    return n, f'{kind} {" ".join(said)}'


def build(catalogue, universe, names={}):
    """Arma -> [nombre, 'país · año', {pieza: [importancia, texto]}]."""
    out = {}
    data = {c['id']: c for c in catalogue}
    for i in universe['items']:
        if '/Receivers/' not in i['path'] or i['name'].endswith(' Parent'):
            continue
        c = data.get(key(i['path']))
        if not c:
            continue
        facts = [] if c['nation'] == 'Por confirmar' else [c['nation'].replace(' / Commonwealth', '').replace(' / región', '')]
        if not c['date'].startswith('Sin fech'):
            facts.append(c['date'].split(' · ')[0])
        slots = collections.defaultdict(dict)
        for field in ('natural', 'compatible'):
            for p in i[field] if isinstance(i[field], list) else []:
                slots[p.get('slot')][key(p['path'])] = p['name']
        must = {t for s in (i['slots'] if isinstance(i['slots'], list) else []) if 'Required' in s['tags'] for t in s['tags']}
        marks = {}
        weight = {key(p['path']): p.get('weight') or 0 for p in i['natural']} if isinstance(i['natural'], list) else {}
        for slot, options in slots.items():
            for path, name in options.items():
                if len(options) > 1 or slot not in must:
                    x = label(name, i['name'], slot not in must, 0 < weight.get(path, 0) == max(weight.get(o, 0) for o in options))
                    if x:
                        marks[path] = [int(x[0] * 10), x[1]]
        out[c['id']] = [names.get(c['id'], c['name']), ' · '.join(facts), marks]
    return out


if __name__ == '__main__':
    assert label('M1A1 Carbine Stock', 'M1 Carbine')[1] == 'Culata plegable de paracaidista'
    assert label('MP-133/153 Wood Stock', 'MP-133')[1].endswith('de madera')
    assert label('M91/30 Bolt', 'M91/30') is None and label('M1891 Bolt', 'M91/30')[1] == 'Cerrojo de M1891'
    assert label('RPK drum magazine', 'RPK', True)[1] == 'Con tambor'
    g = build(json.loads((DOCS / 'data.json').read_text(encoding='utf-8'))['catalogue'], json.loads((DATA / 'universe.json').read_text(encoding='utf-8')))
    assert len(g) > 150 and all(len(v[1]) < 48 for v in g.values())
    seen = collections.defaultdict(set)
    for name, _, marks in g.values():
        for path, (_, text) in marks.items():
            seen[text].add(path.split('.')[-1][:-2])
    print(len(g), 'armas,', len(seen), 'rasgos')
    for t, p in sorted(seen.items()):
        print(t, '|', ', '.join(sorted(p)))

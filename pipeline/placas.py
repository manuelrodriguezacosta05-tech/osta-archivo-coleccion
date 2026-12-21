"""Texto de las placas que el mod pone junto a lo expuesto en casa: nombre, país y año, y lo que distingue esa variante.

Si lleva montada una pieza posterior al modelo, el año de la placa es el de esa pieza (`years`): entera no puede ser anterior.
Para cada arma o casco se listan las piezas que la hacen distinta de otra igual (la culata plegable, el cañón corto, el tambor…);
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
         (r'(?:Grenade Launcher|GP-25)', 'Lanzagranadas', 'o'), (r'Anti Aircraft Sight', 'Mira antiaérea', 'a'), (r'Grenade', 'Granada', 'a'),
         (r'Stirnpanzer', 'Placa frontal (Stirnpanzer)', 'a'), (r'Cover', 'Funda', 'a'), (r'Visor', 'Visera', 'a'), (r'Liner', 'Interior', 'o'), (r'Filter', 'Filtro', 'o')]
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
         (r'(\d+)[- ]?(?:rnd|rd|Round)', r'de \1 cartuchos'), (r'(\d+)-Slot', r'de \1 ranuras'), (r'Combo', ''), (r'Grips', ''),
         (r'Narrow', 'estrech{g}'), (r'Wide', 'anch{g}'), (r'Long nose', 'de nariz larga'), (r'Riot Glass', 'antidisturbios'), (r'Screwless Glass', 'de cristal sin tornillos'), (r'Gas Mask', 'para máscara de gas'),
         (r'Glassless', 'sin cristal'), (r'Glass', 'de cristal'), (r'Painted', 'pintad{g}'), (r'Yellow', 'amarill{g}'), (r'Swedish', 'suec{g}'), (r'Soviet', 'soviétic{g}'), (r'Yugoslav', 'yugoslav{g}')]
# Nombres que no se entienden solos o donde la pieza corriente también dice algo a simple vista.
EXACT = {'M1 Carbine Stock': 'Culata fija', 'M1A1 Carbine Stock': 'Culata plegable de paracaidista', 'IZh-43 Barrel': 'Cañón largo', 'IZh-43 Short Barrel': 'Cañón corto', 'IZ-180 Stock': 'Culata IZ-180',
         'AKS-74 stock': 'Culata plegable', 'AKS-74U stock': 'Culata plegable de AKS-74U', 'Early AKS stock': 'Culata plegable temprana', 'G3 Stock': 'Culata fija', 'PPSh-41 Magazine': 'Cargador curvo', 'M1891 Obrez Stock': 'Culata recortada (obrez)',
         'Thompson Foregrip': 'Empuñadura delantera', 'Ersatz bayonet': 'Bayoneta ersatz (de emergencia)', 'Blokadnik Bayonet': 'Bayoneta del bloqueo de Leningrado', 'Bramit Mosin Suppressor': 'Silenciador Bramit',
         'M1D Garand Flashhider': 'Apagallamas M1D', 'AR-15 Carryhandle': 'Asa de transporte', 'M82A1CQ Barrel': 'Cañón corto (CQ)', 'CAR15 Stock': 'Culata CAR-15', 'East German PSO-1': 'Visor PSO-1 de Alemania Oriental',
         '30rnd Pmag': 'Cargador PMAG de 30 cartuchos', 'M4 Plum RIS Handguard': 'Guardamanos RIS ciruela', 'M4 RIS Handguard': 'Guardamanos RIS',
         '7.62 AK PMAG': 'Cargador PMAG', 'Steel 5.45 AK Magazine': 'Cargador de acero', 'Romanian 40rnd 5.45 AK Magazine': 'Cargador rumano de 40 cartuchos', '10rnd 7.62 AK Magazine': 'Cargador de 10 cartuchos',
         'Belgian Nagant Grips': 'Cachas belgas', 'G36 Red Dot': 'Visor de punto rojo', 'BAR Carryhandle': 'Asa de transporte', 'BAR Stock': 'Culata de plástico', 'PG-2 Grenade': 'Granada PG-2',
         'Stirnpanzer': 'Placa frontal (Stirnpanzer)', 'M16 Liner': 'Interior M16', 'M17 Liner': 'Interior M17', 'SSh-39 Type 1 Liner': 'Interior de lengüetas (1.er tipo)', 'SSh-39 Type 2 Liner': 'Interior de tela (2.º tipo)',
         'SSh-60/68 Liner': 'Interior de SSh-60/68', 'SSh-60 White Liner': 'Interior blanco', 'SSh-68 Liner': 'Interior de SSh-68', 'SSh-40 Liner': '', 'Early SSh-40 Liner': 'Interior temprano', 'Leather SSh-40 Liner': 'Interior de cuero',
         'MP40 Lower Receiver': 'Armazón de MP40', 'Brodie MK I Liner': 'Interior Mk I', 'Brodie MK II Liner': 'Interior Mk II', 'EO-16 Filter': 'Filtro EO-16', 'GP-5 Filter': 'Filtro GP-5',
         'Maska-1Sch one-piece visor': 'Visera Maska-1Sch de una pieza', 'Maska-1Sch two-piece visor': 'Visera Maska-1Sch de dos piezas', 'Maska-1Sch White Two-Piece Visor': 'Visera blanca Maska-1Sch de dos piezas'}
# Año en que aparece una pieza, por su clase. Solo las que se conocen; con «ca.» las que se discuten entre fuentes. Lo que no está aquí no cambia la fecha.
YEARS = [(r'M9130(Bolt|Stock|Bayonet)', 1930), (r'M38Stock', 1938), (r'M44(Stock|Bayonet)', 1944), (r'BlokadnikK98Bayonet', 1941),
         (r'S9805Bayonet', 1905), (r'ErsatzBayonet', 1914), (r'Kar98K(Bolt|Stock|Magazine|Bayonet|ParadeBayonet)', 1935), (r'M48MauserBolt', 1948), (r'ZF39Scope', 1939), (r'ZF41Scope', 1941),
         (r'P1907\w*SMLEBayonet', 1907), (r'M1905E1\w+|M1(Wood|Plastic)GripsBayonet', 1943), (r'M1DFlashHider', 1944), (r'M1CarbineParatrooperStock', 1942), (r'M1A1Thompson30RoundMagazine', 1942),
         (r'BARStock', 1942), (r'BARCarryhandle', 1944), (r'MP40Lower', 1940), (r'(Bakelite)?MG42Stock', 1942), (r'BlackMG3Stock', 1968), (r'SVT40(Bayonet|Magazine)', 1940),
         (r'\w*PPSh41StickMagazine', 1942), (r'NVA6h4Bayonet|6h4\w*Bayonet', 1965), (r'6h5\w*Bayonet', 1989), (r'GP25', 1978), (r'PSO1', 1963), (r'AK74Stock|AKS74Stock|(Izhmash|Tula)\w*AK74Magazine', 1974), (r'AKS74UStock', 1979),
         (r'PG7VLRocket', 'ca. 1977'), (r'(PG7R|TBG7)Rocket', 'ca. 1988'), (r'PKM(Barrel|DustCover)', 1969), (r'(?!M4)\w*Plum\w*(Stock|Handguard|PistolGrip)|\w*PlumAK74Magazine', 'ca. 1986'),
         (r'(AK74|AK|RPK)Polymer(Stock|Handguard)|AKBlackPistolGrip|IzhmashPolymerAK74Magazine', 1991), (r'M4M203Handguard|M4QuadRailHandguard|M4PolymerHandguard|ARDetachableCarryhandle', 1994),
         (r'M9Bayonet(Green)?', 1984), (r'M7Bayonet', 1964), (r'30RoundPMAG', 2007),
         (r'SSh39Liner', 'ca. 1941'), (r'M16Liner', 1916), (r'M17Liner', 1917), (r'BrodieWW2Liner', 1938), (r'SSh68Liner', 1968)]
NATIONS = [(r'(TIG|Norwegian|Swedish|Yugoslav) PSH-77', 'Suiza'), (r'Afghan M16/M17', 'Alemania')]  # fabricante; el catálogo dice quién lo usó o no lo sabe
SAME = {('SSh-39 Obr.38', 'SSh39Liner')}  # esa pieza es la suya de origen: aquí no cambia el año
BASE = {'M16/M17': '1916'}  # el casco es el mismo: que sea M16 o M17 lo dice el interior
# Otros nombres con que el juego llama a la misma arma en sus piezas.
ALIAS = {'Karabiner 98 kurz': ['Karabiner 98'], 'Leningrad PPD40': ['PPD-40'], 'Vladivostok PPD40': ['PPD-40'], 'Gewehr 98M': ['Gewehr 98'], 'SMLE Mk III': ['SMLE'], 'Berdan No.2': ['Berdan']}
PLAIN = {'Cargador', 'Cerrojo', 'Tapa', 'Empuñadura', 'Corredera', 'Cajón', 'Culata', 'Cañón', 'Guardamanos'}  # sin adjetivo no distinguen nada


# Lo que se expone además de las armas, según la ruta. Las gorras van con los cascos.
TYPES = [(r'/Helmets/|/Misc/(?!.*DeathCap).*(?:Cap(?:Obr|Butan|Berezka|VSR|_C)|Hat_C|Pilotka|Panamka)', 'casco'), (r'/Misc/.*(?:Cross|Medal)', 'medalla'), (r'/Armor/', 'chaleco')]
# País y año de creación de condecoraciones y chalecos conocidos: el catálogo los tiene sin contrastar.
USSR, DE, US = 'URSS / Rusia', 'Alemania', 'Estados Unidos'
FACTS = {'WW1IronCross': (DE, 1914), 'WW1IronCrossRibboned': (DE, 1914), 'WW1IronCrossRibbonedNonCombat': (DE, 1914), 'GrandCrossIronCross': (DE, 1914),
         'WW2IronCross': (DE, 1939), 'WW2IronCrossRibboned': (DE, 1939), 'IronCrossKnightsCross': (DE, 1939), 'WarMeritMedal': (DE, 1940),
         **{f'{d}YearFaithfulServiceCross': (DE, 1938) for d in (25, 40, 50)}, **{f'WarMerit{x}': (DE, 1939) for x in ('Cross', 'CrossRibboned', 'CrossSwordless', 'CrossSwordlessRibboned')},
         'SovietCourageMedal': (USSR, 1938), 'LeningradMedal': (USSR, 1942), 'MoscowMedal': (USSR, 1944), 'PartisanMedal1st': (USSR, 1943), 'PartisanMedal2nd': (USSR, 1943),
         'BerlinMedal': (USSR, 1945), 'VictoryOverGermanyMedal': (USSR, 1945), 'USSRVeteranMedal': (USSR, 1976), 'USAmericanCampaignMedal': (US, 1942), 'USWW2VictoryMedal': (US, 1945)}


def kind_of(path):
    return next((k for rx, k in TYPES if re.search(rx, path)), None)


def years(universe):
    """Pieza -> [año en que aparece (número, o texto con «ca.»), texto]. El texto es para armas en las que el juego no la da por suya."""
    out = {}
    for i in universe['items']:
        for field in ('natural', 'compatible'):
            for p in i[field] if isinstance(i[field], list) else []:
                name = p['path'].split('.')[-1][:-2]
                hits = [y for rx, y in YEARS if re.fullmatch(rx, name)]
                if hits:
                    out[key(p['path'])] = [max(hits, key=last_year), (label(p['name'], '') or (0, ''))[1]]
    return out


def last_year(facts):
    """Último año que admite la fecha, o None si no la tiene. El mod hace la misma cuenta en placas.lua."""
    found = [int(y) for y in re.findall(r'\d{4}', str(facts))]
    return max(found) + 9 * ('década de ' in str(facts)) if found else None


def key(path):
    return path.split(' ', 1)[-1]


def label(part, weapon, optional=False, usual=False):
    """(importancia, texto) de una pieza montada en un arma, o None si es la corriente.

    usual: es la que más lleva ese modelo; decir solo de qué arma viene (el M38 sale con cerrojo de M91/30) no la distingue."""
    part = ' '.join(part.split())
    n, kind, g, rest = next(((i, k, g, re.sub(r'\b' + rx + r'\b', ' ', part, flags=re.I)) for i, (rx, k, g) in enumerate(KINDS)
                             if re.search(r'\b' + rx + r'\b', part, re.I)), (SCOPE, 'Visor', 'o', re.sub(r'\bscope\b', '', part, flags=re.I)))
    if part in EXACT:
        return (n, EXACT[part]) if EXACT[part] else None
    if 'Bramit' in part:
        return n, 'Silenciador Bramit'
    first = weapon.split(' ')[0]
    for name in filter(None, (weapon, *ALIAS.get(weapon, []), *([first] if any(ch.isdigit() for ch in first) or first.isupper() else []))):  # "PK Dust Cover" en una PK no dice nada nuevo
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
    """Arma -> [nombre, 'país · año', {pieza: [importancia, texto]}]. Cascos, medallas y chalecos llevan además su tipo al final."""
    out = {}
    data = {c['id']: c for c in catalogue}
    dates = {p: last_year(y) for p, (y, _) in years(universe).items()}
    for i in universe['items']:
        kind = kind_of(i['path'])
        if '/Receivers/' not in i['path'] and not kind or i['name'].endswith(' Parent'):
            continue
        c = data.get(key(i['path']))
        if not c:
            continue
        nation = next((n for rx, n in NATIONS if re.search(rx, c['name'])), c['nation'])
        facts = [] if nation == 'Por confirmar' else [nation.replace(' / Commonwealth', '').replace(' / región', '')]
        if not c['date'].startswith('Sin fech'):
            facts.append(BASE.get(c['name']) if kind == 'casco' and c['name'] in BASE else c['date'].split(' · ')[0])
        if kind == 'casco' and re.search(r'\bM35\b', c['name']) and not last_year(facts):
            facts = [facts[0] if facts else DE, '1935 (modelo)']  # el casco base es alemán; la decoración puede ser posterior
        if kind:
            facts = list(map(str, FACTS.get(c['id'].split('.')[-1][:-2]) or facts))
        slots = collections.defaultdict(dict)
        for field in ('natural', 'compatible'):
            for p in i[field] if isinstance(i[field], list) else []:
                slots[p.get('slot')][key(p['path'])] = p['name']
        must = {t for s in (i['slots'] if isinstance(i['slots'], list) else []) if 'Required' in s['tags'] for t in s['tags']}
        marks = {}
        weight = {key(p['path']): p.get('weight') or 0 for p in i['natural']} if isinstance(i['natural'], list) else {}
        base = last_year(facts[-1]) if facts else None
        for slot, options in slots.items():
            for path, name in options.items():
                late = base and dates.get(path, 0) > base  # cambia el año de la placa: hay que decir por qué
                if len(options) > 1 or slot not in must or late:
                    x = label(name, i['name'], slot not in must, not late and 0 < weight.get(path, 0) == max(weight.get(o, 0) for o in options))
                    if x:
                        marks[path] = [int(x[0] * 10), x[1]] + [0] * ((i['name'], path.split('.')[-1][:-2]) in SAME)
        out[c['id']] = [names.get(c['id'], c['name']), ' · '.join(facts), marks] + [kind] * bool(kind)
    return out


if __name__ == '__main__':
    assert label('M1A1 Carbine Stock', 'M1 Carbine')[1] == 'Culata plegable de paracaidista'
    assert label('MP-133/153 Wood Stock', 'MP-133')[1].endswith('de madera')
    assert label('M91/30 Bolt', 'M91/30') is None and label('M1891 Bolt', 'M91/30')[1] == 'Cerrojo de M1891'
    assert label('RPK drum magazine', 'RPK', True)[1] == 'Con tambor'
    g = build(json.loads((DOCS / 'data.json').read_text(encoding='utf-8'))['catalogue'], json.loads((DATA / 'universe.json').read_text(encoding='utf-8')))
    types = collections.Counter(v[3] for v in g.values() if len(v) > 3)
    assert types['casco'] > 100 and types['medalla'] > 20 and types['chaleco'] > 15, types
    assert '/Game/Items/Misc/TallDeathCap.TallDeathCap_C' not in g and g['/Game/Items/Misc/WW1IronCross.WW1IronCross_C'][1] == 'Alemania · 1914'
    y = years(json.loads((DATA / 'universe.json').read_text(encoding='utf-8')))
    unused = [rx for rx, _ in YEARS if not any(re.fullmatch(rx, k.split('.')[-1][:-2]) for k in y)]
    assert not unused, unused
    assert next(v for k, v in y.items() if k.endswith('.TulaPlumAK74Magazine_C')) == ['ca. 1986', 'Cargador Tula AK-74 ciruela']
    assert last_year('Alemania · década de 1930') == 1939 and last_year('URSS') is None
    assert g['/Game/Items/Receivers/MP38.MP38_C'][2]['/Game/Items/Parts/MP40Lower.MP40Lower_C'][1] == 'Armazón de MP40'
    assert g['/Game/Items/Helmets/M35SS.M35SS_C'][1] == 'Alemania · 1935 (modelo)'
    assert all(last_year(v[1]) == 1935 for v in g.values() if v[3:] == ['casco'] and re.search(r'\bM35\b', v[0]))
    assert len(g) > 150 and all(len(v[1]) < 48 for v in g.values())
    seen = collections.defaultdict(set)
    for name, _, marks, *_ in g.values():
        for path, (_, text, *_) in marks.items():
            seen[text].add(path.split('.')[-1][:-2])
    print(len(g), 'armas,', len(seen), 'rasgos')
    for v in g.values():
        if v[3:] == ['casco'] and v[2]:
            print('casco', v[0], '|', v[1], '|', '; '.join(x[1] for x in v[2].values()))
    print('fechas', {k.split('.')[-1][:-2]: v for k, v in sorted(y.items())})
    for t, p in sorted(seen.items()):
        print(t, '|', ', '.join(sorted(p)))

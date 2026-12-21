"""Series de la colección: conjuntos de modelos con medalla de bronce, plata u oro, y el rango que dan.

Cada serie es una expresión sobre la ruta del objeto en el juego: un modelo nuevo que encaje entra solo.
Solo cuentan los objetos enteros y sin daño. Se comprueba solo:  python -X utf8 pipeline/series.py
"""
import json
import re

from config import DOCS

SERIES = [
    ('Mosin del ejército', r'Receivers/(Mosins/(EarlyM91|M91|M1891Dragoon|M1907Mosin|M9130|M9130Hex|M38)|M44)'),
    ('Mosin finlandeses', r'Receivers/Mosins/(M27|M39|SakoHunting)Mosin'),
    ('Mosin de tirador', r'Receivers/Mosins/(PE|PEM|PU43)Mosin'),
    ('Fusiles Berdan', r'Receivers/Berdan2.*'),
    ('SVT y AVT', r'Receivers/[SA]VT\d.*'),
    ('Primeros AK', r'Receivers/Type[123]AKS?'),
    ('AKM y AK-74', r'Receivers/(AKMS?|AKMN|AKMSNPBS1|AK74[MN]?|AKS74U?N?|AKS74UB)'),
    ('AK de otros países', r'Receivers/(AMD6\d|P[Mm]Md\d\d|PMmd65|PAmd86|MPiKM72|STGAKMSK|MilledType56.*|Type562|Type68|Type681|ZastavaM70.*|ZastavaM92|wz88Tantal|FMAK4711)'),
    ('Ametralladoras RPK', r'Receivers/RPKS?(74)?N?'),
    ('Familia Dragunov', r'Receivers/(SVD[MS]?|Tigr|DragunovMA)'),
    ('Subfusiles soviéticos', r'Receivers/(PPD.*|PPS4\d|PPSh41|LaterPPSh41|LeningradPPD40|VladivostokPPD40)'),
    ('Subfusiles alemanes', r'Receivers/(EarlyMP40|MP38|MP40|MP41R?|MP3008)'),
    ('El camino al StG44', r'Receivers/((Early)?M[Kk][Bb]42H|StG44)'),
    ('Ametralladoras alemanas', r'Receivers/MG\d.*'),
    ('Ametralladoras soviéticas', r'Receivers/(DP27|DPM|PK[MP]?|DShKM?)'),
    ('Thompson', r'Receivers/(Late)?M19\d\dThompson|Receivers/M1(A1)?Thompson'),
    ('Fusiles Mauser', r'Receivers/(Gewehr98.*|Kar98[AK]|MauserStandardmodell|M48MauserSniper|G40k)'),
    ('Fusiles americanos de la guerra', r'Receivers/(M1Garand|M1DGarand|M1Carbine|BAR|BARM1918|M3A?1?Greasegun)'),
    ('M16 y M4', r'Receivers/AR15/(M16A\d|M4Carbine|M4A1|ColtModel\d+)'),
    ('Pistolas alemanas', r'Receivers/(P08|ArtilleryP08|P38|PP)'),
    ('Pistolas soviéticas', r'Receivers/(TT|Makarov|AP[BS]|PBPistol|PSSPistol)'),
    ('Lanzacohetes RPG', r'Receivers/(RPG.*|RShG2|Type69)'),
    ('Cascos alemanes M16 y M18', r'Helmets/(M16|M16Painted|M18|M18Earcut|M18Painted|M16Afghan)'),
    ('Cascos alemanes M35 y M42', r'Helmets/(M35|M35Green|M35Luftwaffe|M35Luftschutz|KriegsmarineM35|M42|M42Luftwaffe|M42Polizei|M42Undecalled)'),
    ('Cascos camuflados', r'Helmets/(M35(Normandy|MediterraneanCamo|SandCamo|TwoToneCamo|Winter)|SnowCamoM15Adrian|SSh68Painted|ZSh1Painted)'),
    ('Cascos Pickelhaube', r'Helmets/.*Pickelhaube.*'),
    ('Cascos Adrian', r'Helmets/.*Adrian.*'),
    ('Cascos SSh', r'Helmets/(SSh36|SSh36Obr3\d|SSh39|SSh39Star|SSh40|SSh60|SSh68)'),
    ('Cascos yugoslavos M59', r'Helmets/M59.*'),
    ('Cascos de fuerzas especiales', r'Helmets/(Altyn|K6-3|Maska.*|RysT|VityazS|ZSh1|LShZ1|STSh81|Sokil|SovietPSH77|TigPSH77)'),
    ('Chalecos soviéticos y rusos', r'Armor/.*'),
    ('Gorras de marinero', r'Misc/Hats/.*SailorHat'),
    ('Gorras de campaña', r'Misc/Hats/(M88Cap.*|Panamka|Pilotka)'),
    ('Medallas soviéticas', r'Misc/(BerlinMedal|LeningradMedal|MoscowMedal|PartisanMedal.*|SovietCourageMedal|VictoryOverGermanyMedal|USSRVeteranMedal)'),
    ('Armas de trinchera', r'Misc/(1917TrenchKnife|1918TrenchKnife|FrenchNail|TrenchClub|TrenchMace|NahkampfmesserKnife)'),
    ('Granadas soviéticas', r'UXO/(F1|F1Ceramic|F1Koveshnikov|F1Training|RGD33|RGD5|RGN|RG42|RPG40|RPG43|RussianM1914Grenade)'),
    ('Granadas alemanas', r'UXO/(Kugelhandgranate|M17EggGrenade|M24|M24Bundle|M39|M43|Zeitzunder)'),
    ('Granadas americanas', r'UXO/(MK1Grenade|MK2Grenade|YellowMK2Grenade|MK3A[12]|M67Grenade|M84Flash)'),
    ('Vainas de artillería', r'UXO/Casings/.*'),
]
GROUPS = {'Receivers': 'Armas', 'Helmets': 'Cascos y protección', 'Armor': 'Cascos y protección',
          'Misc': 'Uniforme y condecoraciones', 'UXO': 'Granadas y munición'}
GIFTS = 'Devuelto a casa'  # piezas de expediciones mandadas a la familia: bronce con 1, plata con 5 y oro con 12; además, un punto cada una
MEDALS = ['Sin medalla', 'Bronce', 'Plata', 'Oro']  # la mitad, tres cuartos y la serie entera
RANKS = [(0, 'Aficionado'), (20, 'Coleccionista'), (45, 'Experto'), (80, 'Conservador jefe')]  # puntos: 1, 2 y 3 por medalla


def level(good, total):
    return 3 if good >= total else 2 if good * 4 >= total * 3 else 1 if good * 2 >= total else 0


def to_next(good, total):
    """Cuántos faltan para la siguiente medalla (0 con el oro)."""
    return next((n - good for n in range(good, total + 1) if level(n, total) > level(good, total)), 0)


def rank(points):
    return max(i for i, (n, _) in enumerate(RANKS) if points >= n)


def build(catalogue, gifts=0):
    out = []
    for title, pattern in SERIES:
        models = [c for c in catalogue if re.fullmatch(pattern, c['asset']) and not c['name'].endswith(' Parent')]
        if not models:
            continue
        names = [m['name'] for m in models]
        good = sum(m['good'] > 0 for m in models)
        out.append({'title': title, 'group': GROUPS[models[0]['asset'].split('/')[0]], 'good': good, 'total': len(models),
                    'medal': level(good, len(models)), 'to_next': to_next(good, len(models)), 'models': [
            {'id': m['id'], 'name': m['name'] if names.count(m['name']) == 1 else f"{m['name']} ({m['asset'].split('/')[-1]})",
             'state': 'good' if m['good'] else 'repair' if m['owned'] else 'missing'}
            for m in sorted(models, key=lambda m: m['name'].casefold())]})
    medal = sum(gifts >= n for n in (1, 5, 12))
    points = sum(s['medal'] for s in out) + medal + gifts
    i = rank(points)
    later = RANKS[i + 1] if i + 1 < len(RANKS) else None
    return {'points': points, 'level': i, 'rank': RANKS[i][1], 'from': RANKS[i][0],
            'next': later and {'rank': later[1], 'points': later[0]}, 'sets': out,
            'gifts': {'title': GIFTS, 'n': gifts, 'medal': medal, 'to_next': next((n - gifts for n in (1, 5, 12) if gifts < n), 0)}}


if __name__ == '__main__':
    r = build(json.loads((DOCS / 'data.json').read_text(encoding='utf-8'))['catalogue'])
    assert [s['title'] for s in r['sets']] == [t for t, _ in SERIES], 'hay series sin ningún modelo'
    assert all(3 <= s['total'] <= 22 for s in r['sets']), [(s['title'], s['total']) for s in r['sets']]
    assert [level(n, 8) for n in (0, 3, 4, 5, 6, 7, 8)] == [0, 0, 1, 1, 2, 2, 3] and [level(n, 3) for n in range(4)] == [0, 0, 1, 3]
    assert [to_next(n, 8) for n in (0, 4, 6, 8)] == [4, 2, 2, 0] and to_next(2, 3) == 1
    assert [rank(n) for n in (0, 19, 20, 45, 79, 80, 117)] == [0, 0, 1, 2, 2, 3, 3]
    assert [(g['points'], g['gifts']['medal'], g['gifts']['to_next']) for g in (build([], n) for n in (0, 1, 5, 12))] == [(0, 0, 1), (2, 1, 4), (7, 2, 7), (15, 3, 0)]
    print(r['points'], 'puntos ·', r['rank'])
    for s in r['sets']:
        print(f"{MEDALS[s['medal']]:12} {s['good']:>2}/{s['total']:<2} {s['title']}")

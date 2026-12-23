"""Conjuntos que se pueden montar en cada arma o casco: qué piezas fijas van juntas, de cuándo son y qué accesorios les van.

El mod compara el que llevas con cada uno y dice qué cambiar (opciones.lua). Los de varias piezas están elegidos a mano (CONJUNTOS);
donde solo se puede elegir una pieza, hay un conjunto por cada opción. Solo entran piezas que el juego da por buenas para ese modelo.
Se comprueba solo: python -X utf8 pipeline/conjuntos.py
"""
import collections
import json
import re

import epocas
import placas
from config import DATA

BAQ74, CIR74, NEG74 = r'IzhmashBakeliteAK74Magazine|TulaAK74Magazine', r'TulaPlumAK74Magazine|\w*Plum\w*AK74Magazine', r'\w*Polymer\w*AK74Magazine'
MOLOT = r'MolotRPK74Magazine|IzhmashRPK74Magazine'
AKM_MAG = r'IzhmashAKMagazine|SteelAKMagazine'
# modelo -> [(nombre, piezas fijas, accesorios a juego)]. Va por la clase del objeto; el primero que encaja.
CONJUNTOS = [
    (r'AK74N?', [('Madera y baquelita', ['AKWoodHandguard', 'AK74Stock', 'AKBakelitePistolGrip'], [BAQ74, '6h4Bayonet']),
                 ('Ciruela', ['AKPlumHandguard', 'AK74PlumStock', 'AKPlumPistolGrip'], [CIR74, '6h5Bayonet']),
                 ('Polímero negro', ['AKPolymerHandguard', 'AK74PolymerStock', 'AKBlackPistolGrip'], [NEG74, '6h5Bayonet']),
                 ('Verde de guardafronteras', ['AKBorderGuardlHandguard', 'AK74BorderGuardGreenStock', 'AKBorderGuardPistolGrip'], ['BorderguardPaintedAK74Magazine', '6h5BorderGuardBayonet']),
                 ('Verde de guardafronteras, el temprano', ['EarlyBorderGuardAKHandguard', 'EarlyBoderGuardAKStock', 'EarlyBorderGuardAKPistolGrip'], ['BorderguardAK74Magazine', '6h4BorderGuardBayonet'])]),
    (r'AKS74N?|AKS366\w*', [('Madera y baquelita', ['AKWoodHandguard', 'AKS74Stock', 'AKBakelitePistolGrip'], [BAQ74, '6h4Bayonet']),
                 ('Ciruela', ['AKPlumHandguard', 'AKS74Stock', 'AKPlumPistolGrip'], [CIR74, '6h5Bayonet']),
                 ('Polímero negro', ['AKPolymerHandguard', 'AKS74Stock', 'AKBlackPistolGrip'], [NEG74, '6h5Bayonet'])]),
    (r'AKS74U[BN]?', [('Madera y baquelita', ['AKS74UHandguard', 'AKS74UStock', 'AKBakelitePistolGrip'], [BAQ74]),
                 ('Madera y ciruela', ['LateAKS74UHandguard', 'AKS74UStock', 'AKPlumPistolGrip'], [CIR74]),
                 ('Madera y negro', ['LateAKS74UHandguard', 'AKS74UStock', 'AKBlackPistolGrip'], [CIR74])]),
    (r'AKMN?', [('Todo madera', ['AKWoodHandguard', 'AKMStock', 'AKWoodPistolGrip'], [AKM_MAG]),
                ('Madera y baquelita', ['AKWoodHandguard', 'AKMStock', 'AKBakelitePistolGrip'], [AKM_MAG, '6h4Bayonet']),
                ('Verde de guardafronteras', ['EarlyBorderGuardAKHandguard', 'EarlyBoderGuardAKStock', 'EarlyBorderGuardAKPistolGrip'], ['BorderGuardAKMMagazine'])]),
    (r'RPK74N?', [('Todo madera', ['RPKWoodHandguard', 'RPKStock', 'AKWoodPistolGrip', 'AKSmoothDustCover'], [MOLOT]),
                  ('Madera y baquelita', ['RPKWoodHandguard', 'RPKStock', 'AKBakelitePistolGrip', 'AKSmoothDustCover'], [MOLOT]),
                  ('Ciruela y negro', ['RPKPlumHandguard', 'PlumRPKStock', 'AKBlackPistolGrip', 'AKSmoothDustCover'], [MOLOT]),
                  ('Polímero negro', ['RPKPolymerHandguard', 'PolymerRPKStock', 'AKBlackPistolGrip', 'AKSmoothDustCover'], ['MolotBlackRPK74Magazine'])]),
    (r'RPKS74N', [('Todo madera', ['RPKWoodHandguard', 'RPKSNStock', 'AKWoodPistolGrip', 'AKSmoothDustCover'], [MOLOT]),
                  ('Madera y baquelita', ['RPKWoodHandguard', 'RPKSNStock', 'AKBakelitePistolGrip', 'AKSmoothDustCover'], [MOLOT]),
                  ('Polímero negro', ['RPKPolymerHandguard', 'RPK74MStock', 'AKBlackPistolGrip', 'AKSmoothDustCover'], ['MolotBlackRPK74Magazine'])]),
    (r'RPKS?|RPKS74', [('Todo madera', ['AKWoodPistolGrip', 'AKSmoothDustCover'], []), ('Madera y baquelita', ['AKBakelitePistolGrip', 'AKSmoothDustCover'], []),
                       ('Madera y negro', ['AKBlackPistolGrip', 'AKSmoothDustCover'], [])]),
    (r'FMAK4711', [('Polímero negro', ['RPKPolymerHandguard', 'AK74PolymerStock', 'AKBlackPistolGrip', 'AKSmoothDustCover'], []),
                   ('Ciruela', ['RPKPlumHandguard', 'AK74PlumStock', 'AKPlumPistolGrip', 'AKSmoothDustCover'], [])]),
    (r'AMD63', [('De metal y madera', ['AMD63Handguard', 'AKMStock', 'AMD63PistolGrip'], []), ('De plástico', ['AMD63PlasticHandguard', 'AMD63PlasticStock', 'AMD63PlasticPistolGrip'], [])]),
    (r'AMD65', [('AMD-65 de serie', ['AMD65Handguard', 'AMD65PistolGrip'], []), ('Con piezas de AMD-63', ['AMD63Handguard', 'AMD63PistolGrip'], []),
                ('Con plástico de AMD-63', ['AMD63PlasticHandguard', 'AMD63PlasticPistolGrip'], [])]),
    (r'SVD|Tigr', [('Madera', ['SVDHandguard', 'SVDStock'], []), ('Polímero', ['SVDPolymerHandguard', 'SVDPolymerStock'], [])]),
    (r'MP133', [('Madera', ['MP133WoodHandguard', 'MP133WoodStock'], []), ('Polímero', ['MP133PolymerHandguard', 'MP133PolymerStock'], []),
                ('Madera, sin culata', ['MP133WoodHandguard', 'MP133WoodPistolGrip'], []), ('Polímero, sin culata', ['MP133PolymerHandguard', 'MP133PolymerPistolGrip'], [])]),
    (r'MP153', [('Madera', ['MP153WoodHandguard', 'MP133WoodStock'], []), ('Polímero', ['MP153PolymerHandguard', 'MP133PolymerStock'], []),
                ('Madera, sin culata', ['MP153WoodHandguard', 'MP133WoodPistolGrip'], []), ('Polímero, sin culata', ['MP153PolymerHandguard', 'MP133PolymerPistolGrip'], [])]),
    (r'16InchAR15\w*', [('Negro', ['[78]SlotGeiselleHandguard', 'SopmodStock|M4Stock|CTRStockBlack', 'A2PistolGrip'], ['StanagMagazine']),
                  ('Arena', ['[78]SlotGeiselleHandguardFDE', 'SopmodStockFDE|CTRStock', 'TanA2PistolGrip'], [])]),
    (r'M4Carbine', [('De serie', ['M4PolymerHandguard', 'M4Stock'], ['StanagMagazine']), ('Con raíles RIS', ['M4QuadRailHandguard', 'M4Stock'], ['StanagMagazine']),
                       ('Con M203', ['M4M203Handguard', 'M4Stock'], ['StanagMagazine'])]),
    (r'M4A1', [('De serie', ['M4PolymerHandguard', 'M4Stock'], ['StanagMagazine']), ('Con raíles RIS', ['M4QuadRailHandguard', 'M4Stock'], ['StanagMagazine']),
               ('SOPMOD', ['M4QuadRailHandguard', 'SopmodStock'], ['CompM2']), ('Con M203', ['M4M203Handguard', 'M4Stock'], ['StanagMagazine'])]),
    (r'MK18Mod0', [('Con culata SOPMOD', ['M4QuadRailHandguard', 'SopmodStock'], ['CompM2']), ('Con culata M4', ['M4QuadRailHandguard', 'M4Stock'], []), ('Con culata CAR-15', ['M4QuadRailHandguard', 'CAR15Stock'], [])]),
    (r'M91', [('Temprano, con apoyadedos', ['M91Bolt', 'M91StockFingerRest'], []), ('Sin guardamanos superior', ['M91Bolt', 'M91StockWithoutUpper'], []), ('Con guardamanos superior', ['M91Bolt', 'M91Stock'], [])]),
    (r'M38', [('De origen', ['M9130Bolt', 'M38Stock'], []), ('Reconstruida en arsenal', ['M9130Bolt', 'M44Stock'], [])]),
    (r'M44', [('De origen', ['M9130Bolt', 'M44Stock'], []), ('Con cerrojo de M1891', ['M91Bolt', 'M44Stock'], [])]),
    (r'M27Mosin|M39Mosin', [('Con culata finlandesa', ['M91Bolt', 'M27MosinStock'], []), ('Con culata de M91/30', ['M9130Bolt', 'M9130Stock'], [])]),
    (r'M91Obrez', [('Recortada de un M1891', ['M91Bolt', 'M91ObrezStock'], []), ('Con piezas de Frolovka', ['FrolovkaBolt', 'FrolovkaStock'], [])]),
    (r'Gewehr98M', [('De origen', ['Gewehr98Bolt', 'Gewehr98MStock'], []), ('Con culata de Gewehr 98', ['Gewehr98Bolt', 'Gewehr98Stock'], []), ('Con culata de Karabiner 98b', ['Gewehr98Bolt', 'Kar98BStock'], [])]),
    (r'MauserStandardmodell', [('De origen', ['Gewehr98Bolt', 'MauserStandardmodellStock'], []), ('Cruzada con Karabiner 98k', ['Kar98KBolt', 'Kar98KStock'], [])]),
]


def tabla(universe, modelos, piezas):
    """modelo -> [{n: nombre, y: fecha, p: [[hueco, [piezas que valen]]], j: [accesorios a juego]}], del más antiguo al más nuevo."""
    out = {}
    for i in universe['items']:
        path = placas.key(i['path'])
        m = modelos.get(path)
        if m is None:
            continue
        huecos = {t: s['name'] for s in i['slots'] for t in s['tags'] if t not in ('Part', 'Required')}
        ops, extra, peso = collections.defaultdict(list), [], {}
        for campo in ('natural', 'compatible'):
            for p in i[campo] if isinstance(i[campo], list) else []:
                h, k = huecos.get(p['slot'], p['slot']), placas.key(p['path'])
                peso[k] = max(peso.get(k, 0), p.get('weight') or 0)
                if h not in epocas.FIJAS:
                    extra.append(k)
                elif k not in ops[h]:
                    ops[h].append(k)
        varios = {h: v for h, v in ops.items() if len(v) > 1}
        if not varios:
            continue
        cual = lambda rx, l: [p for p in l if re.fullmatch(rx, epocas.corto(p))]
        lista = []
        for nombre, fijas, juego in next((c for rx, c in CONJUNTOS if re.fullmatch(rx, epocas.corto(path))), []):
            p = [[h, v] for rx in fijas for h, l in ops.items() if (v := cual(rx, l)) and (h in varios or len(fijas) == 1)]
            falta = [rx for rx in fijas if not any(cual(rx, l) for l in ops.values())]
            if p and not falta:
                lista.append((nombre, p, [q for rx in juego for q in dict.fromkeys(cual(rx, extra))]))
        if not lista:  # una pieza que elegir (o varias sin relación): un conjunto por cada opción
            sale = {h: [p for p in v if peso[p]] or v for h, v in varios.items()}  # lo que el juego nunca le pone no se recomienda
            h = max(sale, key=lambda h: len(sale[h]))
            for p in sale[h]:
                t = m.get('n', {}).get(p) or piezas[p][2]
                t = t[:1].upper() + t[1:]
                if any(t == x[0] for x in lista):  # el juego llama igual a dos piezas
                    t += ' de cuero' if 'Leather' in p else ', otro modelo'
                lista.append((t, [[h, [p]]], []))
        a = m.get('a') or 0
        salen = []
        for nombre, p, juego in lista:
            o = epocas.montaje(m, piezas, [v[0] for _, v in p])
            if o.get('estado') == 'Modificada':  # no se recomienda lo que nunca pudo ser
                continue
            tarde = max((piezas[q][0] for _, v in p for q in v[:1] if q not in m.get('x', {})), default=0)
            y = '' if any(not piezas[v[0]][0] for _, v in p) else next(piezas[v[0]][1] for _, v in p if piezas[v[0]][0] == tarde) if a and tarde > a else 'como el modelo' if a else ''
            salen.append((max(tarde, a), {'n': nombre, 'y': y, 'p': p, 'j': juego}))
        if len(salen) > 1:
            out[path] = [c for _, c in sorted(salen, key=lambda x: x[0])]
    return out


if __name__ == '__main__':
    u = json.loads((DATA / 'universe.json').read_text(encoding='utf-8'))
    M, P = epocas.tablas(u, {})
    T = tabla(u, M, P)
    N = {placas.key(i['path']): i for i in u['items']}
    usados = {rx for rx, _ in CONJUNTOS if any(re.fullmatch(rx, epocas.corto(k)) for k in T)}
    print('sin usar:', [rx for rx, _ in CONJUNTOS if rx not in usados])
    ak = next(v for k, v in T.items() if epocas.corto(k) == 'AK74')
    assert [c['n'] for c in ak][0] == 'Madera y baquelita' and {'Ciruela', 'Polímero negro'} <= {c['n'] for c in ak}, ak
    for v in T.values():
        assert len({c['n'] for c in v}) == len(v), v
        assert all(p in P for c in v for _, l in c['p'] for p in l + c['j'])
    print(len(T), 'modelos con conjuntos,', sum(map(len, T.values())), 'conjuntos')
    import sys
    if 'lista' in sys.argv:
        for k, v in T.items():
            print(N[k]['name'], '|', ' / '.join(f"{c['n']} [{c['y']}] {len(c['p'])}p {len(c['j'])}j" for c in v))

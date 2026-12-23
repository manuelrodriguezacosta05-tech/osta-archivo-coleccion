"""Año de armas y cascos con piezas de distintas épocas.

Manda el año del modelo. Debajo se dice de cuándo es lo que lleva montado:
  Conjunto / Mezcla  piezas fijas posteriores al modelo, pero de cuando aún se fabricaba
  Modificada         una pieza fija posterior al fin de la fabricación
  Arsenal            esa pieza se ponía de verdad en las reconstrucciones (con fuente)
  Híbrida            una pieza propia de otro modelo
Cargador, bayoneta, mira y demás piezas de quitar y poner se anotan aparte y no cambian la época.
Las fechas están en data/anios.json. placas.lua hace esta misma cuenta con lo que lleva montado en ese momento.
Se comprueba solo: python -X utf8 pipeline/epocas.py
"""
import collections
import functools
import json
import re

import idioma
import placas
from config import DATA

FIJAS = {'Stock', 'StockFront', 'Handguard', 'UpperHandguard', 'PistolGrip', 'Grip', 'Grips', 'DustCover', 'Bolt', 'Barrel', 'Slide', 'Upper',
         'Lower', 'Shroud', 'HeatShield', 'GasTube', 'Liner', 'Handle', 'TriggerGuard', 'FCG'}
MARGEN = 3  # años: por debajo de esto, la diferencia es de las fuentes y no de la pieza
# Acabados de la familia AK, por la clase de la pieza.
ACABADO = [(r'(?!M4)\w*Plum\w*(Stock|Handguard|PistolGrip)', 'ciruela'), (r'(AK74|AK|RPK)Polymer(Stock|Handguard)|PolymerRPKStock|AKBlackPistolGrip', 'polímero negro'),
           (r'AKWoodHandguard|AKFlatHandguard|AKMStock|AK74Stock|AKWoodPistolGrip|RPKWoodHandguard|RPKSN?Stock|RPKStock', 'madera')]
# Piezas corrientes cuyo nombre no dice de qué son.
NOMBRES = {'AKBakelitePistolGrip': 'Empuñadura de baquelita', 'AKWoodHandguard': 'Guardamanos de madera', 'AKMStock': 'Culata de madera de AKM', 'AK74Stock': 'Culata de madera de AK-74',
           'RPKStock': 'Culata de madera de RPK', 'SVDHandguard': 'Guardamanos de madera', 'SVDStock': 'Culata de madera'}
ORDEN = ['madera', 'ciruela', 'polímero negro']
HIBRIDAS = [(r'MP38', r'MP40Lower'), (r'MG3', r'(Bakelite)?MG42Stock'), (r'(Gewehr98M|\w*Standard\w*)', r'Kar98K(Bolt|Stock)')]
# Donde la pieza es la que hace el modelo: nombre y año.
DEFINE = [(r'M16', r'M17Liner', 'Casco M17', '1917'), (r'M16', r'M16Liner', 'Casco M16', '1916'), (r'M16(Afghan|Painted)', r'M17Liner', '', '1917')]


@functools.lru_cache
def cargar():
    return json.loads((DATA / 'anios.json').read_text(encoding='utf-8'))


def fecha(a):
    """Texto de una fecha: 1974, ca. 1986, década de 1930; None si no se sabe."""
    if not a or not a.get('d'):
        return None
    return {'exacta': '{}', 'ca': 'ca. {}', 'decada': 'década de {}'}[a['p']].format(a['d'])


def historia(path):
    """Campos de fecha para una fila de la web, o {} si no hay nada."""
    a = cargar()['fechas'].get(path) or {}
    if not a.get('d'):
        return {}
    url = a.get('f') or ''
    return {'year': a['d'], 'end': a['d'] + 9 * (a['p'] == 'decada'), 'date': fecha(a), 'precision': 'Con fuente' if a['p'] == 'exacta' else 'Orientativa',
            'date_note': a.get('n') or '', 'source': '', 'source_title': re.sub(r'^https?://(www\.)?([^/]+).*', r'\2', url), 'source_url': url}


def corto(path):
    return path.split('.')[-1][:-2]


def tablas(universe, years):
    """(modelos, piezas). years: año del modelo que enseña la web, por clase.

    pieza -> [año, fecha en texto, nombre, 1 si es fija, acabado]
    modelo -> {a: año, z: último año de fabricación, x: piezas que no cuentan, h: híbridas, r: de arsenal, d: {pieza: [nombre, año]}, n: nombre de la pieza sin repetir el del modelo}"""
    datos = cargar()
    F, arsenal = datos['fechas'], {(m, p) for m, p, _ in datos['arsenal']}
    ES = idioma.nombres(universe)
    seguras = {p for p in placas.years(universe)}
    piezas, modelos = {}, {}
    for i in universe['items']:
        if i['is_part'] or not i['slots'] or i['name'].endswith(' Parent'):
            continue
        path = placas.key(i['path'])
        tipo = {t: s['name'] for s in i['slots'] for t in s['tags'] if t not in ('Part', 'Required')}
        opciones = collections.defaultdict(dict)
        for campo in ('natural', 'compatible'):
            for p in i[campo] if isinstance(i[campo], list) else []:
                opciones[p['slot']][placas.key(p['path'])] = p['name']
        a = F.get(path, {})
        year = years.get(path) or a.get('d')
        m = {k: v for k, v in (('a', year), ('z', a.get('h'))) if v}
        if m.get('z', 9999) < m.get('a', 0):
            del m['z']
        x, h, r, d, nom_corto = {}, {}, {}, {}, {}
        for slot, ps in opciones.items():
            fija = tipo.get(slot, slot) in FIJAS
            for p, nombre in ps.items():
                y = F.get(p, {}).get('d')
                n = corto(p)
                if p not in piezas or fija:
                    texto = placas.label(nombre, '')
                    piezas[p] = [y or 0, fecha(F.get(p)) or '', NOMBRES.get(n) or (texto[1] if texto else ES.get(nombre, nombre)), int(fija),
                                 next((k for rx, k in ACABADO if fija and re.fullmatch(rx, n)), '')]
                propio = placas.label(nombre, i['name'])
                if propio and n not in NOMBRES and propio[1] != piezas[p][2]:
                    nom_corto[p] = propio[1]
                if y and year and (len(ps) == 1 or y - year <= (1 if p in seguras else MARGEN)):
                    x[p] = 1
                if any(re.fullmatch(b, corto(path)) and re.fullmatch(c, n) for b, c in HIBRIDAS):
                    h[p] = 1
                if (path, p) in arsenal:
                    r[p] = 1
                for b, c, nom, cuando in DEFINE:
                    if re.fullmatch(b, corto(path)) and re.fullmatch(c, n):
                        d[p] = [nom, cuando]
        m.update({k: v for k, v in (('x', x), ('h', h), ('r', r), ('d', d), ('n', {p: t for p, t in nom_corto.items() if p not in x})) if v})
        modelos[path] = m
    return modelos, piezas


def montaje(m, P, puestas):
    """{estado, texto, aparte, nombre, fecha} de un modelo con esas piezas puestas. Igual que `epoca` en placas.lua."""
    o = {}
    if not m:
        return o
    for p in puestas:
        if p in m.get('d', {}):
            o['nombre'], o['fecha'] = m['d'][p]
    con = [([*P[p][:2], m.get('n', {}).get(p, P[p][2]), *P[p][3:]], p) for p in puestas if p in P]
    por = lambda t: (-t[0][0], t[0][2])
    di = lambda v: v[2] + ((', {}' if v[2].endswith(')') else ' ({})').format(v[1]) if v[1] else '')
    baja = lambda t: t[:1].lower() + t[1:]
    a = m.get('a')
    tarde = sorted(((v, p) for v, p in con if a and v[0] > a and p not in m.get('x', {}) and p not in m.get('d', {})), key=por)
    fijas = [(v, p) for v, p in tarde if v[3]]
    sueltas = [v for v, p in tarde if not v[3]]
    if sueltas:
        t = di(sueltas[0])
        o['aparte'] = t if t.startswith('Con ') else 'Con ' + baja(t)
    arsenal = [v for v, p in sorted(con, key=por) if p in m.get('r', {}) and (not a or v[0] > a)]
    hibrida = [v for v, p in sorted(con, key=por) if p in m.get('h', {})]
    ajena = [v for v, p in fijas if m.get('z') and v[0] > m['z'] and p not in m.get('r', {})]
    if ajena:
        o['estado'], o['texto'] = 'Modificada', di(ajena[0])
    elif arsenal:
        o['estado'], o['texto'] = 'De arsenal', 'Reconstruida: ' + baja(di(arsenal[0]))
    elif hibrida:
        o['estado'], o['texto'] = 'Híbrida', di(hibrida[0])
    elif fijas:
        v = fijas[0][0]
        cuenta = collections.Counter(w[4] for w, _ in con if w[3] and w[4])
        if v[4] and len(cuenta) > 1:
            k = sorted(cuenta, key=ORDEN.index)
            o['texto'] = 'Mezcla: ' + ', '.join(k[:-1]) + f' y {k[-1]}, como mínimo de {v[1]}'
        elif v[4] and cuenta[v[4]] > 1:
            o['texto'] = f'Conjunto {"de " * (v[4] != "ciruela")}{v[4]}, {v[1]}'
        else:
            o['texto'] = di(v)
    return o


def frase(o):
    return ' · '.join(o[k] for k in ('nombre', 'estado', 'texto', 'aparte') if o.get(k))


if __name__ == '__main__':
    u = json.loads((DATA / 'universe.json').read_text(encoding='utf-8'))
    M, P = tablas(u, {})
    pieza = {corto(p): p for p in P}
    modelo = {corto(p): p for p in M}

    def v(m, *ps):
        return montaje(M[modelo[m]], P, [pieza[p] for p in ps])

    ak = v('AK74', 'AK74Stock', 'AKWoodHandguard', 'AKPlumPistolGrip', 'TulaPlumAK74Magazine')
    assert ak['texto'] == 'Mezcla: madera y ciruela, como mínimo de ca. 1986' and 'estado' not in ak and ak['aparte'].startswith('Con cargador Tula'), ak
    assert v('AK74', 'AK74Stock', 'AKWoodHandguard') == {}
    assert v('MP38', 'MP40Lower') == {'estado': 'Híbrida', 'texto': 'Armazón de MP40 (ca. 1940)'}, v('MP38', 'MP40Lower')
    assert v('M38', 'M44Stock')['estado'] == 'De arsenal'
    # una pieza ajena: la culata de polímero en un AKM, aunque el juego no la tenga entre las suyas
    m, p = M[modelo['AKM']], pieza['AK74PolymerStock']
    assert montaje(m, P, [p])['estado'] == 'Modificada', (m, P[p], montaje(m, P, [p]))
    assert 'estado' not in v('RPG7V', 'PG7RRocket') and v('RPG7V', 'PG7RRocket')['aparte'].startswith('Con cohete')
    print(len(M), 'modelos,', sum('a' in m for m in M.values()), 'con año;', len(P), 'piezas,', sum(bool(x[0]) for x in P.values()), 'con año')

"""El oficio de excavador: experiencia, niveles y títulos, con las mismas cuentas que oficio.lua dentro del juego.

Todo sale del diario ya publicado, así que no guarda nada. Se comprueba solo:  python -X utf8 pipeline/oficio.py
"""
import math

MAXIMO = 50
TITULOS = [(1, 'Curioso'), (4, 'Aprendiz'), (8, 'Buscador'), (12, 'Rastreador'), (16, 'Excavador'), (21, 'Excavador experimentado'),
           (26, 'Conocedor del terreno'), (31, 'Experto'), (37, 'Maestro excavador'), (44, 'Gran maestro'), (50, 'Leyenda del detector')]


def pide(n):
    """Puntos para pasar del nivel n al siguiente."""
    return 60 + math.floor(14 * n ** 1.5 + .5)


def objeto(cents, new, broken):
    x = 5 + math.floor(math.sqrt(cents / 100) + .5)
    return (x // 2 if broken else x) + (20 if new else 0)


def nivel(xp):
    n = 1
    while n < MAXIMO and xp >= pide(n):
        xp -= pide(n)
        n += 1
    return n, xp


def web(visits):
    por = {'Desenterrar': sum(objeto(c, n, b) for v in visits for _, c, n, b, *_ in v['items']), 'Retos': 15 * sum(len(v['retos']) for v in visits),
           'Cartas antiguas': 40 * sum(bool(v.get('letter') and v['letter'][0]) for v in visits), 'Expediciones': 60 * sum(bool(v.get('exp')) for v in visits),
           'Gran expedición': 75 * sum(bool(v.get('gran')) for v in visits), 'Entregas a familias': 100 * sum(bool(v.get('gift')) for v in visits),
           'Conjuntos': 35 * sum(len(v.get('conjuntos', [])) for v in visits),
           'Archivos': 30 * sum(len(v.get('averiguadas', [])) for v in visits), 'Fiestas': 25 * sum(len(v.get('fiestas', [])) for v in visits),
           'Historias': 30 * sum(k for v in visits for *_, k in v.get('historias', []))}
    xp = sum(por.values())
    n, have = nivel(xp)
    return {'xp': xp, 'nivel': n, 'maximo': MAXIMO, 'titulo': [t for m, t in TITULOS if n >= m][-1], 'lleva': have, 'pide': pide(n),
            'por': {k: v for k, v in por.items() if v}, 'titulos': [{'nivel': m, 'nombre': t, 'puntos': sum(pide(i) for i in range(1, m))} for m, t in TITULOS]}


if __name__ == '__main__':
    import re
    from config import NATIVE_RUNTIME
    assert objeto(2700, 0, 0) == 10 and objeto(6500, 0, 1) == 6 and objeto(12150, 1, 0) == 36 and nivel(0) == (1, 0) and nivel(pide(1)) == (2, 0)
    assert nivel(10 ** 7)[0] == MAXIMO and all(pide(n) < pide(n + 1) for n in range(1, MAXIMO))
    lua = NATIVE_RUNTIME / 'ue4ss/Mods/OstaCheatMenu/Scripts/oficio.lua'
    if lua.exists():  # las dos copias tienen que decir lo mismo
        s = lua.read_text(encoding='utf-8')
        assert [(int(a), b) for a, b in re.findall(r"\{(\d+),'([^']+)'\}", s)] == TITULOS and '60+math.floor(14*n^1.5+.5)' in s and f'M.maximo={MAXIMO}' in s
    import json
    import diario
    w = web(json.loads(diario.FILE.read_text(encoding='utf-8')) if diario.FILE.exists() else [])
    print('oficio: bien ·', w['nivel'], w['titulo'], w['xp'], w['por'], '· nivel 50 a los', w['titulos'][-1]['puntos'])

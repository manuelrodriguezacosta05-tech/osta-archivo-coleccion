"""Logros y especialidades, con la misma lista que logros.lua dentro del juego.

El juego decide cuándo se gana cada uno y lo apunta en el diario; aquí solo se recogen y se guardan. Se comprueba solo:
  python -X utf8 pipeline/logros.py
"""
from collections import Counter

import oficio
from config import DATA

FILE = DATA / 'logros.json'
RAMAS = [('Armero', 'Armas', ('Receivers',)), ('Recambista', 'Piezas sueltas', ('Parts',)), ('Artificiero', 'Proyectiles y artillería', ('UXO',)),
         ('Sombrerero', 'Cascos y chalecos', ('Helmets', 'Armor')), ('Chatarrero', 'Chatarra', ('Junk',)),
         ('Anticuario', 'Todo lo demás', ('Misc', 'Jewelry', 'Tools', 'Books', 'Food', 'Crates', 'Furniture'))]
RANGOS = [(0, 'Novato'), (150, 'Aficionado'), (500, 'Entendido'), (1200, 'Especialista'), (2500, 'Experto'), (5000, 'Eminencia')]
# clave, nombre, qué hay que hacer, secreto
LISTA = [
    ('primera', 'Algo es algo', 'Desentierra tu primer objeto', False),
    ('cien', 'Agujetas', 'Desentierra 100 objetos', False),
    ('quinientos', 'La espalda ya no es lo que era', 'Desentierra 500 objetos', False),
    ('dosmil', 'Topo honorífico', 'Desentierra 2.000 objetos', False),
    ('chatarra', 'Chatarrero con estudios', 'Desentierra 50 trozos de chatarra', False),
    ('herraduras', 'Suerte a kilos', 'Reúne 10 herraduras. El caballo no aparece', False),
    ('candados', 'Sin llaves y a lo loco', 'Desentierra 10 candados', False),
    ('latas', 'Cena para uno', 'Desentierra 15 latas vacías', False),
    ('ruedas', 'Ahora solo falta el coche', 'Desentierra 4 neumáticos', False),
    ('espejos', 'Espejito, espejito', 'Desentierra 7 retrovisores', False),
    ('casquillos', 'Alguien se lo pasó en grande', 'Desentierra 40 casquillos', False),
    ('vecinos', 'Los vecinos están preocupados', 'Desentierra 75 proyectiles y restos', False),
    ('pinas', 'Esto no es una piña', 'Desentierra 10 granadas', False),
    ('armas', 'Para abrir un museo', 'Desentierra 40 armas', False),
    ('cascos', 'Solo tengo una cabeza', 'Desentierra 20 cascos', False),
    ('cien_euros', 'Esto va a la vitrina', 'Saca una pieza de más de 100 €', False),
    ('trescientos', 'No se lo cuentes a nadie', 'Saca una pieza de más de 300 €', False),
    ('ahorros', 'El banco está bajo tierra', 'Desentierra 10.000 € en total', False),
    ('nuevos', 'Ese no lo tenía', 'Desentierra 50 cosas nuevas para la colección', False),
    ('unamas', 'Una más y me voy', 'Saca 20 objetos en una visita', False),
    ('dijeuna', 'Dije que una más', 'Saca 45 objetos en una visita', False),
    ('mundo', 'Con la pala a cuestas', 'Excava en los siete campos', False),
    ('noche', 'Con nocturnidad', 'Desentierra 15 objetos de noche', False),
    ('lluvia', 'Barro hasta las cejas', 'Desentierra 25 objetos lloviendo', False),
    ('nieve', 'No siento los dedos', 'Desentierra 15 objetos nevando', False),
    ('niebla', 'No veo ni la pala', 'Desentierra 10 objetos con niebla', False),
    ('retos', 'Eso no me lo dices en la calle', 'Cumple 25 retos', False),
    ('cartas', 'Cartero fiel', 'Resuelve 3 cartas antiguas', False),
    ('novela', 'Me lo he leído entero', 'Completa una expedición', False),
    ('familia', 'Buena gente', 'Entrega un hallazgo a su familia', False),
    ('cena', 'Ya te guardan sitio en la mesa', 'Haz 5 entregas a familias', False),
    ('vecino', 'Vecino de toda la vida', 'Vive 30 días de juego', False),
    ('callos', 'Callos en las manos', 'Llega al nivel 15 de excavador', False),
    ('leyenda', 'Que alguien le ponga una calle', 'Llega al nivel 50 de excavador', False),
    ('experto', 'De esto sé un rato', 'Sé Especialista en algo', False),
    ('detodo', 'Un poco de todo', 'Sé Aficionado en las seis especialidades', False),
    ('radio', 'Aquí Radio Riga', 'Enciende la radio de casa', False),
    ('estufa', 'Calorcito', 'Enciende la estufa', False),
    ('museo', 'Comisario de exposiciones', 'Coloca 25 objetos con vista previa', False),
    ('nivelado', 'Con nivel de burbuja', 'Cuelga 10 armas rectas en un panel', False),
    ('cartero', 'El cartero llama diez veces', 'Completa la gran expedición', False),
    ('correo', 'Abonado a Correos', 'Lee 25 cartas o periódicos del buzón', False),
    ('pluma', 'A vuelta de correo', 'Contesta 10 cartas', False),
    ('mate', 'Su madre pregunta si da clases', 'Gana al ajedrez por correo', True),
    ('navidad', 'Espíritu navideño', 'Decora una casa por Navidad', False),
    ('nombre', 'Tenía nombre', 'Completa la historia de alguien', False),
    ('memoria', 'Memoria de la comarca', 'Completa 10 historias', False),
    ('nadie', 'Que no falte nadie', 'Completa las 26 historias', False),
    ('cafe', 'Ni para un café', 'Saca algo que valga menos de 20 céntimos', True),
    ('forense', 'Arqueología forense', 'Saca 5 cosas rotas seguidas', True),
    ('paseo', 'Un paseíto por el campo', 'Vuelve de excavar sin nada', True),
    ('pararrayos', 'Pararrayos con patas', 'Excava en plena tormenta', True),
    ('dormir', 'Mañana madrugas', 'Excava entre las 3 y las 6 de tu reloj de verdad', True),
    ('sesiente', 'Pues se siente', 'Deja una carta antigua sin resolver', True),
    ('fantasma', 'En esta casa hay algo', 'Dale 40 veces a los interruptores', True),
    ('perchero', 'Eso no se cuelga ahí', 'Cuelga un casco en la pared', True),
]


def merged(old, path=None):
    """{clave: segundos} de lo ganado. Lo ya publicado no se pierde aunque el diario empiece de cero."""
    import diario
    path, got, known = path or diario.source(), dict(old), {x[0] for x in LISTA}
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines() if path and path.exists() else []:
        t = line.split('\t')
        if len(t) > 3 and t[2] == 'logro' and t[3] in known and t[0].isdigit():
            got.setdefault(t[3], int(t[0]))
    return got


def web(visits, got):
    points = Counter()
    for v in visits:
        for path, cents, new, broken, *_ in v['items']:
            points[(path.split('/') + ['Misc'] * 4)[3]] += oficio.objeto(cents, new, broken)
    skills = []
    for name, what, folders in RAMAS:
        p = sum(points[f] for f in folders)
        after = [r for r in RANGOS if r[0] > p]
        skills.append({'nombre': name, 'de': what, 'puntos': p, 'rango': [t for m, t in RANGOS if p >= m][-1], 'pide': after[0][0] if after else None})
    feats = [{'nombre': n, 'texto': t, 'secreto': s, 'cuando': got[k]} if k in got else {'secreto': True} if s else {'nombre': n, 'texto': t, 'secreto': False}
             for k, n, t, s in LISTA]
    return {'especialidades': sorted(skills, key=lambda x: -x['puntos']), 'lista': feats, 'ganados': len(got), 'total': len(LISTA)}


if __name__ == '__main__':
    import json
    import re
    import tempfile
    from pathlib import Path

    import diario
    from config import NATIVE_RUNTIME
    assert len({x[0] for x in LISTA}) == len(LISTA) == len({x[1] for x in LISTA})
    with tempfile.TemporaryDirectory() as t:
        p = Path(t, 'd.tsv')
        p.write_text('5\t0\tlogro\tcien\n9\t0\tlogro\tcien\n7\t0\tlogro\tinventado\nx\t0\tlogro\tarmas\n', encoding='utf-8')
        assert merged({'radio': 1}, p) == {'radio': 1, 'cien': 5}
    w = web([{'items': [['/Game/Items/Junk/Lock.Lock_C', 720, 0, 0]]}], {'cafe': 3})
    assert w['especialidades'][0]['nombre'] == 'Chatarrero' and w['ganados'] == 1 and [x for x in w['lista'] if x.get('cuando')][0]['nombre'] == 'Ni para un café'
    assert sum(set(x) == {'secreto'} for x in w['lista']) == sum(x[3] for x in LISTA) - 1  # los secretos no se chivan
    lua = NATIVE_RUNTIME / 'ue4ss/Mods/OstaCheatMenu/Scripts/logros.lua'
    if lua.exists():  # las dos listas tienen que decir lo mismo
        s = lua.read_text(encoding='utf-8')
        assert [(a, b, c, bool(d)) for a, b, c, d in re.findall(r"^    \{'(\w+)','([^']+)','([^']+)',(?:MAPAS|\d+),.*?(,true)?\},$", s, re.M)] == LISTA
        assert [(int(a), b) for a, b in re.findall(r"\{(\d+),'([^']+)'\}", s)] == RANGOS
    print('logros: bien ·', len(LISTA), web(json.loads(diario.FILE.read_text(encoding='utf-8')), merged({}))['especialidades'][0])

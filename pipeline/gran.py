"""La gran expedición: una sola historia de diez capítulos. Cada uno empieza con una carta en el buzón de la casa de Estonia.

Los nueve primeros buscan un objeto concreto y de metal; el décimo, una pieza que falte, la elige el mod. El juego la recibe con
los datos y apunta cada capítulo en el diario. También recoge los periódicos semanales que escribe el mod.
Se comprueba solo:  python -X utf8 pipeline/gran.py
"""
import json
import re

from config import DATA

FILE = DATA / 'periodicos.json'
TITLE = 'Las diez cartas de Johannes'
# región, objeto (expresión sobre su ruta en el juego), carta, pista al llegar al mapa, lo que se sabe al encontrarlo.
CHAPTERS = [
    ('Estonia', r'Junk/Lock',
     'No nos conocemos. He encontrado el cuaderno de mi abuelo Johannes, que fue cartero. En 1944 le quedaron diez cartas sin entregar, y lo suyo no era dejar las cosas a medias: se fue a repartirlas. En cada parada enterró algo. Yo no sé cavar. Me han dicho que usted, demasiado.',
     'Primera parada: el candado de su saca de correos. «A partir de aquí, las cartas van en el bolsillo», escribió.',
     'La primera carta era para una viuda de la aldea. Era la factura del carbón. La pagó Johannes.'),
    ('Estonia', r'Junk/Horseshoe',
     '¡Lo ha encontrado! Quédeselo, por favor: a mi gato le daba miedo. El cuaderno sigue. Johannes repartía con una yegua, Tuisk, que se paraba en todas las casas donde alguna vez le habían dado una manzana. Tardaron cuatro días en hacer once kilómetros.',
     'Tuisk perdió una herradura y Johannes la enterró. La yegua lo tomó como excusa para no seguir.',
     'La segunda carta era de amor y llegó seis años tarde. Se casaron igual.'),
    ('Estonia', r'Jewelry/SilverRing',
     'La tercera pesaba. Dentro iba un anillo para una tal Vaike, de parte de un marinero. Vaike ya estaba casada con el panadero, y muy contenta. Leyó la carta, se rio, lloró un poco y le dijo a Johannes que hiciera con el anillo lo que quisiera.',
     'Lo que quiso fue enterrarlo bajo los árboles. «Que lo encuentre alguien sin prisa», puso.',
     'El marinero abrió una pescadería en Tallin. Mandó arenques a la boda de cada hijo de Vaike. Fueron cinco.'),
    ('Francia', r'Tools/Toolbox',
     'Agárrese: la cuarta iba a Francia. Cualquiera la habría echado al buzón, pero el abuelo decía que un cartero no echa cartas, las entrega. Viajó con un circo, de ayudante del mecánico. En esta página hay una mancha que, según mi madre, es de oso.',
     'Al dejar el circo enterró su caja de herramientas. El oso, por lo visto, no quería que se fuera.',
     'La carta era para un relojero y decía: «Llegaré tarde». El relojero contestó que ya se había dado cuenta.'),
    ('Francia', r'Junk/TinCan',
     'La quinta era para una niña, Colette, de parte de su padre. Colette tenía la cara llena de chocolate y muchas preguntas. El padre vivía dos calles más abajo y no se atrevía a llamar a la puerta. El abuelo llamó por él. Al fin y al cabo, era su oficio.',
     'Merendaron los tres de una lata. Johannes la enterró para acordarse del sitio.',
     'Colette fue la primera cartera de su pueblo. También llamaba siempre a la puerta.'),
    ('Balcanes', r'Junk/SovietBinoculars',
     'La sexta llevaba unas señas estupendas: «A Luka, la casa de arriba». Arriba había catorce casas y en nueve vivía un Luka. Johannes fue probando, y en todas le dieron de comer. Según el cuaderno, engordó tres kilos antes de dar con el bueno.',
     'La buscó con unos prismáticos prestados. Al encontrarla los enterró de pura vergüenza: era la primera casa.',
     'La carta decía: «Luka, ven a cenar». Así que el abuelo cenó por décima vez.'),
    ('Balcanes', r'Junk/ModelNiva',
     'La séptima la entregó ya jubilado, en autobús y con mi madre regañándole. Era para un maestro, de una alumna que le debía una disculpa por un cristal roto. Habían pasado más de treinta años. El maestro se acordaba del cristal, de la piedra y de la puntería.',
     'El maestro le había quitado a la alumna un coche de juguete. Se lo dio a Johannes para que lo devolviera.',
     'La alumna contestó que lo dejara enterrado, que ella todavía tenía buena puntería.'),
    ('Afganistán', r'Junk/Hammer',
     'La octava cruza medio mundo. Era para un carpintero afgano que una vez hizo una mesa para un barco estonio. Dentro iba el dinero, en billetes que ya no valían en ningún país. El abuelo lo supo a mitad de camino y siguió adelante: «Una deuda es una deuda».',
     'El carpintero no quiso el dinero. Se tomaron un té y enterró el martillo: aquella mesa había sido la última.',
     'Los billetes siguen enmarcados en el taller. Debajo pone: «Pagado. Tarde, pero pagado».'),
    ('Afganistán', r'Receivers/(Fancy)?Hookah',
     'La novena no tenía nombre ni señas, solo el dibujo de una montaña con dos picos. Johannes tardó dos años en encontrarla. Al pie había una casa de té. El dueño abrió el sobre, miró el papel en blanco y dijo: «Por fin». No quiso explicar nada más. Estoy como usted.',
     'Estuvieron callados hasta la noche. El dueño enterró la pipa: «Esta conversación no se puede mejorar».',
     'Esa noche el cuaderno solo dice: «Queda una. Me la sé de memoria y no sé a quién llevarla».'),
    ('Estonia', None,
     'Solo queda la décima, y aquí se acaba el cuaderno. Johannes volvió a casa con la carta en el bolsillo. La última semana salía cada tarde con la pala y volvía silbando. Lo que enterró no era suyo: se lo dieron en 1944 para que nadie volviera a usarlo. Encuéntrelo y sabremos el final.',
     'Última parada. «Aquí dejo lo que pesaba. La carta no: esa ya tiene buzón», escribió.',
     'Aquí termina el reparto de Johannes. Pero falta una carta, y Liis cree que sabe a qué dirección va.'),
]
ENDING = ('La décima estaba escondida en la tapa del cuaderno, y en el sobre pone la dirección de su casa. Me temblaban las manos y la he abierto, perdone. Dice así: '
          '«A quien viva aquí cuando yo termine: gracias por salir a mirar. Las cosas perdidas no quieren volver; quieren que alguien las encuentre. Riegue las peonías. '
          'Johannes Tamm, cartero». P. D.: el buzón también lo puso él.')


def found(visits):
    """Capítulos resueltos: número -> (visita, mapa, pieza)."""
    out = {}
    for v in sorted(visits, key=lambda v: v['id']):
        if v.get('gran'):
            out.setdefault(v['gran'][0], (v['id'], v['map'], v['gran'][1]))
    return out


def build(universe, visits=()):
    """Para el juego: la historia con las rutas de sus objetos en la versión actual y por dónde va en los demás ordenadores."""
    def find(pattern):
        return [i['path'].split(' ', 1)[-1] for i in universe['items'] if pattern and re.fullmatch(pattern, i['asset'])]
    return {'id': 'gran', 'gran': True, 'titulo': TITLE, 'caps': [[find(p), clue, region, letter, after] for region, p, letter, clue, after in CHAPTERS],
            'final': ENDING, 'hechos': max(found(visits), default=0)}


def web(visits):
    """Solo lo ya descubierto: ni las cartas ni los capítulos por llegar se publican."""
    f = found(visits)
    return {'title': TITLE, 'total': len(CHAPTERS), 'end': ENDING if len(CHAPTERS) in f else None,
            'chapters': [{'n': n, 'letter': CHAPTERS[n - 1][2], 'after': CHAPTERS[n - 1][4], 'visit': v, 'map': m, 'piece': p} for n, (v, m, p) in sorted(f.items())]}


def papers(old, path=None):
    """Los periódicos apuntados por el juego, del más nuevo al más viejo. Los ya publicados no se pierden."""
    import diario
    path, got = path or diario.source(), {p['at']: p for p in old}
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines() if path and path.exists() else []:
        t = line.split('\t')
        if len(t) == 9 and t[2] == 'periodico' and t[0].isdigit() and t[3].isdigit() and t[4].isdigit():
            got.setdefault(int(t[0]), {'at': int(t[0]), 'n': int(t[3]), 'dia': int(t[4]), 'title': t[5], 'lead': t[6], 'body': t[7],
                                       'news': [x.split('::', 1) for x in t[8].split('|') if '::' in x]})
    return sorted(got.values(), key=lambda p: -p['at'])


if __name__ == '__main__':
    import tempfile
    from pathlib import Path

    from diario import COUNTRY
    g = build(json.loads((DATA / 'universe.json').read_text(encoding='utf-8')))
    assert len(g['caps']) == 10 and all(c[0] for c in g['caps'][:9]) and not g['caps'][9][0] and g['hechos'] == 0
    assert {c[2] for c in g['caps']} == set(COUNTRY.values())
    assert max(len(c[1]) for c in g['caps']) <= 135 and max(len(c[4]) for c in g['caps']) <= 135 and max(len(c[3]) for c in g['caps']) <= 330 and len(ENDING) <= 430
    v = [{'id': 5, 'map': 'Pine', 'gran': [1, 'Candado']}, {'id': 3, 'map': 'Birch'}, {'id': 9, 'map': 'Pine', 'gran': [2, 'Herradura']}]
    assert build({'items': []}, v)['hechos'] == 2 and [c['n'] for c in web(v)['chapters']] == [1, 2] and web(v)['end'] is None
    with tempfile.TemporaryDirectory() as t:
        p = Path(t, 'd.tsv')
        p.write_text('7\t0\tperiodico\t1\t8\tT\tE\tC\tEL TIEMPO::llueve|ANUNCIOS::vendo\n8\t0\tperiodico\tx\n', encoding='utf-8')
        got = papers([{'at': 2, 'n': 0}], p)
        assert [x['at'] for x in got] == [7, 2] and got[0]['news'][1] == ['ANUNCIOS', 'vendo'] and papers(got, p) == got
    print('gran expedición: bien ·', [len(c[0]) for c in g['caps']])

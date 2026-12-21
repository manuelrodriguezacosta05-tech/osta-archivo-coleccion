"""Expediciones: historias inventadas de tres capítulos que se siguen excavando. Ninguna se repite.

Los dos primeros capítulos buscan un objeto concreto y de metal (una expresión sobre su ruta en el juego); el tercero, una pieza
de serie que falte, la elige el mod. Para añadir historias basta con escribirlas aquí: llegan al juego con los datos.
Se comprueba solo:  python -X utf8 pipeline/expediciones.py
"""
import json
import re

from config import DATA, DOCS
from diario import COUNTRY

# id (no cambiarlo nunca: es lo que marca la historia como hecha), región o None (cualquiera), título,
# (objeto 1, pista 1), (objeto 2, pista 2), pista final, desenlace.
STORIES = [
    ('violin', 'Estonia', 'El violín de Aino',
     (r'Misc/Violin', 'Aino tocaba en todas las bodas. Cuando el frente se acercó, envolvió su violín en una manta y lo enterró.'),
     (r'Jewelry/SilverRing', 'Juhan, su prometido, compró un anillo de plata. Lo escondió para dárselo cuando volviera la música.'),
     'Juhan volvió con algo del frente que no quería ver nunca más. Lo enterró lejos de la casa.',
     'Aino y Juhan se casaron aquel invierno, sin violín y sin anillo. Nunca dijeron por qué sonreían al pasar por aquí.'),
    ('herrero', 'Estonia', 'La última herradura',
     (r'Junk/Horseshoe', 'El herrero Mihkel enterraba una herradura por cada caballo que se llevaba el ejército. Esta fue la primera.'),
     (r'Junk/Hammer', 'Cuando no quedaron caballos, Mihkel enterró también el martillo. Dijo que no herraría para la guerra.'),
     'Una noche le dejaron un bulto en la fragua para que lo arreglara. Mihkel lo enterró sin abrirlo.',
     'En 1950 la fragua volvió a encenderse. El primer caballo que entró salió herrado gratis.'),
    ('oso', 'Estonia', 'El oso de Kalju',
     (r'Junk/Sickle', 'Kalju contaba que cazó un oso enorme él solo. Cuando le preguntaban con qué, juraba que con una hoz.'),
     (r'Junk/BowieKnife', 'Su hermana sabía la verdad: el oso ya estaba viejo y Kalju solo llevaba un cuchillo. Lo tiró por aquí.'),
     'Lo que de verdad llevaba Kalju aquel día no se lo contó ni a su hermana.',
     'En la taberna siguen contando la historia del oso. Cada año es un poco más grande.'),
    ('maestra', 'Estonia', 'La lata de la maestra',
     (r'Junk/TinCan', 'La maestra Leida pidió a sus alumnos que escribieran un deseo. Los metió todos en una lata y la enterró.'),
     (r'Junk/Lock', 'Cerró la escuela con un candado y enterró el candado, para que nadie pudiera volver a cerrarla.'),
     'Un alumno no pidió ningún deseo. Trajo lo que su padre tenía bajo la cama y rogó que no volviera a verse.',
     'La escuela abrió en primavera. Leida pasó lista y, por primera vez en años, no faltaba nadie.'),
    ('volga', 'Estonia', 'El Volga del director',
     (r'Junk/Steeringwheel', 'El director de la fábrica presumía de su Volga negro. Una mañana amaneció sin volante.'),
     (r'Junk/VolgaTire', 'A la semana le faltaba una rueda. El mecánico Endel juraba que no sabía nada.'),
     'Endel guardaba otra cosa que tampoco era suya, y esa sí le quitaba el sueño.',
     'Cuando el director se jubiló, Endel le regaló un Volga entero, hecho de piezas. Le resultó familiar.'),
    ('vigia', 'Estonia', 'El vigía que no miraba',
     (r'Junk/SovietBinoculars', 'Pusieron a Arvo a vigilar el bosque. Enterró los prismáticos el primer día: prefería no ver venir nada.'),
     (r'Junk/TinCan', 'Pasó tres semanas comiendo de lata y escribiendo «sin novedad». Enterró las latas para no dejar rastro.'),
     'Al final sí vino alguien, tan asustado como él. Se dieron la mano y dejaron aquí lo que llevaban.',
     'En el parte de aquel día pone «sin novedad». Arvo lo enmarcó.'),
    ('grivna', 'Estonia', 'La plata de los abuelos',
     (r'Jewelry/Grivna', 'Dicen que hace mil años un mercader enterró aquí su plata y nunca volvió a por ella.'),
     (r'Tools/Shovels/Shovel', 'En 1938 el farmacéutico Oskar vino a buscarla con una pala nueva. La pala se quedó aquí.'),
     'Oskar volvió años después, y esta vez no venía a sacar, sino a esconder.',
     'El cuaderno de Oskar termina así: «La plata puede esperar. Lo otro, mejor que no aparezca».'),
    ('lenador', 'Estonia', 'El claro del leñador',
     (r'Junk/Axe', 'Este claro lo abrió Tõnu a hachazos. El hacha la enterró cuando nació su hija: ya había talado bastante.'),
     (r'Junk/LargeSawblade', 'Le ofrecieron dinero por volver a talar. Enterró también la hoja de la sierra, por si le tentaban.'),
     'En tiempos malos el claro sirvió de escondite, y alguien dejó algo a cambio del techo.',
     'La hija de Tõnu plantó un abedul por cada árbol talado. Estás entre ellos.'),
    ('juguetero', 'Estonia', 'El juguetero',
     (r'Junk/ModelVolga', 'Rein hacía coches diminutos para los niños del barrio. Uno se lo enterró un cliente que no quiso pagar.'),
     (r'Junk/ModelTu134', 'Su mejor obra fue un avión. Su hijo lo enterró aquí el día que se marchó a volar de verdad.'),
     'Rein aprendió el oficio de joven, limando piezas que no eran de juguete. Guardó una de recuerdo.',
     'El hijo aterrizó en Tallin muchos años después. En la cabina llevaba un coche diminuto.'),
    ('vodka', 'Estonia', 'La ruta del vodka',
     (r'Junk/FuelCanister', 'Vello y Jaan pasaban vodka por el bosque. En los bidones decían que llevaban gasolina. Enterraron uno.'),
     (r'Tools/Toolbox', 'El coche iba haciendo eses y acabó en la cuneta. Enterraron la caja de herramientas para ir más ligeros.'),
     'Una noche se equivocaron de bulto y trajeron algo que no era vodka. Lo enterraron y cambiaron de oficio.',
     'Vello puso una lechería. Jaan, también. Nunca volvieron a mirar un bidón igual.'),
    ('mamut', 'Estonia', 'El mamut de la profesora',
     (r'Tools/Shovels/WideHeadShovel', 'La profesora Hilja anunció que había encontrado un mamut. Era una vaca. Enterró la pala y calló una semana.'),
     (r'Junk/Hammer2', 'Volvió sola, los domingos, con un martillo de geólogo. Lo perdió el día que casi se rinde.'),
     'Entre tanto hueso que no era de mamut apareció algo muchísimo más moderno. Hilja lo apartó sin decir nada.',
     'El mamut apareció en 1971, a veinte pasos de aquí. Hilja tardó un mes en atreverse a anunciarlo.'),
    ('violonchelo', 'Estonia', 'La orquesta de los tres',
     (r'Junk/Lock', 'Al violonchelista lo llamaron a filas. Escondió el instrumento en casa y enterró el candado del estuche.'),
     (r'Jewelry/GoldRing', 'La pianista vendió el piano para comprar comida, pero el anillo de su madre no lo vendió. Lo trajo aquí.'),
     'El tercer músico tocaba el tambor. Lo que escondió hacía bastante más ruido.',
     'En 1946 dieron un concierto con una sola silla vacía. Dicen que fue el mejor.'),

    ('ohio', 'Francia', 'Carta a Ohio',
     (r'Junk/TinCan', '«Querida Ruth: hoy he cenado caliente por fin, de lata. La he enterrado como si fuera un tesoro».'),
     (r'Helmets/M1Helmet', '«Querida Ruth: hoy he dejado el casco en la nieve y he escuchado los pájaros. Un minuto entero».'),
     '«Querida Ruth: un chico del otro lado me ha dado lo que llevaba. No sabía qué hacer con ello y lo he enterrado».',
     'Ruth guardó todas las cartas. La última la trajo él en persona.'),
    ('posada', 'Francia', 'La posada de Odette',
     (r'Junk/Lock', 'Odette servía café a quien llamara, sin mirar el uniforme. Le cerraron la puerta con candado y lo enterró.'),
     (r'Jewelry/SilverRing', 'Un soldado sin dinero le pagó con un anillo. Odette lo enterró para devolvérselo.'),
     'Otro cliente dejó un paquete debajo de la mesa y no volvió. Odette lo sacó de la casa esa misma noche.',
     'El soldado volvió en 1951 a por su anillo. Se quedó a tomar café unos cuarenta años.'),
    ('tunel', 'Francia', 'El túnel de 1917',
     (r'Misc/TrenchClub', 'Los zapadores cavaron durante meses sin ver el sol. Tallaban mazas para entretener las manos.'),
     (r'Tools/Shovels/Shovel', 'El día que sellaron el túnel dejaron fuera una pala, para el que llegara tarde.'),
     'El que llegó tarde fue Émile. Se salvó por eso, y dejó aquí algo como agradecimiento.',
     'Émile volvió cada noviembre con una cantimplora llena. Brindaba con la tierra.'),
    ('carpintero', 'Francia', 'El carpintero de las cunas',
     (r'Junk/Hammer', 'Lucien hacía cunas. Le encargaron ataúdes y enterró el martillo para decir que no tenía herramientas.'),
     (r'Tools/Toolbox', 'No le creyeron y le trajeron una caja entera. También se la enterró, claro.'),
     'A la tercera vinieron a amenazarle y se dejaron algo olvidado con las prisas. Adivina qué hizo.',
     'La primera cuna que vendió después de la guerra llevaba una pala tallada en la cabecera.'),
    ('paracaidista', 'Francia', 'El que cayó lejos',
     (r'Misc/FairbairnSykesKnifeWoodHandle', 'Thomas cayó a doce kilómetros de donde debía. Cortó las cuerdas con el cuchillo y echó a andar.'),
     (r'Helmets/BrodieMK2', 'Una familia le escondió en el pajar. Enterraron su casco antes del registro, aún caliente.'),
     'El padre de la familia enterró otra cosa esa noche, por si el registro acababa mal.',
     'En el pajar hay una marca en la viga: «T. durmió aquí nueve noches. Roncaba».'),

    ('pastor', 'Balcanes', 'El pastor que contaba mal',
     (r'Junk/TinCan', 'Stipe hacía los cencerros con latas. Cuando perdió una oveja, enterró el suyo y siguió diciendo que tenía cien.'),
     (r'Junk/Horseshoe', 'Su burro cojeaba y no había herrero en dos valles. La herradura vieja quedó por aquí.'),
     'Unos hombres le pidieron paso por el monte y le dejaron un bulto. Stipe contó cien ovejas y ningún bulto.',
     'Cuando murió, los vecinos contaron el rebaño. Eran cien justas. Alguien había puesto la que faltaba.'),
    ('mecanico', 'Balcanes', 'El taller de Dragica',
     (r'Junk/NivaTire', 'Dragica arreglaba coches de los dos bandos. A los maleducados les cambiaba una rueda buena por esta.'),
     (r'Tools/Toolbox', 'Cuando le quisieron quitar el taller, enterró las herramientas. Sin Dragica, aquello no arrancaba.'),
     'Un cliente pagó con algo que ella no había pedido. No lo quiso en el taller ni un día.',
     'El cartel sigue en la carretera: «Se arregla todo, menos la gente».'),
    ('hermanos', 'Balcanes', 'Dos hermanos',
     (r'Helmets/M59JNA', 'Ante y Marko hicieron la mili en el mismo cuartel. Al licenciarse, Ante enterró el casco entre risas.'),
     (r'Junk/SovietBinoculars', 'Años después estaban en lados distintos del valle. Marko enterró sus prismáticos para no reconocer a nadie.'),
     'Un día los dos bajaron al río sin avisar. Uno de ellos traía esto.',
     'La casa del río tiene dos puertas y una sola mesa.'),
    ('novia', 'Balcanes', 'La novia de piedra',
     (r'Jewelry/SilverRing', 'La boda de Mara se aplazó tres veces. A la cuarta, enterró el anillo y dijo que ya la avisarían.'),
     (r'Junk/ModelNiva', 'Su novio le mandaba regalos por carta. El coche diminuto quería decir «voy en camino».'),
     'Llegó a pie y de noche. Antes de llamar a la puerta, se quitó de encima lo que llevaba.',
     'Se casaron con un anillo de latón. El bueno, dijeron, que lo encuentre quien lo busque.'),

    ('radista', 'Afganistán', 'Una voz en la radio',
     (r'Junk/TinCan', 'Serguéi hacía antenas con latas de conserva. La primera no cogió nada y la enterró con honores.'),
     (r'Helmets/SSh60', 'Un viento le tiró el casco colina abajo en mitad de un mensaje. Lo contó por radio y medio valle se rio.'),
     'Una noche contestó alguien que no debía. Hablaron de sus madres. Al irse, dejó esto para él.',
     'Treinta años después, un radioaficionado de Kazán recibió una llamada: «¿Encontraste el casco?».'),
    ('zarmina', 'Afganistán', 'La casa de Zarmina',
     (r'Junk/Horseshoe', 'Zarmina heredó una herradura de la suerte y un consejo: entierra la suerte antes de que te la pidan.'),
     (r'Junk/Lock', 'Cerró la casa y se llevó la llave. El candado lo enterró al lado del camino, para acordarse del sitio.'),
     'Al volver encontró la casa en pie y, dentro, algo que no era suyo. Lo sacó al campo.',
     'La llave pasó a su nieta. Abre una casa que tiene puerta nueva y la misma higuera.'),
    ('enfermero', 'Afganistán', 'El enfermero de los dos lados',
     (r'Tools/Toolbox', 'Nikolái curaba a quien sangrara. Escondía las vendas en una caja de herramientas para que no se las quitaran.'),
     (r'Helmets/SSh68', 'Le quitaron el puesto por desobedecer. Enterró el casco él mismo, con honores y mucha guasa.'),
     'Un padre le trajo a su hijo en brazos y dejó en la puerta lo que tenía para pagar. Nikolái no lo quiso.',
     'El hijo es médico. En su consulta no se pregunta de dónde vienes, solo dónde te duele.'),
    ('teteria', 'Afganistán', 'La tetería del cruce',
     (r'Receivers/(Fancy)?Hookah', 'En la tetería de Karim se fumaba en paz. Cuando cerraron el cruce, enterró la mejor pipa.'),
     (r'Junk/Hammer', 'Clavó las ventanas y enterró el martillo, para que el que quisiera abrirlas tuviera que pensárselo.'),
     'Los clientes dejaban las armas en la puerta. Una nunca la recogió nadie.',
     'El cruce se abrió y Karim también. El té sigue siendo gratis para los que vuelven.'),
    ('bisabuelo', 'Afganistán', 'El fusil del bisabuelo',
     (r'Receivers/Jezail', 'En la familia de Daud pasaban un jezail de padres a hijos. Su bisabuelo decía que nunca había fallado.'),
     (r'Receivers/BrownBess', 'Su abuela contaba otra cosa: falló, y el inglés también. Dejaron los dos fusiles y se fueron a comer.'),
     'Daud siguió la costumbre: cuando le tocó a él, enterró lo suyo y se fue a comer.',
     'En esa casa no hay armas en la pared. Hay tres marcos vacíos, y todos saben qué iba en cada uno.'),

    ('cajon', None, 'El cajón de fruta',
     (r'Junk/FruitCrate', 'Alguien pintó una flecha en un cajón de fruta y lo enterró. Señala justo hacia abajo.'),
     (r'Junk/Lock', 'Dentro del cajón había una nota: «Si has cavado hasta aquí, busca el candado. La llave no existe».'),
     'La nota seguía por detrás: «Lo bueno está donde nadie miraría, porque ya estás mirando demasiado».',
     'Nunca se supo quién lo escribió. La letra se parece un poco a la tuya.'),
    ('pala', None, 'El hombre de la pala',
     (r'Tools/Shovels/ShovelFlat', 'Antes que tú hubo otro que excavaba aquí. Dejó una pala clavada y se marchó silbando.'),
     (r'Junk/TinCan', 'Dejaba una lata en cada sitio donde no había encontrado nada. Le quedaron pocas.'),
     'En su última visita no cavó para sacar, sino para dejar algo al siguiente.',
     'El siguiente eres tú. Cuando te canses, ya sabes lo que toca.'),
]


def build(universe, done=()):
    """Para el juego: cada historia con las rutas de sus objetos en la versión actual."""
    def find(pattern):
        return [i['path'].split(' ', 1)[-1] for i in universe['items'] if re.fullmatch(pattern, i['asset'])]
    return [{'id': i, **({'region': region} if region else {}), 'titulo': title, 'caps': [[find(p), text] for p, text in (a, b)] + [[[], last]], 'fin': end}
            for i, region, title, a, b, last, end in STORIES if i not in done]


def finished(visits):
    """Las que ya se terminaron en cualquiera de los ordenadores: no vuelven a salir."""
    return sorted({v['exp'][0] for v in visits if v.get('exp') and v['exp'][1] == 3})


def web(visits):
    """Solo lo ya descubierto: los capítulos por encontrar no se publican."""
    found = {}
    for v in sorted(visits, key=lambda v: v['id']):
        if v.get('exp'):
            found.setdefault(v['exp'][0], {}).setdefault(v['exp'][1], (v['id'], v['map'], v['exp'][2]))
    out = []
    for i, region, title, a, b, last, end in STORIES:
        if i in found:
            caps = [{'n': n, 'text': (a[1], b[1], last)[n - 1], 'visit': x[0], 'map': x[1], 'piece': x[2]} for n, x in sorted(found[i].items())]
            out.append({'title': title, 'chapters': caps, 'end': end if 3 in found[i] else None})
    return {'done': sum(bool(x['end']) for x in out), 'total': len(STORIES), 'stories': sorted(out, key=lambda x: -x['chapters'][-1]['visit'])}


if __name__ == '__main__':
    g = build(json.loads((DATA / 'universe.json').read_text(encoding='utf-8')))
    assert len({s[0] for s in STORIES}) == len({s[2] for s in STORIES}) == len(STORIES)
    texts = [t for s in STORIES for t in (s[3][1], s[4][1], s[5], s[6])]
    assert len(set(texts)) == len(texts) and max(map(len, texts)) <= 135, [t for t in texts if len(t) > 135]
    dear = {'Junk/RedBottle', 'Junk/VodkaBottleSmall', 'Junk/Mallet', 'Junk/BearSkull', 'Misc/SovietTQ', 'Misc/Hats/Panamka', 'Misc/Cello', 'Jewelry/DiamondRing', 'Junk/MammothSkull', 'Junk/MammothTusk', 'Jewelry/AfghanGoldBracelet'}
    assert not any(re.fullmatch(p, x) for s in STORIES for p, _ in s[3:5] for x in dear), 'objeto sin metal (el detector no lo oye) o que vale más de 600 €'
    assert {s[1] for s in STORIES} == set(COUNTRY.values()) | {None}
    empty = [(s['id'], n) for s in g for n in (0, 1) if not s['caps'][n][0]]
    assert not empty, f'objetos que ya no existen en el juego: {empty}'
    v = [{'id': 9, 'map': 'Pine', 'exp': ['violin', 3, 'SSh-36']}, {'id': 5, 'map': 'Birch', 'exp': ['violin', 1, 'Violin']}, {'id': 7, 'map': 'Pine', 'exp': ['oso', 1, 'Bear']}]
    w = web(v)
    assert w['done'] == 1 and [len(s['chapters']) for s in w['stories']] == [2, 1] and w['stories'][1]['end'] is None
    assert finished(v) == ['violin'] and 'violin' not in {s['id'] for s in build({'items': []}, finished(v))}
    print(len(g), 'historias ·', {r: sum(s.get('region') == r for s in g) for r in {s.get('region') for s in g}})

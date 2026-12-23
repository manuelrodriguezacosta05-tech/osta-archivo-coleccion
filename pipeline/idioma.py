"""Nombres del juego en español: exactos para lo que no sigue regla y por reglas para piezas, armas, munición, cascos y gorras.

Los modelos (M91/30, PPSh-41…) no se tocan. Dentro del actualizador todo sigue en inglés, que es como se cruzan los datos;
se traduce al salir: el CSV y la guía del mod con `traducir`, y la web con la tabla `nombres` de data.json.
Se comprueba solo:  python -X utf8 pipeline/idioma.py
"""
import collections
import json
import re

from config import DATA
from placas import KINDS, WORDS

MAPAS = {'Pine': 'Pinar', 'Birch': 'Abedular', 'Aspen': 'Alameda', 'Ardennes': 'Ardenas'}


def table(text):
    return dict(map(str.strip, line.split(' = ')) for line in text.strip().splitlines())


EXACT = table("""
Big Water = Agua grande
Black Truffle = Trufa negra
White Truffle = Trufa blanca
Bread = Pan
Buckwheat porridge = Gachas de alforfón
Camembert Wheel = Camembert entero
Gouda Wheel = Gouda entero
Chanterelle = Rebozuelo
Porcini = Boletus
Giant Puffball = Pedo de lobo gigante
Chicken leg = Muslo de pollo
Cola Bottle = Botella de cola
Cola Can = Lata de cola
Gingerbread = Pan de jengibre
Kefir = Kéfir
Lemonade = Limonada
Meatball soup = Sopa de albóndigas
Milk = Leche
Mineral Water = Agua mineral
Pilaf = Arroz pilaf
Prawns = Gambas
Pumpkin = Calabaza
Sandwich = Sándwich
T-bone steak = Chuletón
Water = Agua
Watermelon = Sandía
AK Book = Libro del AK
AK Magazine Book = Libro de cargadores de AK
AR15 Book = Libro del AR15
Adrian Book = Libro del casco Adrian
Altyn Book = Libro del Altyn
Balkan Book = Libro de los Balcanes
Blades Book = Libro de armas blancas
Helmet book = Libro de cascos
SVT Book = Libro del SVT
Display Case = Vitrina
PSH-77 Box = Caja del PSH-77
Shipping Box = Caja de envío
Gun Rack = Armero
Green Gun Wall = Panel verde para armas
AKMS Poster = Cartel del AKMS
Type 3 AK Poster = Cartel del AK Type 3
Afghan Land Poster = Cartel afgano de la tierra
Afghan Soviet Peace Poster = Cartel de la paz afgano-soviética
Afghan Soviet Revolution Poster = Cartel de la revolución afgano-soviética
Estonian Legion Poster = Cartel de la Legión Estonia
Forward Poster = Cartel «Adelante»
Got The Guts Poster = Cartel «¿Tienes agallas?»
Gring These Heels Poster = Cartel «Aplasta estos tacones»
Grow Calmly Poster = Cartel «Crece tranquilo»
I Want You Poster = Cartel «Te quiero a ti»
In Peace We Serve Poster = Cartel «Servimos en la paz»
Save Your Cans Poster = Cartel «Guarda tus latas»
Second Patriotic War Poster = Cartel de la Segunda Guerra Patria
Soviet Aggression Poster = Cartel de la agresión soviética
Soviet Freedom Poster = Cartel soviético de la libertad
Soviet Poster = Cartel soviético
Soviet You Poster = Cartel soviético «Tú»
Vennad Rahvavakke Poster = Cartel «Vennad Rahvaväkke»
Classical Ruins Painting = Cuadro de ruinas clásicas
Composition One Painting = Cuadro «Composición n.º 1»
Irises Painting = Cuadro de lirios
Orchard With Cypresses Painting = Cuadro del huerto con cipreses
Palace Painting = Cuadro del palacio
Saint Bavo Painting = Cuadro de San Bavón
Still Life Painting = Cuadro de naturaleza muerta
Two Watermills Painting = Cuadro de los dos molinos de agua
Vase Of Flowers Painting = Cuadro del jarrón de flores
0.15ct Diamond Ring = Anillo con diamante de 0,15 quilates
0.30ct Diamond Ring = Anillo con diamante de 0,30 quilates
Gold Bar = Lingote de oro
Silver Bar = Lingote de plata
Gold Bracelet = Pulsera de oro
Gold Ring = Anillo de oro
Silver Ring = Anillo de plata
Kievan Grivna = Grivna de Kiev
Binoculars = Prismáticos
Bottle = Botella
Bowie Knife = Cuchillo Bowie
Box of Books = Caja de libros
Brown Bear Jawbone = Mandíbula de oso pardo
Brown Bear Skull = Cráneo de oso pardo
CCTV Camera = Cámara de vigilancia
Carved Pumpkin = Calabaza tallada
Computer Mouse = Ratón de ordenador
Deer Skull = Cráneo de ciervo
Dumbbell = Mancuerna
F1 Grenade = Granada F1
Fruit Crate = Caja de fruta
Fuel Canister = Bidón de combustible
GAZ Tire = Neumático de GAZ
Niva Tire = Neumático de Niva
Volga Tire = Neumático de Volga
Green Candle = Vela verde
Red Candle = Vela roja
Round Christmas Candle = Vela redonda de Navidad
Hammer = Martillo
Horseshoe = Herradura
Human Jawbone = Mandíbula humana
Human Skull = Cráneo humano
Keyboard = Teclado
Koala Plushie = Koala de peluche
MP2 Monocular = Monocular MP2
Mammoth Skull = Cráneo de mamut
Mammoth Tusk = Colmillo de mamut
Metal Tray = Bandeja metálica
Model GAZ = Maqueta de GAZ
Model Niva = Maqueta de Niva
Model Tu-134 = Maqueta de Tu-134
Model UAZ-469 = Maqueta de UAZ-469
Model Volga = Maqueta de Volga
Old Phone = Teléfono antiguo
Padlock = Candado
Paper towel = Papel de cocina
Toilet paper = Papel higiénico
Saw Blade = Hoja de sierra
Scissor Jack = Gato de tijera
Sheep Skull = Cráneo de oveja
Sickle = Hoz
Small Christmas Tree = Arbolito de Navidad
White Small Christmas Tree = Arbolito de Navidad blanco
Soft Elf Decoration Green = Duende de tela verde
Soft Elf Decoration Purple = Duende de tela morado
Soft Elf Decoration Red = Duende de tela rojo
Steering Wheel = Volante
Tall Red Vase = Jarrón rojo alto
Tin Can = Lata
UAZ-469 Mirror = Retrovisor de UAZ-469
UAZ-469 Seat = Asiento de UAZ-469
White Pot = Maceta blanca
1917 Trench Knife = Cuchillo de trinchera 1917
1918 Trench Knife = Cuchillo de trinchera 1918
Mle 1886 Bayonet Trench Knife = Cuchillo de trinchera de bayoneta Mle 1886
1930 German Gas Mask Canister = Bote de máscara antigás alemana 1930
1938 German Gas Mask Canister = Bote de máscara antigás alemana 1938
25-Year Faithful Service Cross = Cruz por 25 años de servicio leal
40-Year Faithful Service Cross = Cruz por 40 años de servicio leal
50-Year Faithful Service Cross = Cruz por 50 años de servicio leal
4-cell AK74 Magazine Pouch = Portacargadores de AK74 (4 huecos)
Naval Infantry 4-cell AK74 Magazine Pouch = Portacargadores de AK74 de infantería naval (4 huecos)
American Campaign Medal = Medalla de la Campaña Americana
Anshluss Medal = Medalla del Anschluss
Capture of Berlin Medal = Medalla por la toma de Berlín
Defence of Leningrad Medal = Medalla por la defensa de Leningrado
Defence of Moscow Medal = Medalla por la defensa de Moscú
German War Merit Medal = Medalla alemana del Mérito de Guerra
Partisan of the Patriotic War Medal 1st Class = Medalla al Partisano de la Guerra Patria de 1.ª clase
Partisan of the Patriotic War Medal 2nd Class = Medalla al Partisano de la Guerra Patria de 2.ª clase
Soviet For Courage Medal = Medalla soviética al Valor
Veteran of the Armed Forces of the USSR Medal = Medalla al Veterano de las Fuerzas Armadas de la URSS
Victory Over Germany Medal = Medalla por la victoria sobre Alemania
WW2 Victory Medal = Medalla de la Victoria de la Segunda Guerra Mundial
Grand Cross of the Iron Cross 1914 = Gran Cruz de la Cruz de Hierro 1914
Iron Cross 2nd Class = Cruz de Hierro de 2.ª clase
Knight's Cross of the Iron Cross = Cruz de Caballero de la Cruz de Hierro
WW1 Iron Cross = Cruz de Hierro de la Primera Guerra Mundial
WW1 Iron Cross 2nd Class = Cruz de Hierro de 2.ª clase de la Primera Guerra Mundial
WW1 Iron Cross 2nd Class Non-Combatant = Cruz de Hierro de 2.ª clase para no combatientes de la Primera Guerra Mundial
WW2 Iron Cross = Cruz de Hierro de la Segunda Guerra Mundial
War Merit Cross 1st Class = Cruz del Mérito de Guerra de 1.ª clase
War Merit Cross 2nd Class = Cruz del Mérito de Guerra de 2.ª clase
War Merit Cross Swordless 1st Class = Cruz del Mérito de Guerra de 1.ª clase sin espadas
War Merit Cross Swordless 2nd Class = Cruz del Mérito de Guerra de 2.ª clase sin espadas
War Merit Golden Knight's Cross = Cruz de Caballero de Oro del Mérito de Guerra
War Merit Golden Knight's Cross Swordless = Cruz de Caballero de Oro del Mérito de Guerra sin espadas
War Merit Knight's Cross = Cruz de Caballero del Mérito de Guerra
War Merit Knight's Cross Swordless = Cruz de Caballero del Mérito de Guerra sin espadas
Baltic Fleet Sailor Cap = Gorra de marinero de la Flota del Báltico
Black Sea Fleet Sailor Cap = Gorra de marinero de la Flota del Mar Negro
Pacific Fleet Sailor Cap = Gorra de marinero de la Flota del Pacífico
Naval Fleet Sailor Cap = Gorra de marinero de la Flota
Frunze Naval School Sailor Cap = Gorra de marinero de la Escuela Naval Frunze
Nakhimov School Sailor Cap = Gorra de marinero de la Escuela Najímov
Naval Engineering School Sailor Cap = Gorra de marinero de la Escuela de Ingeniería Naval
Naval School Sailor Cap = Gorra de marinero de la Escuela Naval
Heer General's Cap = Gorra de general del Heer
Heer NCO Cap = Gorra de suboficial del Heer
Heer Officer Cap = Gorra de oficial del Heer
Luftwaffe NCO Cap = Gorra de suboficial de la Luftwaffe
Luftwaffe Officer Cap = Gorra de oficial de la Luftwaffe
Automotive Obr.47 Cap = Gorra Obr.47 de tropas de automoción
Borderguard Obr.55 Cap = Gorra Obr.55 de guardafronteras
Cadet Obr.46 Cap = Gorra Obr.46 de cadete
Cavalry Obr.35 Cap = Gorra Obr.35 de caballería
Rifles Obr.35 Cap = Gorra Obr.35 de fusileros
Navy Obr.54 Cap = Gorra Obr.54 de la Marina
MVD Obr.35 Cap = Gorra Obr.35 del MVD
MVD Obr.55 Cap = Gorra Obr.55 del MVD
MVD Obr.69 Cap = Gorra Obr.69 del MVD
Obr.88 Berezka Cap = Gorra Obr.88 Berezka
Obr.88 Butan Cap = Gorra Obr.88 Butan
Obr.88 Khaki Cap = Gorra Obr.88 caqui
Obr.88 VSR-93 Cap = Gorra Obr.88 VSR-93
Sfera Berezka Cover = Funda Berezka para Sfera
Sfera Khaki Cover = Funda caqui para Sfera
Sfera VSR-93 Cover = Funda VSR-93 para Sfera
Death Cap = Oronja verde
Destroying Angel = Oronja blanca
Fly Agaric = Matamoscas
Figwort = Escrofularia
Herb Paris = Uva de raposa
Lavender = Lavanda
Peony = Peonía
Cello = Violonchelo
Violin = Violín
Deutsches Jungvolk knife = Cuchillo del Deutsches Jungvolk
Hitler Youth knife = Cuchillo de las Juventudes Hitlerianas
Flieger Kappmesser knife = Navaja de aviador Kappmesser
Dragoon Saber mod. 1881/1909 = Sable de dragón mod. 1881/1909
Dragoon Saber mod. 1881/1909 Award = Sable de dragón mod. 1881/1909 de recompensa
Heer Dining Plate = Plato de comedor del Heer
Lebed Knife = Cuchillo Lebed
M1916 Knife = Cuchillo M1916
M1910 Canteen = Cantimplora M1910
M1942 Canteen = Cantimplora M1942
Metal Handle Fairbairn Sykes Knife = Cuchillo Fairbairn-Sykes con mango de metal
Wood Handle Fairbairn Sykes Knife = Cuchillo Fairbairn-Sykes con mango de madera
NPEA Dagger = Daga NPEA
SA Dagger = Daga SA
SS Dagger = Daga SS
SA Dagger Scabbard = Vaina de daga SA
SS Dagger Scabbard = Vaina de daga SS
NSKK Marine Dagger = Daga NSKK Marine
NSKK Marine Dagger Scabbard = Vaina de daga NSKK Marine
NSFK flyer's knife = Cuchillo de aviador NSFK
NSFK Knife Scabbard = Vaina de cuchillo NSFK
RAD Enlisted Man's Hewer = Machete de tropa del RAD
Soviet Early Esmarch = Torniquete soviético temprano
Soviet Esmarch = Torniquete soviético
Trench Club = Garrote de trinchera
Trench Mace = Maza de trinchera
Tutorial paper = Hoja del tutorial
Viking Sword = Espada vikinga
Box Tool = Embalador
Flashlight = Linterna
Pocket Flashlight = Linterna de bolsillo
Linseed Oil = Aceite de linaza
Penetrating Oil = Aceite penetrante
Rust Activator = Activador de óxido
Shovel = Pala
WW1 German Shovel = Pala alemana de la Primera Guerra Mundial
WW2 German Shovel = Pala alemana de la Segunda Guerra Mundial
All Items Teleporter = Teletransportador de objetos
Collision Disabler = Quitacolisiones
Durability Checker = Medidor de estado
1kg German Satchel Charge = Carga de demolición alemana de 1 kg
British Mark II Naval Mine = Mina naval británica Mark II
Bundled M24 Grenade = Granada M24 agrupada
Ceramic F1 = F1 de cerámica
Soviet F1 = F1 soviética
F1 Training Grenade = Granada F1 de instrucción
French F1 Grenade = Granada F1 francesa
Russian M1914 Grenade = Granada rusa M1914
Yellow MK2 Grenade = Granada MK2 amarilla
M84 Stun Grenade = Granada aturdidora M84
Zeitzunder Grenade = Granada Zeitzünder
Kar98K Rifle Grenade = Granada de fusil Kar98K
M9A1 Rifle Grenade = Granada de fusil M9A1
No.68 Anti-Tank Rifle Grenade = Granada de fusil anticarro No.68
Panzerfaust 30 grenade = Granada de Panzerfaust 30
Panzerfaust 30 Klein grenade = Granada de Panzerfaust 30 Klein
M04 Smoke = Humo M04
12.5kg PUW Bomb = Bomba PUW de 12,5 kg
132mm Katyusha = Cohete Katiusha de 132 mm
Nebelwerfer Rocket = Cohete de Nebelwerfer
M7A1 Practice Rocket = Cohete de prácticas M7A1
Koveshnikov Fuze F1 = F1 con espoleta Koveshnikov
7,7cm Mustard Gas Shell = Proyectil de gas mostaza de 7,7 cm
7,7cm 1896 Shrapnel Shell = Proyectil de metralla 1896 de 7,7 cm
105mm HE Howitzer Shell = Proyectil explosivo de obús de 105 mm
105mm Howitzer Casing = Vaina de obús de 105 mm
51mm Training Round = Granada de instrucción de 51 mm
25x218 SR Training Round = Cartucho de instrucción 25x218 SR
84mm HE = Explosivo de 84 mm
Soviet 12 Gauge Box = Caja soviética del calibre 12
Czech 7.62x39 SV43 Tracer Box = Caja checa de 7.62x39 SV43 trazadora
German 7.62x51 Box = Caja alemana de 7.62x51
Romanian 7.62x39mm Can = Lata rumana de 7.62x39mm
Russian Maxim Ammo Box = Caja de munición rusa de Maxim
Soviet Maxim Ammo Box = Caja de munición soviética de Maxim
MG-42 Ammo Can Gray = Lata de munición de MG-42 gris
MG-42 Ammo Can Green = Lata de munición de MG-42 verde
MG-42 Ammo Can Medical = Lata de munición de MG-42 sanitaria
MG-42 Ammo Can Yellowish = Lata de munición de MG-42 amarillenta
7.62x54mmR Target Ammo Box = Caja de munición de tiro 7.62x54mmR
7.62x54mmR Target Ammo Can = Lata de munición de tiro 7.62x54mmR
1st Type M38 Luftschutzhelm = M38 Luftschutzhelm de primer tipo
3rd Type M38 Luftschutzhelm = M38 Luftschutzhelm de tercer tipo
Blue Division M35 = M35 de la División Azul
Brodie Mark I = Brodie Mark I
Estonian Issued Brodie Mark I = Brodie Mark I del ejército estonio
Croatian Polizei M35 = M35 Polizei croata
Croatian SS M35 = M35 SS croata
Early Black SS M35 = M35 SS negro temprano
Erel Vulkanfiber Helmet = Casco Erel de fibra vulcanizada
Estonian Legion M35 = M35 de la Legión Estonia
Felt M1895 Pickelhaube = Pickelhaube M1895 de fieltro
Felt Pioneer Pickelhaube = Pickelhaube de zapadores de fieltro
Pioneer Pickelhaube = Pickelhaube de zapadores
M1891 Pickelhaube = Pickelhaube M1891
M1915 Pickelhaube = Pickelhaube M1915
French Volunteer M40 = M40 de voluntario francés
M1 Helmet = Casco M1
M1 Helmet 3rd Infantry = Casco M1 de la 3.ª de Infantería
M1 Helmet 45th Decals = Casco M1 con emblema de la 45.ª
M3 Helmet = Casco M3
Neumann Co Helmet = Casco Neumann Co
M18 Earcut = M18 con recorte para las orejas
Naval Infantry Decal SSh-40 = SSh-40 con emblema de infantería naval
Russian Imperial Adrian = Adrian ruso imperial
SHMP GP-5 Mask = Máscara SHMP GP-5
Shm62 GP-5 Mask = Máscara Shm62 GP-5
ShM-66MU PMG-2/GP-5M Mask = Máscara ShM-66MU PMG-2/GP-5M
Black ShM-66MU PMG-2/GP-5M Mask = Máscara ShM-66MU PMG-2/GP-5M negra
SSh-39 Luftschutz Banded = SSh-39 Luftschutz con franja
SSh-40 Firefighter = SSh-40 de bombero
SSh-60 Military Police = SSh-60 de la policía militar
Serbian Army M59 = M59 del ejército serbio
Serbian Navy M59 = M59 de la marina serbia
Serbian Police M59 = M59 de la policía serbia
Star M59 = M59 con estrella
Gilded French M15 Adrian = M15 Adrian francés dorado
Khaki Painted French M15 Adrian = M15 Adrian francés pintado de caqui
Snow Camo French M15 Adrian = M15 Adrian francés de camuflaje de nieve
.50 BMG M1 Incendiary = .50 BMG M1 incendiaria
Stirnpanzer = Placa frontal Stirnpanzer
US Civil Defense M1917 = M1917 de la defensa civil de EE. UU.
Soviet TIG PSH-77 = TIG PSH-77 soviético
Blunderbuss = Trabuco
Brown Bess = Brown Bess
RGD-2 Grenade Box = Caja de granadas RDG-2
6B47 Desert = 6B47 desértico
Brown Bess Carbine = Carabina Brown Bess
De Lisle carbine = Carabina De Lisle
Ferguson Rifle = Fusil Ferguson
Flintlock Pistol = Pistola de chispa
Kentucky RIfle = Rifle Kentucky
Makeshift Pistol = Pistola casera
Nock Gun = Fusil Nock
Ottoman Hookah = Cachimba otomana
Persian Hookah = Cachimba persa
Khyber Pass Custom PPSh-41 = PPSh-41 artesanal del Khyber
M91/30 Hex Receiver = M91/30 de cajón hexagonal
AKMSN with PBS-1 = AKMSN con PBS-1
Shotgun Conversion Berdan No.2 = Berdan No.2 convertido en escopeta
Prototype Suppressed PPD-40 = PPD-40 con silenciador (prototipo)
Prototype Suppressed PPSh-41 = PPSh-41 con silenciador (prototipo)
RSAF Suppressed M1 Thompson = M1 Thompson de la RSAF con silenciador
M1895 Early Suppressed = M1895 con silenciador temprano
Sako Hunting Mosin = Mosin Sako de caza
Leningrad PPD40 = PPD-40 de Leningrado
Berdan No.2 Cavalry = Berdan No.2 de caballería
M1891 Dragoon = M1891 de dragones
RPG-7D Rear Assembly = Tramo trasero de RPG-7D
SMLE Stock Front Assembly = Parte delantera de culata SMLE
Fedorov Shroud = Camisa de cañón Fedorov
M1D Garand Flashhider = Apagallamas M1D Garand
Vitrina Grenade Launcher = Lanzagranadas Vitrina
East German PSO-1 = PSO-1 de Alemania Oriental
SOPMOD Stock BLK = Culata SOPMOD negra
AR-15 Carryhandle = Asa de transporte AR-15
BAR Carryhandle = Asa de transporte BAR
PTRS-41 Carryhandle = Asa de transporte PTRS-41
PB Grip = Cachas PB
Mosin Sling Swivel Magazine = Cargador Mosin con anilla para correa
Chinese PGO-7 scope = Visor PGO-7 chino
6B6-2 Maska Style Visor = Visera 6B6-2 tipo Maska
GP-25 = GP-25
AK-100 series stock = Culata de la serie AK-100
Sidestamp steel AK magazine = Cargador AK de acero con marca lateral
Romanian Reverse Dong Handguard = Guardamanos Dong invertido rumano
Berdan No.2 Carbine Stock = Culata de carabina Berdan No.2
M1907 Mosin Carbine Stock = Culata de carabina Mosin M1907
M1907 Mosin Carbine = Carabina Mosin M1907
Berdan No.2 Carbine = Carabina Berdan No.2
VZ-58 Upper handguard = Guardamanos superior VZ-58
Zastava Underfolding Stock = Culata Zastava plegable por debajo
Thompson Foregrip = Empuñadura delantera Thompson
Chauchat Foregrip = Empuñadura delantera Chauchat
Short M1895 grips = Cachas de M1895 corto
""")
# Objetos de verdad a los que el juego dejó el nombre de su plantilla («Book Parent») o el de aquel del que se copiaron: la bolsa de
# basura se llama «F1 Grenade». Solo cambia cómo se leen en el juego y en la guía.
SIN_NOMBRE = table("""
Books/BritishBook = Libro de armas británicas
Books/FrenchBook = Libro de armas francesas
Books/GerSMGBook = Libro de subfusiles alemanes
Books/GermanSidearmsBook = Libro de pistolas alemanas
Books/GrenadeLauncherBook = Libro de lanzagranadas
Books/HuntingBook = Libro de caza
Books/MauserBook = Libro del Mauser
Books/MosinBook = Libro del Mosin
Books/RussianArmorBook = Libro de chalecos rusos
Books/RussianHelmetsBook = Libro de cascos rusos
Books/SovSMGBook = Libro de subfusiles soviéticos
Books/SovietOpticsBook = Libro de visores soviéticos
Books/SovietSidearmsBook = Libro de pistolas soviéticas
Books/USGearBook = Libro de equipo estadounidense
Books/WW1UXOBook = Libro de munición de la Primera Guerra Mundial
Books/WW2AntiTankBook = Libro anticarro de la Segunda Guerra Mundial
Books/WW2MachinegunBook = Libro de ametralladoras de la Segunda Guerra Mundial
Books/WW2UXOBook = Libro de munición de la Segunda Guerra Mundial
Books/WWDecorationsBook = Libro de condecoraciones de las guerras mundiales
Crates/CzechAmmoCrate = Caja de munición checa
Crates/GreenRegularCrate = Caja verde
Crates/LargeCrate = Caja grande
Crates/LargeUnpaintedCrate = Caja grande sin pintar
Crates/RomanianCrate = Caja rumana
EmptyMilkBottle = Botella de leche vacía
EmptyTastyJar = Tarro vacío
Furniture/PinkSTGPictureFrame = Cuadro del STG rosa
Furniture/SmallYellowGunWall = Panel amarillo pequeño para armas
Furniture/YellowGunWall = Panel amarillo para armas
Junk/Axe = Hacha
Junk/LargeSawblade = Disco de sierra
Junk/Mallet = Mazo
MetalHouseShelf = Estante metálico
SingleCubeShelf = Estante de cubo
SingleCubeShelfBlack = Estante de cubo negro
SingleCubeShelfWhite = Estante de cubo blanco
SmallWallShelf = Estante pequeño de pared
TallCubeShelf = Estante de cubos alto
TwistShelf = Estante en zigzag
Tools/BeyondRepairTool = Oxidante sin arreglo
Tools/SuperRustCan = Superóxido
Tools/ModernMetalDetector = Detector de metales moderno
Tools/OrangeMetalDetector = Detector de metales naranja
Tools/Oil40Jug = Garrafa de aceite 40
Tools/PenetratingOilCanLarge = Aceite penetrante grande
Tools/PenetratingOilCanSmall = Aceite penetrante pequeño
Tools/Toolbox = Caja de herramientas
Tools/WoodAgingSolutionCan = Envejecedor de madera
Books/PostWarGermanBook = Libro de armas alemanas de posguerra
Furniture/OrangeGunWall = Panel naranja para armas
Furniture/SmallGreenGunWall = Panel verde pequeño para armas
Misc/TutorialPaper = Hoja del tutorial
Junk/TrashBag = Bolsa de basura
Junk/TatteredBoxOfBooks = Caja vieja de libros
Furniture/WoodSingleGunMount = Soporte de madera para un arma
Food/BoiledSausage = Salchicha cocida
Food/SmokedSausage = Salchicha ahumada
Food/CamembertSlice = Trozo de camembert
Food/GoudaSlice = Trozo de gouda
Food/GingerbreadSnowflake = Copo de nieve de jengibre
Books/GasMaskBook = Libro de máscaras antigás
Books/MilitaryHatsBook = Libro de gorras militares
Books/SovietHelmetBook = Libro de cascos soviéticos
Books/StahlhelmBook = Libro de cascos alemanes
""")
# Nombres que el catálogo exportado no trae, pero que salen en la colección o en las plantillas de montaje.
SUELTOS = table("""
Tutorial paper = Hoja del tutorial
M1A1 Thompson 20rd Magazine = Cargador M1A1 Thompson de 20
M1A1 Thompson 30rd Magazine = Cargador M1A1 Thompson de 30
M1A1 Thompson Stock = Culata M1A1 Thompson
M1A1 Thompson Handguard = Guardamanos M1A1 Thompson
Scabbard = Funda
""")
# Tipos de pieza que las placas no distinguen, delante de los suyos (allí lo que va en singular es «Empuñadura»).
NOUNS = [(r'Dust Cover', 'Tapa del cajón', 'a'), (r'Grips$', 'Cachas', 'a'), (r'Charging Handle', 'Palanca de montar', 'a'), (r'Trigger Guard', 'Guardamonte', 'o'), (r'Heat Shield', 'Protector térmico', 'o'), (r'Gas Tube', 'Tubo de gases', 'o'),
         (r'Cylinder', 'Tambor', 'o'), (r'FCG', 'Conjunto de disparo', 'o'), (r'Red Dot', 'Punto rojo', 'o'), (r'Lower Receiver', 'Armazón', 'o'), (r'Scope', 'Visor', 'o'),
         (r'Pan Magazine', 'Cargador de plato', 'o'), (r'PMAG', 'Cargador PMAG', 'o')]
MORE = [(r'Black Grips', 'con cachas negras'), (r'Estonian', 'estoni{g}'), (r'Obrez', 'recortad{g}'), (r'Dragoon', 'de dragones'), (r'Cavalry', 'de caballería'), (r'Hunting', 'de caza'), (r'Modified', 'modificad{g}'),
        (r'Quad-?Stack', 'cuádruple'), (r'White', 'blanc{g}'), (r'one-piece', 'de una pieza'), (r'two-piece', 'de dos piezas'), (r'Brown', 'marrón'), (r'Dark', 'oscur{g}'), (r'Albino', 'albin{g}'), (r'Subsonic', 'subsónic{g}'),
        (r'Leather', 'de cuero'), (r'Extended', 'alargad{g}'), (r'Reverse', 'inversa'), (r'Simple', 'sencill{g}'), (r'Multirib', 'multinervad{g}'), (r'Egyptian', 'egipci{g}'), (r'Albanian', 'albanés{f}'), (r'Spike', 'de púa'),
        (r'Suppressed', 'con silenciador'), (r'Milled', 'fresad{g}'), (r'Top Handle', 'de palanca superior'), (r'Sniper', 'de francotirador'), (r'series', 'serie'), (r'Style', 'tipo')]
LOOKS = [(r'2-Tone Camo', 'de camuflaje bicolor'), (r'(?:Camo Painted)', 'pintado de camuflaje'), (r'Khaki Painted', 'pintado de caqui'), (r'Mediterranean Camo', 'de camuflaje mediterráneo'), (r'Normandy Camo', 'de camuflaje de Normandía'),
         (r'Sand Camo', 'de camuflaje arena'), (r'Snow Camo', 'de camuflaje de nieve'), (r'Winter Camo', 'de camuflaje invernal'), (r'Navy Black', 'negro de la Marina'), (r'Navy Gray', 'gris de la Marina'),
         (r'Apfelgr[uü]n', 'verde manzana'), (r'Gilded', 'dorado'), (r'Desert', 'desierto'), (r'Khaki', 'caqui'), (r'Olive', 'oliva'), (r'Violet', 'violeta'), (r'Blue', 'azul'), (r'Afghan', 'afgano'), (r'Estonian', 'estonio'), (r'Norwegian', 'noruego'),
         (r'Polish', 'polaco'), (r'French', 'francés')]
AMMO = [(r'Rockets?', 'Cohete'), (r'Mortar Shell', 'Granada de mortero'), (r'Shell', 'Proyectil'), (r'Casing', 'Vaina'), (r'Cartridge', 'Cartucho'), (r'Round', 'Cartucho'), (r'Clip', 'Peine'), (r'(?:Ammo )?Box', 'Caja de munición'),
        (r'(?:Ammo )?Can', 'Lata'), (r'Grenade', 'Granada'), (r'Bomb', 'Bomba')]
FROM = {'German': 'alemán', 'French': 'francés', 'Russian': 'ruso'}
FEM = {'alemán': 'alemana', 'francés': 'francesa', 'ruso': 'rusa'}


def take(name, rx):
    """La palabra pedida y el resto del nombre sin ella; no parte modelos como M4-A1."""
    m = re.search(r'(?<![\w/.-])(?:' + rx + r')(?![\w/-])', name, re.I)
    return m, m and ' '.join((name[:m.start()] + ' ' + name[m.end():]).split())


def words(rest, gender, extra=()):
    said = []
    for rx, out in (*extra, *MORE, *WORDS):
        m, left = take(rest, rx)
        if m and out:
            out = m.expand(out) if '\\' in out else out.replace('albanés{f}', 'albanesa' if gender == 'a' else 'albanés').format(g=gender)
            said.append((m.start(), out))
            rest = left
    # en el orden del juego, con la capacidad al final
    return rest, [x for _, x in sorted(said, key=lambda x: (x[1][:4] == 'de ' + x[1][3:4] and x[1][3:4].isdigit(), x[0]))]


def es(name, asset):
    """Nombre en español. Lo que no se entiende se deja como está en el juego: mejor inglés que inventado."""
    name = ' '.join(name.split())
    kind = asset.split('/')[0]
    if name in EXACT:
        return EXACT[name]
    if name.endswith('Parent') or not name:
        return name
    if kind == 'Parts':
        for rx, noun, g in (*NOUNS, *KINDS):
            m, rest = take(name, rx)
            if not m and noun == 'Tambor':  # «PPD-34 Drum Magazine» y «RPK drum magazine»
                continue
            if m:
                rest, said = words(rest, g)
                noun = noun.split(' (')[0]
                said = [x[:-1] + 'as' if noun == 'Cachas' and x[-1] in 'ao' and ' ' not in x else x for x in said]
                return ' '.join([noun, *([rest] if rest else []), *said])
        return name
    if kind in ('UXO', 'Crates'):
        for rx, noun in AMMO:
            m, rest = take(name, rx)
            if m:
                land = next((k for k in FROM if take(rest, k)[0]), None)
                if land:
                    rest = take(rest, land)[1]
                size = re.fullmatch(r'([\d.,]+) ?(mm|cm)(.*)', rest)
                if size:
                    rest = f"de {size[1].replace('.', ',')} {size[2]}{size[3]}"
                many = re.match(r'(\d+)rnd (.+)', rest)
                if many:
                    rest = f'{many[2]} de {many[1]} cartuchos'
                land = land and (FEM if noun[-1] == 'a' or noun.startswith(('Granada', 'Caja')) else {}).get(FROM[land], FROM[land])
                return ' '.join(filter(None, [noun, land, rest]))
        return name
    if kind in ('Receivers', 'Helmets', 'Armor', 'Misc'):
        m, rest = take(name, 'Filter')
        if m:
            return 'Filtro ' + rest
        if kind == 'Misc':
            return name
        rest, said = words(name, 'o', LOOKS if kind != 'Receivers' else [(r'(?<=Mosin )Carbine|(?<=No.2 )Carbine', 'carabina')])
        return ' '.join([rest, *said])
    return name


def nombres(universe):
    """Inglés -> español de todo lo que cambia. Dos nombres distintos no pueden acabar iguales."""
    out = dict(SUELTOS)
    for i in universe['items']:
        new = es(i['name'], i['asset'])
        if new != i['name']:
            out.setdefault(i['name'], new)
    return out


def rutas(universe):
    """Para el mod: clase del objeto -> nombre en español, solo de lo que cambia."""
    names = nombres(universe)
    return {i['path'].split(' ', 1)[-1]: names[i['name']] for i in universe['items'] if i['name'] in names} | sin_nombre()


def sin_nombre():
    return {f'/Game/Items/{a}.{a.rsplit("/", 1)[-1]}_C': n for a, n in SIN_NOMBRE.items()}


KEYS = {'name', 'title', 'family', 'parts', 'missing', 'correction', 'names', 'piece', 'mounted_names', 'detalle'}
SPLIT = re.compile(r'( · | / |; |, | → |: | \()')


def frase(text, names):
    """Traduce un nombre o una lista de nombres unidos («Culata; Cerrojo», «Arma · Pieza»)."""
    return names.get(text) or ''.join(names.get(x, x) for x in SPLIT.split(text))


def traducir(value, names, key=None):
    if isinstance(value, dict):
        return {k: v if k == 'historical_sources' else traducir(v, names, k) for k, v in value.items()}
    if isinstance(value, list):
        return [traducir(v, names, key) for v in value]
    return frase(value, names) if isinstance(value, str) and key in KEYS else value


if __name__ == '__main__':
    import sys
    u = json.loads((DATA / 'universe.json').read_text(encoding='utf-8'))
    n = nombres(u)
    if 'lista' in sys.argv:
        for i in sorted(u['items'], key=lambda i: i['asset']):
            print(i['asset'].split('/')[0], '|', i['name'], '|', n.get(i['name'], '='))
    raw = {' '.join(i['name'].split()) for i in u['items']}
    final = collections.defaultdict(set)
    for x in raw:
        final[n.get(x, x)].add(x)
    twins = {k: v for k, v in final.items() if len(v) > 1}
    print(len(raw), 'nombres,', len(n), 'traducidos; repetidos:', twins)
    print('exactos que ya no existen:', set(EXACT) - raw, '· fuera del catálogo:', set(SIN_NOMBRE) - {i['asset'] for i in u['items']})
    assert not twins, 'dos objetos distintos acaban con el mismo nombre'
    assert n['PPSh-41 Drum Magazine'] == 'Tambor PPSh-41' and n['M1 Wood Grips Bayonet'] == 'Bayoneta M1 con cachas de madera' and 'SSh-36' not in n
    r = rutas(u)
    assert r['/Game/Items/Junk/TrashBag.TrashBag_C'] == 'Bolsa de basura' and r['/Game/Items/UXO/105mm.105mm_C'] == n['105mm HE Howitzer Shell'] and r['/Game/Items/UXO/F1.F1_C'] == 'F1 soviética'
    assert frase('PPSh-41 Stock; M91/30 Bolt / x', n) == 'Culata PPSh-41; Cerrojo M91/30 / x'

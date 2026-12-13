# -*- coding: utf-8 -*-
# Fichas históricas revisadas a mano. Ejecuta `python scripts/_efemerides_fuente.py`
# para regenerar datos/efemerides.json (o edita el JSON directamente).
import json
from pathlib import Path

RAH = {"nombre": "Real Academia de la Historia, Diccionario Biográfico electrónico", "url": "https://dbe.rae.es"}
BRI = {"nombre": "Encyclopaedia Britannica", "url": "https://www.britannica.com"}
CON = {"nombre": "Congreso de los Diputados, Historia y Constituciones", "url": "https://www.congreso.es"}
BNE = {"nombre": "Biblioteca Nacional de España, Biblioteca Digital Hispánica", "url": "https://www.bne.es"}
NASA = {"nombre": "NASA, History Office", "url": "https://www.nasa.gov"}
ONU = {"nombre": "Naciones Unidas, Historia", "url": "https://www.un.org"}
PRADO = {"nombre": "Museo Naval de Madrid / Armada Española, Historia Naval", "url": "https://armada.defensa.gob.es"}
MON = {"nombre": "Palacio Real de Madrid / Patrimonio Nacional", "url": "https://www.patrimonionacional.es"}
RS = {"nombre": "Royal Society, Archivo y biografías", "url": "https://royalsociety.org"}
NATURE = {"nombre": "Nature, archivo histórico (25 de abril de 1953)", "url": "https://www.nature.com"}
CN = {"nombre": "Nobel Prize, organización Nobel", "url": "https://www.nobelprize.org"}
NAT_ARCH = {"nombre": "The National Archives (Reino Unido)", "url": "https://www.nationalarchives.gov.uk"}
USNA = {"nombre": "U.S. National Archives", "url": "https://www.archives.gov"}
LOC = {"nombre": "Library of Congress", "url": "https://www.loc.gov"}
ESA = {"nombre": "Agencia Espacial Europea, historia del espacio", "url": "https://www.esa.int"}
ARCH_COL = {"nombre": "Archivo General de Indias, Patrimonio documental", "url": "https://www.cultura.gob.es/cultura/areas/archivos/mc/archivos/agi/portada.html"}
BNF = {"nombre": "Bibliothèque nationale de France, Gallica", "url": "https://gallica.bnf.fr"}
MAN = {"nombre": "Fundación Nelson Mandela", "url": "https://www.nelsonmandela.org"}
CIA = {"nombre": "Instituto Cervantes / Centro Virtual", "url": "https://cvc.cervantes.es"}
RTVE = {"nombre": "RTVE Archivo, hemeroteca audiovisual", "url": "https://www.rtve.es/archivo/"}
COI = {"nombre": "Comité Olímpico Internacional, Olympedia / Olympics.com", "url": "https://olympics.com"}

E = []


def a(fecha, ambito, anio, titulo, lugar, contexto, relato, importancia, fuente, wiki=None):
    d = {"fecha": fecha, "ambito": ambito, "anio": anio, "titulo": titulo, "lugar": lugar,
         "contexto": contexto, "relato": relato, "importancia": importancia, "fuente": fuente}
    if wiki:
        d["wiki"] = wiki
    E.append(d)


# ------------------------------------------------------------- ESPAÑA
a("01-02", "espana", 1492, "Los Reyes Católicos toman Granada", "Granada, reino nazarí",
  "Desde 1482, Castilla y Aragón libraban una guerra de desgaste contra el último reino musulmán de la península. Tras un largo asedio, Boabdil (Muhammad XII) negoció la rendición en las Capitulaciones firmadas a finales de 1491.",
  "El 2 de enero de 1492 se hizo efectiva la entrega: la cruz y los pendones de Castilla y de Santiago se alzaron en la torre de la Vela de la Alhambra. Las capitulaciones respetaban, en teoría, la religión, las leyes y los bienes de los habitantes musulmanes, aunque esas garantías duraron pocos años.",
  "Terminaba la presencia política de al-Ándalus, iniciada en 711. El mismo año llegarían el decreto de expulsión de los judíos no conversos (marzo) y el primer viaje de Colón: 1492 fijó el rumbo de la monarquía hispánica.",
  BNE, "Guerra de Granada")
a("01-16", "espana", 1556, "Carlos I abdica la Corona de España en su hijo Felipe", "Bruselas",
  "Carlos de Gante, rey de Castilla y Aragón desde 1516 y emperador desde 1519, gobernaba territorios dispersos por Europa y América y llevaba años agotado por las guerras, las deudas y la gota.",
  "Tras ceder los Países Bajos a Felipe en octubre de 1555, el 16 de enero de 1556 renunció en Bruselas a las coronas de Castilla y Aragón con sus dominios. La corona imperial pasó a su hermano Fernando. Carlos se retiró al monasterio extremeño de Yuste, donde murió el 21 de septiembre de 1558.",
  "Con Felipe II la monarquía hispánica se separó de la herencia imperial alemana y fijó su centro en Castilla. Es el inicio del reinado que vio Lepanto, la incorporación de Portugal y el apogeo (y las tensiones fiscales) del Siglo de Oro.",
  RAH, "Carlos I de España")
a("02-23", "espana", 1981, "El intento de golpe de Estado del 23-F", "Madrid y Valencia",
  "Seis años después de la muerte de Franco, la democracia española atravesaba una crisis política (dimisión de Adolfo Suárez), el terrorismo golpeaba con dureza y sectores militares desconfiaban del nuevo sistema.",
  "Hacia las 18:20 horas, el teniente coronel de la Guardia Civil Antonio Tejero entró en el Congreso con guardias armados durante la votación de investidura de Leopoldo Calvo-Sotelo. En Valencia, el capitán general Jaime Milans del Bosch sacó los tanques a la calle. A la 1:14 de la madrugada, el rey Juan Carlos I apareció en televisión, uniformado, para ordenar el respeto a la Constitución. Tejero se rindió al mediodía del 24.",
  "El fracaso del golpe reforzó la democracia y consolidó el papel constitucional de la Corona. Los principales responsables fueron juzgados por la jurisdicción militar y condenados.",
  CON, "Intento de golpe de Estado en España de 1981")
a("03-19", "espana", 1812, "Se promulga la Constitución de Cádiz", "Cádiz",
  "Con el rey Fernando VII cautivo en Francia y gran parte del país ocupado por las tropas de Napoleón, las Cortes Generales y Extraordinarias se reunieron en Cádiz, la ciudad que resistía el asedio, con diputados de España, América y Filipinas.",
  "El 19 de marzo de 1812, día de San José, se proclamó solemnemente la Constitución, de 384 artículos, conocida popularmente como «la Pepa». Establecía que la soberanía reside en la Nación, la división de poderes, la monarquía moderada, una amplia libertad de imprenta y un sufragio indirecto muy extenso para la época.",
  "Fue la primera constitución liberal de España y un modelo para constituciones de Europa y América Latina. Fernando VII la derogó en mayo de 1814, pero su ejemplo reapareció en 1820 y marcó el siglo XIX.",
  CON, "Constitución española de 1812")
a("05-02", "espana", 1808, "El levantamiento del Dos de Mayo", "Madrid",
  "Las tropas francesas ocupaban España desde 1807 con el pretexto de atacar Portugal. En marzo de 1808 abdicaron Carlos IV y Fernando VII en Bayona, y Murat, al mando en Madrid, se disponía a trasladar a los últimos miembros de la familia real a Francia.",
  "La mañana del 2 de mayo, la salida de los infantes desde el Palacio Real desató un motín popular que se extendió por Madrid. La represión de la caballería francesa fue brutal. En el parque de artillería de Monteleón, los capitanes Luis Daoíz y Pedro Velarde resistieron junto a vecinos y soldados hasta caer. Al día siguiente hubo fusilamientos masivos, inmortalizados por Goya.",
  "Fue el detonante de la Guerra de la Independencia (1808-1814). La falta de un poder legítimo impulsó la formación de juntas, el nacimiento de la política moderna española y, más tarde, las Cortes de Cádiz.",
  BNE, "Levantamiento del Dos de Mayo")
a("05-20", "espana", 1506, "Muere Cristóbal Colón en Valladolid", "Valladolid, Corona de Castilla",
  "El almirante había realizado cuatro viajes a las Indias entre 1492 y 1504. Enfermo y enfrentado a la Corona por el cumplimiento de las Capitulaciones de Santa Fe, pasó sus últimos años reclamando sus privilegios.",
  "Murió el 20 de mayo de 1506, con unos 54 años, en Valladolid, donde seguía la Corte. Fue enterrado primero allí y luego en la Cartuja de Sevilla. Sus restos viajaron después a Santo Domingo y a La Habana, y regresaron a Sevilla en 1899, donde reposan en la catedral.",
  "Su muerte no frenó la expansión castellana en América, ya en marcha. Sus pleitos con la Corona (los «pleitos colombinos») duraron décadas y marcaron la forma de gobierno de los territorios americanos.",
  RAH, "Cristóbal Colón")
a("06-07", "espana", 1494, "El Tratado de Tordesillas reparte el Atlántico", "Tordesillas (Valladolid)",
  "Tras el viaje de Colón, Castilla y Portugal discutían quién podía explorar y reclamar las nuevas tierras. El papa Alejandro VI había trazado una línea de reparto en 1493, que Portugal consideraba insuficiente.",
  "El 7 de junio de 1494, los representantes de los Reyes Católicos y del rey Juan II de Portugal firmaron en Tordesillas un acuerdo que desplazaba la línea de demarcación a 370 leguas al oeste de las islas de Cabo Verde. Lo que quedara al oeste sería castellano; al este, portugués.",
  "El tratado explica por qué Brasil habla portugués y el resto de Iberoamérica, mayoritariamente español. Fue la base jurídica de los imperios ibéricos durante siglos, aunque nunca fue reconocido por las demás potencias europeas.",
  ARCH_COL, "Tratado de Tordesillas")
a("06-12", "espana", 1985, "España firma su adhesión a las Comunidades Europeas", "Madrid, Palacio Real",
  "Tras la dictadura, España había solicitado el ingreso en la Comunidad Económica Europea en 1977. Las negociaciones fueron largas y difíciles, sobre todo en agricultura y pesca.",
  "El 12 de junio de 1985, en el Salón de Columnas del Palacio Real, el presidente Felipe González y el ministro de Asuntos Exteriores, Fernando Morán, firmaron el tratado de adhesión, el mismo día en que Portugal lo hacía en Lisboa. España se incorporó formalmente el 1 de enero de 1986.",
  "El ingreso supuso el regreso pleno de España a Europa: acceso al mercado común, fondos estructurales y una profunda modernización económica. Con el tiempo condujo al euro y a la participación en las instituciones de la Unión Europea.",
  MON, "España en la Unión Europea")
a("06-15", "espana", 1977, "Primeras elecciones democráticas tras la dictadura", "España",
  "Tras la muerte de Franco y la Ley para la Reforma Política (1976), el Gobierno de Adolfo Suárez legalizó los partidos políticos, incluido el Partido Comunista en abril de 1977, y convocó elecciones generales.",
  "El 15 de junio de 1977 los españoles votaron por primera vez en unas elecciones generales libres desde febrero de 1936. La Unión de Centro Democrático de Suárez ganó con 165 escaños, seguida por el PSOE de Felipe González con 118. Los nuevos diputados y senadores formaron unas Cortes con carácter constituyente.",
  "Las elecciones abrieron el proceso que desembocó en la Constitución de 1978. Consolidaron el pluralismo político y la transición pacífica de la dictadura a la democracia.",
  CON, "Elecciones generales de España de 1977")
a("07-16", "espana", 1212, "La batalla de las Navas de Tolosa", "Santa Elena (Jaén)",
  "Tras la derrota castellana de Alarcos (1195), el avance almohade amenazaba el centro de la península. El papa Inocente III concedió a la campaña el rango de cruzada y los reinos cristianos se unieron.",
  "El 16 de julio de 1212, las tropas de Alfonso VIII de Castilla, Pedro II de Aragón y Sancho VII de Navarra, junto a milicias y caballeros extranjeros, derrotaron al califa almohade Muhammad al-Nasir en un paso de Sierra Morena. La carga final de los reyes sobre el campamento del califa selló la victoria.",
  "El imperio almohade se descompuso en pocos años y se abrió el camino hacia el valle del Guadalquivir: Córdoba cayó en 1236 y Sevilla en 1248. Es una de las batallas decisivas de la Reconquista.",
  BNE, "Batalla de las Navas de Tolosa")
a("07-19", "espana", 1808, "La victoria de Bailén", "Bailén (Jaén)",
  "Apenas dos meses después del Dos de Mayo, España se alzaba contra Napoleón sin un ejército regular preparado. El emperador enviaba a sus mejores generales para sofocar la rebelión en el sur.",
  "El 19 de julio de 1808, en Bailén, el ejército de Andalucía, mandado por Francisco Javier Castaños (con las divisiones de Reding y Coupigny), derrotó al cuerpo francés del general Dupont. Pocos días después, Dupont capituló con más de 17.000 soldados.",
  "Fue la primera gran derrota de un ejército napoleónico en campo abierto. Obligó al rey José I a abandonar Madrid y demostró en Europa que Napoleón no era invencible, alentando la resistencia contra él.",
  BNE, "Batalla de Bailén")
a("07-25", "espana", 1992, "Se inauguran los Juegos Olímpicos de Barcelona", "Barcelona, Estadio de Montjuïc",
  "Barcelona había sido elegida sede en 1986. Los Juegos llegaban tras el fin de la Guerra Fría y la reunificación de Alemania, y con una ciudad que se transformó con nuevas infraestructuras.",
  "El 25 de julio de 1992, el arquero paralímpico Antonio Rebollo encendió el pebetero con una flecha incendiaria en una ceremonia vista en todo el mundo. Participaron 169 comités olímpicos. Los Juegos se clausuraron el 9 de agosto, con España en su mejor resultado hasta entonces: 13 medallas de oro.",
  "Los Juegos de 1992 se consideran un ejemplo de transformación urbana y proyección internacional de una ciudad y de un país, y marcaron una generación del deporte español.",
  COI, "Juegos Olímpicos de Barcelona 1992")
a("08-03", "espana", 1492, "Colón zarpa de Palos de la Frontera", "Palos de la Frontera (Huelva)",
  "Tras años de gestiones, las Capitulaciones de Santa Fe (abril de 1492) concedieron a Colón los títulos y privilegios que pedía. La empresa fue financiada sobre todo por la Corona de Castilla, con ayuda de armadores locales y de la familia Pinzón.",
  "Al amanecer del viernes 3 de agosto de 1492, tres naves partieron del puerto de Palos con unos noventa hombres: la nao Santa María, y las carabelas Pinta y Niña, esta última capitaneada por Vicente Yáñez Pinzón. Hicieron escala en las Canarias, y el 6 de septiembre dejaron La Gomera rumbo a poniente.",
  "El viaje iniciaría el contacto sostenido entre Europa y América. Sus consecuencias, de enorme alcance (intercambio de especies, conquista, colapso demográfico de las poblaciones indígenas), siguen siendo objeto de estudio y debate.",
  ARCH_COL, "Primer viaje de Cristóbal Colón")
a("09-06", "espana", 1522, "Elcano completa la primera vuelta al mundo", "Sanlúcar de Barrameda (Cádiz)",
  "La expedición de Magallanes partió de Sanlúcar el 20 de septiembre de 1519 con cinco naves y unos 240 hombres para hallar un paso hacia las islas de las Especias. Magallanes murió en Filipinas, en abril de 1521.",
  "El guipuzcoano Juan Sebastián Elcano asumió el mando de la nao Victoria y regresó por el océano Índico y el cabo de Buena Esperanza, esquivando a los portugueses. El 6 de septiembre de 1522, la Victoria fondeó en Sanlúcar con dieciocho hombres a bordo, exhaustos tras casi tres años de viaje.",
  "Demostró de forma práctica la esfericidad de la Tierra y la continuidad de los océanos, y abrió la ruta del Pacífico. Carlos I concedió a Elcano un escudo de armas con un globo y el lema latino «Primus circumdedisti me» («Fuiste el primero en rodearme»).",
  RAH, "Expedición Magallanes-Elcano")
a("09-08", "espana", 1565, "Menéndez de Avilés funda San Agustín", "Florida (actual Estados Unidos)",
  "Francia había instalado una colonia hugonote en Fort Caroline, cerca de la actual Jacksonville. Felipe II encargó a Pedro Menéndez de Avilés asegurar Florida para la Corona y proteger la ruta de las flotas de Indias.",
  "El 8 de septiembre de 1565, Menéndez de Avilés desembarcó en la costa atlántica de Florida y fundó el asentamiento de San Agustín, nombre que ya había dado a la tierra al avistarla el 28 de agosto, festividad de ese santo. Poco después tomó Fort Caroline y derrotó a las fuerzas francesas.",
  "San Agustín es la población fundada por europeos más antigua de Estados Unidos que ha estado habitada de forma continua. Es testimonio de la presencia española en América del Norte, mucho antes de la fundación de las colonias inglesas.",
  ARCH_COL, "San Agustín (Florida)")
a("10-12", "espana", 1492, "La expedición de Colón llega a las Antillas", "Isla de Guanahani (Bahamas)",
  "Tras más de dos meses de navegación desde las Canarias, la tripulación estaba inquieta y desconfiaba del rumbo. Colón creía estar cerca de Asia.",
  "En la madrugada del 12 de octubre de 1492, Rodrigo de Triana, desde la Pinta, avistó tierra. Colón desembarcó después en una isla que los lucayos llamaban Guanahani y que rebautizó San Salvador; su identificación exacta aún se discute. Allí tuvo el primer contacto con los taínos.",
  "Inició la presencia europea permanente en América. Para los pueblos indígenas supuso conquista, epidemias y un colapso demográfico; para Europa y el mundo, un intercambio de plantas, animales y personas que transformó la economía y la alimentación globales.",
  ARCH_COL, "Primer viaje de Cristóbal Colón")
a("10-21", "espana", 1805, "La batalla de Trafalgar", "Cabo de Trafalgar (Cádiz)",
  "España era aliada de la Francia de Napoleón, que planeaba invadir Gran Bretaña. La flota combinada hispano-francesa, bajo el almirante Villeneuve, salió de Cádiz para enfrentarse a la Royal Navy.",
  "El 21 de octubre de 1805, 33 navíos aliados (con el almirante español Federico Gravina) se enfrentaron a 27 navíos británicos de Nelson. Nelson rompió la línea enemiga y murió en la batalla. Entre los españoles cayeron Cosme Damián Churruca y Dionisio Alcalá Galiano. La flota aliada perdió más de veinte navíos.",
  "Aseguró la supremacía naval británica durante un siglo y acabó con cualquier plan de invasión de Gran Bretaña. Para España supuso la destrucción de buena parte de su Armada, con graves consecuencias para la comunicación con América.",
  PRADO, "Batalla de Trafalgar")
a("11-20", "espana", 1975, "Muere Francisco Franco", "Madrid",
  "Franco gobernaba España desde el final de la Guerra Civil, en 1939. Su salud empeoró durante el otoño de 1975 y fue ingresado en el hospital La Paz.",
  "El 20 de noviembre de 1975 murió a los 82 años. El presidente del Gobierno, Carlos Arias Navarro, lo anunció por televisión. Dos días después, Juan Carlos de Borbón fue proclamado rey ante las Cortes, conforme a la sucesión prevista por el propio régimen.",
  "Su muerte abrió la Transición: la Ley para la Reforma Política (1976), la legalización de los partidos, las elecciones de 1977 y la Constitución de 1978 llevaron a España de la dictadura a una democracia parlamentaria.",
  RTVE, "Transición española")
a("12-03", "espana", 1552, "Muere san Francisco Javier frente a las costas de China", "Isla de Sancián (Shangchuan), frente a Cantón",
  "Nacido en 1506 en el castillo de Javier (Navarra), estudió en París, donde conoció a Ignacio de Loyola, y fue uno de los siete compañeros que hicieron los votos de Montmartre (1534), origen de la Compañía de Jesús. Desde 1542 misionó en Goa, las Molucas y, desde 1549, en Japón.",
  "En 1552 intentaba entrar en la China de los Ming, cerrada a los extranjeros. Esperando en la isla de Sancián, adonde llegaban comerciantes portugueses, enfermó de fiebres y murió el 3 de diciembre, con unos 46 años, sin haber pisado el continente. Su cuerpo fue trasladado a Malaca y luego a Goa, donde se conserva en la basílica del Buen Jesús.",
  "Canonizado en 1622 junto a Ignacio de Loyola y Teresa de Jesús, es patrono de las misiones católicas. Sus cartas son una fuente de primer orden sobre Asia en el siglo XVI y sobre los primeros contactos entre Europa y Japón.",
  RAH, "Francisco Javier")
a("12-04", "espana", 1808, "Napoleón entra en Madrid y firma los decretos de Chamartín", "Madrid",
  "Tras la derrota de Bailén (julio), Napoleón vino en persona con unos 200.000 hombres. El 30 de noviembre de 1808 sus tropas forzaron el paso de Somosierra y quedó abierto el camino hacia Madrid.",
  "Madrid, sin posibilidades de resistir, capituló el 4 de diciembre de 1808. Ese mismo día, desde su cuartel general en Chamartín, Napoleón firmó decretos que abolían la Inquisición, suprimían los derechos feudales, reducían a un tercio los conventos y eliminaban las aduanas interiores. José I no regresó a la capital hasta enero de 1809.",
  "La campaña de Napoleón no acabó con la resistencia: la guerra se hizo de guerrillas y el poder se trasladó a la Junta Central y, después, a las Cortes de Cádiz. Algunas reformas, como el fin de la Inquisición, se consolidarían más tarde por vías liberales.",
  BNE, "Guerra de la Independencia Española")
a("12-06", "espana", 1978, "Referéndum de la Constitución española", "España",
  "Tras las elecciones de 1977, una ponencia de siete diputados de distintos partidos redactó un texto de consenso. Las Cortes lo aprobaron el 31 de octubre de 1978.",
  "El 6 de diciembre de 1978, los españoles votaron en referéndum el proyecto constitucional. Con una participación cercana al 67 %, más del 87 % de los votos fueron afirmativos. El rey sancionó el texto el 27 de diciembre y entró en vigor al publicarse en el Boletín Oficial del Estado el día 29.",
  "Es la norma fundamental de la democracia actual: reconoce derechos y libertades, la monarquía parlamentaria y el Estado de las autonomías. El 6 de diciembre es el Día de la Constitución.",
  CON, "Constitución española de 1978")

# -------------------------------------------------------------- MUNDO
a("01-01", "mundo", 1801, "Piazzi descubre Ceres", "Palermo, Sicilia",
  "Los astrónomos sospechaban que faltaba un planeta entre Marte y Júpiter, según una regularidad numérica entonces célebre (la ley de Titius-Bode).",
  "En la primera noche del siglo XIX, el 1 de enero de 1801, el sacerdote y astrónomo Giuseppe Piazzi observó un punto móvil en la constelación de Tauro desde el observatorio de Palermo. Lo siguió durante semanas hasta perderlo en el resplandor del Sol. El matemático Carl Friedrich Gauss calculó su órbita y permitió reencontrarlo a finales de año.",
  "Ceres fue considerado un planeta y después el primer asteroide conocido; desde 2006 es un planeta enano. Su descubrimiento abrió el estudio del cinturón de asteroides y mostró el poder del cálculo orbital.",
  RS, "Ceres (planeta enano)")
a("02-11", "mundo", 1990, "Nelson Mandela sale de prisión", "Paarl, Sudáfrica",
  "Mandela, líder del Congreso Nacional Africano, había sido condenado a cadena perpetua en 1964 y pasó 27 años preso por oponerse al apartheid. A comienzos de 1990, el presidente F. W. de Klerk levantó la prohibición del ANC.",
  "El 11 de febrero de 1990, Mandela salió de la prisión Victor Verster, cerca de Ciudad del Cabo, de la mano de su esposa Winnie. Horas después se dirigió a una multitud en el ayuntamiento de la ciudad y llamó a continuar la lucha por una Sudáfrica democrática y sin racismo.",
  "Su liberación abrió las negociaciones que acabaron con el apartheid. En 1993 compartió el Nobel de la Paz con De Klerk, y en 1994 fue elegido presidente en las primeras elecciones multirraciales.",
  MAN, "Nelson Mandela")
a("03-13", "mundo", 1781, "Herschel descubre Urano", "Bath, Inglaterra",
  "Hasta entonces, los únicos planetas conocidos eran los visibles a simple vista, desde la Antigüedad. El músico y astrónomo aficionado William Herschel exploraba el cielo con telescopios que construía él mismo.",
  "El 13 de marzo de 1781, mientras observaba estrellas de Géminis, Herschel vio un objeto con disco apreciable que se movía respecto a las estrellas. Creyó que era un cometa, pero los cálculos posteriores mostraron una órbita casi circular mucho más allá de Saturno: era un planeta.",
  "Fue el primer planeta descubierto con telescopio y duplicó el tamaño conocido del sistema solar. Herschel fue nombrado astrónomo del rey Jorge III, y el nombre definitivo, Urano, se impuso décadas después.",
  RS, "Urano (planeta)")
a("04-12", "mundo", 1961, "Yuri Gagarin, el primer ser humano en el espacio", "Órbita terrestre / Baikonur",
  "En plena Guerra Fría, la Unión Soviética había lanzado el Sputnik (1957) y los Estados Unidos preparaban sus propios vuelos tripulados. Las dos potencias competían por demostrar su superioridad técnica.",
  "El 12 de abril de 1961, el piloto soviético Yuri Gagarin despegó desde Baikonur a bordo de la nave Vostok 1. Dio una vuelta completa a la Tierra en unos 108 minutos y aterrizó cerca del Volga; el vuelo fue automático, aunque Gagarin disponía de un sistema de control manual de emergencia.",
  "Demostró que una persona podía sobrevivir en el espacio y aceleró la carrera espacial, cuyo hito siguiente fue el viaje de Estados Unidos a la Luna en 1969.",
  ESA, "Yuri Gagarin")
a("04-15", "mundo", 1912, "El hundimiento del Titanic", "Atlántico Norte, a unos 600 km de Terranova",
  "El transatlántico de la White Star Line, el mayor del mundo, partió en su viaje inaugural de Southampton a Nueva York con más de 2.200 personas a bordo. Se anunciaba como prácticamente insumergible.",
  "A las 23:40 del 14 de abril de 1912 chocó con un iceberg. Se hundió a las 2:20 de la madrugada del 15 de abril. No había botes salvavidas para todos. Más de 1.500 personas murieron; el Carpathia rescató a unos 710 supervivientes.",
  "La tragedia llevó a la primera Convención Internacional para la Seguridad de la Vida Humana en el Mar (1914): botes para todos, guardia radiofónica permanente y patrullas de hielo.",
  BRI, "RMS Titanic")
a("04-25", "mundo", 1953, "Se publica la estructura de doble hélice del ADN", "Cambridge y Londres, Reino Unido",
  "Desde mediados de siglo se sabía que el ADN portaba la herencia genética, pero se desconocía su forma. Varios grupos competían por descifrarla.",
  "El 25 de abril de 1953, la revista Nature publicó tres artículos: el modelo de doble hélice de James Watson y Francis Crick en Cambridge, y dos trabajos experimentales del King's College de Londres, entre ellos el de Rosalind Franklin y Raymond Gosling, cuyas imágenes de difracción de rayos X fueron decisivas.",
  "Explicó cómo se copia y se transmite la información genética y fundó la biología molecular. Watson, Crick y Maurice Wilkins recibieron el Nobel en 1962; Franklin había muerto en 1958.",
  NATURE, "ADN")
a("05-08", "mundo", 1945, "Termina la Segunda Guerra Mundial en Europa", "Reims y Berlín",
  "Tras el suicidio de Hitler (30 de abril) y la caída de Berlín, Alemania estaba militarmente derrotada y el gobierno del almirante Dönitz buscaba rendirse a los aliados occidentales.",
  "El acta de rendición incondicional se firmó en Reims el 7 de mayo y se ratificó en Berlín-Karlshorst en la noche del 8 de mayo, que en Moscú ya era el 9. La guerra continuó en Asia hasta septiembre. Los aliados occidentales celebraron el 8 de mayo como el Día de la Victoria en Europa (V-E Day).",
  "Puso fin a seis años de guerra que causaron decenas de millones de muertos y a los crímenes del nazismo. Abrió la etapa de la Guerra Fría y la reconstrucción de Europa.",
  USNA, "Día de la Victoria en Europa")
a("05-29", "mundo", 1953, "Hillary y Tenzing alcanzan la cumbre del Everest", "Himalaya, Nepal y Tíbet",
  "La novena expedición británica, dirigida por John Hunt, preparó el ascenso durante meses con técnicas y oxígeno suplementario. Varios intentos anteriores habían fracasado.",
  "El 29 de mayo de 1953, hacia las 11:30, el neozelandés Edmund Hillary y el sherpa Tenzing Norgay alcanzaron la cima, de unos 8.849 metros según las mediciones de entonces. Permanecieron un cuarto de hora y descendieron. La noticia llegó a Londres el 2 de junio, el día de la coronación de Isabel II.",
  "Fue una hazaña de la exploración y un símbolo de cooperación. Tenzing y los sherpas pasaron a ser reconocidos como protagonistas del montañismo del Himalaya.",
  BRI, "Edmund Hillary")
a("06-06", "mundo", 1944, "El Día D: desembarco aliado en Normandía", "Normandía, Francia",
  "Francia llevaba cuatro años ocupada por la Alemania nazi. Estados Unidos, Reino Unido, Canadá y otros aliados prepararon durante meses la Operación Overlord, la mayor invasión anfibia de la historia, al mando del general Eisenhower.",
  "En la madrugada del 6 de junio de 1944, paracaidistas y planeadores aterrizaron tras las líneas alemanas. Al amanecer, miles de barcos y lanchas llevaron a más de 150.000 soldados a cinco playas: Utah, Omaha, Gold, Juno y Sword. Omaha fue la más sangrienta.",
  "Abrió el segundo frente en Europa occidental, que, unido a los avances soviéticos desde el este, condujo a la derrota de Alemania en 1945. París fue liberada en agosto de 1944.",
  USNA, "Desembarco de Normandía")
a("06-18", "mundo", 1815, "La batalla de Waterloo", "Waterloo, actual Bélgica",
  "Napoleón había escapado de la isla de Elba en marzo de 1815 y recuperado el poder en Francia (los «Cien Días»). Las potencias europeas formaron una nueva coalición para derrotarle.",
  "El 18 de junio de 1815, el ejército francés se enfrentó cerca de Waterloo a las tropas angloaliadas del duque de Wellington. A media tarde llegaron en su ayuda los prusianos de Blücher. El ataque final de la Guardia Imperial fracasó y el ejército francés se desmoronó.",
  "Napoleón abdicó por segunda vez y fue desterrado a Santa Elena. El Congreso de Viena reorganizó Europa y abrió un periodo de relativa estabilidad entre las grandes potencias.",
  BNF, "Batalla de Waterloo")
a("06-28", "mundo", 1914, "El atentado de Sarajevo", "Sarajevo, Bosnia-Herzegovina",
  "Austria-Hungría había anexionado Bosnia en 1908, lo que alimentaba el nacionalismo eslavo. Europa estaba dividida en alianzas militares enfrentadas y llena de rivalidades coloniales y navales.",
  "El 28 de junio de 1914, el archiduque Francisco Fernando, heredero del trono austrohúngaro, y su esposa Sofía fueron asesinados a tiros en Sarajevo por Gavrilo Princip, joven nacionalista serbobosnio vinculado a Joven Bosnia. Austria-Hungría presentó un ultimátum a Serbia y le declaró la guerra el 28 de julio.",
  "El sistema de alianzas convirtió una crisis regional en la Primera Guerra Mundial (1914-1918), que causó unos diez millones de muertos militares y transformó el mapa y la política de Europa.",
  BRI, "Atentado de Sarajevo")
a("07-04", "mundo", 1776, "Declaración de Independencia de los Estados Unidos", "Filadelfia, Pensilvania",
  "Las Trece Colonias británicas protestaban desde hacía años por los impuestos y la falta de representación en el Parlamento. La guerra había comenzado en abril de 1775.",
  "El Congreso Continental votó la independencia el 2 de julio de 1776 y aprobó el texto de la Declaración el 4 de julio. Un comité de cinco miembros lo había preparado; el principal redactor fue Thomas Jefferson. El documento afirma que «todos los hombres son creados iguales» y que los gobiernos derivan su poder del consentimiento de los gobernados.",
  "Dio origen a los Estados Unidos y sirvió de inspiración a otros movimientos independentistas y revolucionarios. Su ideal de igualdad convivió entonces con la esclavitud, contradicción que marcó la historia posterior del país.",
  LOC, "Declaración de independencia de los Estados Unidos")
a("07-14", "mundo", 1789, "La toma de la Bastilla", "París, Francia",
  "Francia atravesaba una crisis financiera y de subsistencias. Los Estados Generales, convocados en mayo, se proclamaron Asamblea Nacional, y el rey concentraba tropas cerca de París.",
  "El 14 de julio de 1789, una multitud buscó armas y pólvora en los Inválidos y marchó a la Bastilla, fortaleza que simbolizaba el poder real y donde solo había siete presos. Tras horas de combate, el gobernador De Launay se rindió y fue asesinado.",
  "Es el símbolo del inicio de la Revolución francesa. Poco después se abolieron los privilegios feudales y se proclamó la Declaración de los Derechos del Hombre y del Ciudadano (26 de agosto). El 14 de julio es la fiesta nacional francesa.",
  BNF, "Toma de la Bastilla")
a("07-20", "mundo", 1969, "Apolo 11: el ser humano pisa la Luna", "Mar de la Tranquilidad, la Luna",
  "El presidente Kennedy fijó en 1961 el objetivo de llegar a la Luna antes de acabar la década. El programa Apolo movilizó a cientos de miles de personas y costó decenas de miles de millones de dólares.",
  "Neil Armstrong y Buzz Aldrin posaron el módulo lunar Eagle el 20 de julio de 1969 (20:17 UTC). Armstrong pisó la superficie a las 02:56 UTC del día 21, con su frase «un pequeño paso para el hombre, un gran salto para la humanidad». Pasaron unas 21 horas en la Luna y recogieron unos 21 kilos de muestras. Michael Collins les esperó en órbita. Regresaron el 24 de julio.",
  "Fue el momento culminante de la carrera espacial y de la exploración humana. Las muestras lunares cambiaron la comprensión del origen de la Luna y del sistema solar.",
  NASA, "Apolo 11")
a("09-02", "mundo", 1666, "Comienza el Gran Incendio de Londres", "Londres, Inglaterra",
  "La ciudad medieval, de calles estrechas y casas de madera, había sufrido la peste el año anterior. El verano de 1666 fue muy seco.",
  "El fuego empezó en la madrugada del domingo 2 de septiembre en la panadería de Thomas Farriner, en Pudding Lane. El viento del este lo propagó y ardió hasta el 5 o 6 de septiembre. Destruyó unas 13.200 casas, 87 iglesias parroquiales y la catedral de San Pablo. Las fuentes documentan muy pocas muertes.",
  "Londres se reconstruyó con ladrillo y piedra bajo nuevas normas de edificación y con proyectos de Christopher Wren, como la nueva catedral de San Pablo. El incendio estimuló los primeros seguros contra incendios.",
  NAT_ARCH, "Gran incendio de Londres")
a("10-04", "mundo", 1957, "La Unión Soviética lanza el Sputnik 1", "Cosmódromo de Baikonur, Kazajistán",
  "Estados Unidos y la Unión Soviética se enfrentaban en la Guerra Fría y ambos habían anunciado satélites para el Año Geofísico Internacional (1957-58).",
  "El 4 de octubre de 1957, un cohete R-7 puso en órbita el Sputnik 1, una esfera metálica de 58 centímetros y unos 84 kilos con dos radiotransmisores. Daba una vuelta a la Tierra cada 96 minutos y sus señales podían escucharse con receptores de radio corrientes. Dejó de funcionar a las pocas semanas y se desintegró en enero de 1958.",
  "Fue el inicio de la era espacial. El «shock Sputnik» llevó a Estados Unidos a crear la NASA en 1958 y a invertir masivamente en ciencia y educación.",
  ESA, "Sputnik 1")
a("10-14", "mundo", 1066, "La batalla de Hastings", "Senlac Hill, cerca de Hastings, Inglaterra",
  "Al morir Eduardo el Confesor sin hijos, tres hombres reclamaron la corona inglesa: Harold Godwinson, el rey noruego Harald Hardrada y Guillermo, duque de Normandía. Harold derrotó a los noruegos en Stamford Bridge y marchó al sur.",
  "El 14 de octubre de 1066, el ejército normando de Guillermo se enfrentó al ejército inglés de Harold. La batalla duró todo el día. Harold murió, según la tradición alcanzado por una flecha, y el ejército inglés fue vencido. Guillermo fue coronado en Westminster el día de Navidad.",
  "La conquista normanda transformó la aristocracia, la lengua, las leyes y la cultura de Inglaterra. La Tapicería de Bayeux la narra en imágenes. Las fechas de esta época se citan según el calendario juliano.",
  NAT_ARCH, "Batalla de Hastings")
a("10-24", "mundo", 1945, "Entra en vigor la Carta de las Naciones Unidas", "San Francisco / Nueva York",
  "La Carta se había firmado el 26 de junio de 1945 en San Francisco por 50 países, tras años de guerra mundial y con el deseo de evitar otra.",
  "El 24 de octubre de 1945, tras ser ratificada por China, Francia, la Unión Soviética, el Reino Unido, Estados Unidos y la mayoría de los demás signatarios, la Carta entró en vigor y nació oficialmente la Organización de las Naciones Unidas. La primera Asamblea General se reunió en Londres en enero de 1946.",
  "La ONU es el principal foro de cooperación política y humanitaria. Sus miembros pasaron de 51 a 193. España ingresó el 14 de diciembre de 1955. El 24 de octubre es el Día de las Naciones Unidas.",
  ONU, "Organización de las Naciones Unidas")
a("10-29", "mundo", 1929, "El «martes negro» de Wall Street", "Nueva York, Estados Unidos",
  "Durante los años veinte, los precios de las acciones habían subido con fuerza, en parte por la compra a crédito. A finales de octubre de 1929, el mercado empezó a desplomarse.",
  "Tras el «jueves negro» del 24 de octubre, el martes 29 se vendieron más de 16 millones de acciones, una cifra récord, y los precios se hundieron. Fue el día más devastador de aquella crisis bursátil, aunque la caída continuó hasta 1932.",
  "El crac no fue la única causa de la Gran Depresión, pero la aceleró: quiebras bancarias, paro masivo y una crisis económica mundial que transformó la política y la regulación financiera.",
  LOC, "Crac del 29")
a("11-09", "mundo", 1989, "Cae el muro de Berlín", "Berlín, Alemania",
  "La Europa del Este vivía un movimiento de reformas. Hungría había abierto su frontera, miles de alemanes orientales huían por ella y había protestas masivas en Leipzig.",
  "El 9 de noviembre de 1989, Günter Schabowski, portavoz del gobierno de la RDA, anunció en una rueda de prensa que los viajes al extranjero serían libres «de inmediato». Miles de berlineses acudieron a los pasos fronterizos. Hacia las 23:30, el de Bornholmer Straße fue el primero en abrirse. Esa noche, berlineses de ambos lados celebraron el fin de la frontera.",
  "El muro, construido en 1961, simbolizaba la división de Europa. Su caída aceleró la reunificación alemana (3 de octubre de 1990) y el fin del bloque comunista.",
  BRI, "Caída del muro de Berlín")
a("12-03", "mundo", 1967, "Primer trasplante de corazón en un ser humano", "Ciudad del Cabo, Sudáfrica",
  "Durante años, cirujanos como Norman Shumway en Estados Unidos habían perfeccionado la técnica en animales. Christiaan Barnard, del hospital Groote Schuur de Ciudad del Cabo, se adelantó.",
  "El 3 de diciembre de 1967, tras unas cinco horas de operación, Barnard y su equipo implantaron el corazón de Denise Darvall, una joven de 25 años fallecida en un accidente, en Louis Washkansky, de 53, enfermo del corazón. Washkansky sobrevivió 18 días y murió de una neumonía el 21 de diciembre.",
  "Abrió la era de los trasplantes cardíacos. Los resultados mejoraron mucho con los fármacos inmunosupresores como la ciclosporina, de uso clínico desde los años ochenta, y hoy es una práctica habitual.",
  BRI, "Christiaan Barnard")
a("12-03", "mundo", 1992, "Se envía el primer mensaje de texto SMS", "Reino Unido",
  "El estándar de telefonía móvil GSM incluía el servicio de mensajes cortos. En 1992 se probaba todavía en redes de pruebas.",
  "El 3 de diciembre de 1992, el ingeniero Neil Papworth escribió «Merry Christmas» en un ordenador y lo envió al teléfono móvil de Richard Jarvis, directivo de Vodafone, que se encontraba en una fiesta de Navidad. Los teléfonos de entonces no podían escribir mensajes, solo recibirlos.",
  "El SMS se hizo masivo en los años noventa y dos mil, y cambió la comunicación personal. Hoy ha sido en gran parte desplazado por las aplicaciones de mensajería.",
  BRI, "Servicio de mensajes cortos")
a("12-04", "mundo", 1996, "Despega la misión Mars Pathfinder", "Cabo Cañaveral, Florida",
  "Tras años sin misiones a Marte, la NASA lanzó el programa «Discovery» con misiones de menor coste. Pathfinder fue una prueba de aterrizaje barato con un pequeño vehículo explorador.",
  "El 4 de diciembre de 1996, un cohete Delta II lanzó la sonda Mars Pathfinder. Aterrizó en Marte el 4 de julio de 1997, con una entrada atmosférica, paracaídas y grandes airbags. De su interior salió Sojourner, un vehículo de seis ruedas y unos 10 kilos, el primero en circular por otro planeta.",
  "Se concibió para una semana y funcionó casi tres meses. Demostró el valor de los vehículos exploradores en Marte, antecedentes de Spirit, Opportunity, Curiosity y Perseverance.",
  NASA, "Mars Pathfinder")
a("12-10", "mundo", 1948, "Declaración Universal de los Derechos Humanos", "París, Palacio de Chaillot",
  "Tras el Holocausto y la Segunda Guerra Mundial, las Naciones Unidas encargaron redactar un documento común sobre los derechos de toda persona. Una comisión presidida por Eleanor Roosevelt, con figuras como René Cassin, Peng Chun Chang y Charles Malik, preparó el texto.",
  "El 10 de diciembre de 1948, la Asamblea General de la ONU aprobó la Declaración, de 30 artículos, con 48 votos a favor, ninguno en contra y ocho abstenciones.",
  "Aunque no es un tratado vinculante, es el texto de referencia de los derechos humanos: inspiró pactos, constituciones y tribunales posteriores. El 10 de diciembre es el Día de los Derechos Humanos.",
  ONU, "Declaración Universal de los Derechos Humanos")
a("12-17", "mundo", 1903, "El primer vuelo a motor de los hermanos Wright", "Kitty Hawk, Carolina del Norte",
  "Wilbur y Orville Wright, constructores de bicicletas, llevaban años investigando el vuelo con planeadores y túneles de viento caseros. Eligieron Kitty Hawk por sus vientos constantes.",
  "El 17 de diciembre de 1903 realizaron cuatro vuelos con el «Flyer». El primero, pilotado por Orville, duró 12 segundos y 37 metros. El cuarto, con Wilbur a los mandos, recorrió unos 260 metros en 59 segundos.",
  "Fueron los primeros vuelos controlados y sostenidos de una aeronave más pesada que el aire con motor. Iniciaron la aviación, que cambió el transporte, la guerra y la economía del siglo XX.",
  LOC, "Hermanos Wright")

E.sort(key=lambda e: (e["fecha"], e["ambito"], e["anio"]))
ruta = Path(__file__).resolve().parent.parent / "datos" / "efemerides.json"
ruta.write_text(json.dumps(E, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(E), "fichas;", len({e["fecha"] for e in E}), "días distintos ->", ruta)

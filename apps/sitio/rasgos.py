"""Características visibles en las fotos de cada vehículo y sus textos en los 7 idiomas.

Se guardan por id y nombre: si un vehículo cambia de marca, modelo o año, o es nuevo,
se usan solo los textos generales de su categoría.
"""

# id: (nombre, uso, características)
VEHICULOS = {
    3: ('HONDA CR-V EX 2025', 'suv', ('asientos5', 'aros_negros')),
    4: ('HONDA CR-V LX 2022', 'suv', ('asientos5', 'barras', 'estribos', 'aros_bitono')),
    5: ('HONDA PILOT LX 4X2 2019', 'familiar', ('filas3', 'estribos', 'aros_aluminio')),
    6: ('ACURA MDX SH-AWD 2014', 'familiar', ('filas3', 'awd', 'faros_led', 'interior_claro')),
    7: ('TOYOTA HIGHLANDER XLE 4WD 2017', 'familiar', ('filas3', 'awd', 'estribos', 'antiniebla')),
    8: ('ACURA MDX SH-AWD 2018', 'familiar', ('filas3', 'awd')),
    9: ('TOYOTA 4RUNNER 4X4 LIMITED 2021', 'aventura', ('t4x4', 'estribos', 'rieles', 'aros_bitono')),
    10: ('TOYOTA RAV4 2WD 2020', 'suv', ('asientos5', 'estribos')),
    11: ('HYUNDAI H-1 2019', 'van', ('aros_aluminio',)),
    12: ('TOYOTA HIGHLANDER XLE 4WD 2015', 'familiar', ('filas3', 'awd')),
    13: ('TOYOTA HIGHLANDER XLE 4WD 2015', 'familiar', ('filas3', 'awd', 'barras', 'interior_claro')),
    14: ('HONDA CR-V EX 4X2 2015', 'suv', ('asientos5',)),
    15: ('JEEP GRAND CHEROKEE LAREDO 2016', 'suv', ('asientos5', 'estribos', 'antiniebla')),
    16: ('HONDA CR-V EX 4X2 2016', 'suv', ('asientos5', 'aros_aluminio', 'antiniebla')),
    17: ('HONDA CR-V EX 2021', 'suv', ('asientos5', 'aros_bitono', 'antiniebla')),
    18: ('HONDA PILOT EX 4X2 2016', 'familiar', ('filas3', 'estribos', 'interior_claro')),
    19: ('TOYOTA HIGHLANDER 2020', 'familiar', ('filas3', 'estribos', 'aros_bitono', 'antiniebla')),
    20: ('TOYOTA YARIS 2020', 'sedan', ('asientos5', 'aros_negros', 'antiniebla')),
    21: ('TOYOTA RAV4 4X2 2017', 'suv', ('asientos5', 'rieles', 'aros_bitono', 'antiniebla')),
    22: ('TOYOTA COROLLA LE 2021', 'sedan', ('asientos5', 'aros_bitono')),
    23: ('HYUNDAI GRAND I10 2025', 'sedan', ('puertas5', 'techo_negro', 'aros_bitono')),
    24: ('HONDA CR-V EX-L 4X4 2018', 'suv', ('asientos5', 'awd', 'estribos', 'rieles')),
    25: ('HONDA CR-V EX 4X2 2021', 'suv', ('asientos5', 'aros_bitono', 'antiniebla')),
    26: ('HONDA CR-V EX 4X2 2021', 'suv', ('asientos5', 'rieles', 'aros_bitono', 'antiniebla')),
    27: ('HONDA CR-V EX 4X2 2015', 'suv', ('asientos5', 'antiniebla')),
    28: ('HONDA CR-V EX 4X2 2017', 'suv', ('asientos5', 'rieles', 'aros_bitono')),
    29: ('HONDA CR-V EX 4X4 2017', 'suv', ('asientos5', 'awd')),
    30: ('HYUNDAI SONATA 2020', 'sedan', ('asientos5', 'aros_bitono', 'led_trasera')),
    31: ('HYUNDAI GRAND STAREX 2021', 'van', ()),
    32: ('KIA CARENS 2025', 'familiar', ('filas3',)),
    33: ('TOYOTA HILUX 4X4 2026', 'aventura', ('t4x4',)),
    34: ('HYUNDAI GRAND I10 2026', 'sedan', ()),
}

USO_POR_CATEGORIA = {'sedan': 'sedan', 'suv': 'suv', 'van': 'van', 'pickup': 'aventura'}

# (es, en, fr, pt, de, it, ru)
TEXTOS_RASGOS = {
    'veh_rasgos_titulo': ('Características', 'Features', 'Caractéristiques', 'Características', 'Ausstattung', 'Caratteristiche', 'Особенности'),
    'rasgo_asientos5': ('5 asientos', '5 seats', '5 places', '5 lugares', '5 Sitze', '5 posti', '5 мест'),
    'rasgo_filas3': ('3 filas de asientos', '3 rows of seats', '3 rangées de sièges', '3 fileiras de bancos', '3 Sitzreihen', '3 file di sedili', '3 ряда сидений'),
    'rasgo_puertas5': ('5 puertas', '5 doors', '5 portes', '5 portas', '5 Türen', '5 porte', '5 дверей'),
    'rasgo_t4x4': ('Tracción 4x4', '4x4 drive', 'Transmission 4x4', 'Tração 4x4', '4x4-Antrieb', 'Trazione 4x4', 'Полный привод 4x4'),
    'rasgo_awd': ('Tracción en las cuatro ruedas', 'All-wheel drive', 'Quatre roues motrices', 'Tração nas quatro rodas', 'Allradantrieb', 'Trazione integrale', 'Полный привод'),
    'rasgo_estribos': ('Estribos laterales', 'Side steps', 'Marchepieds latéraux', 'Estribos laterais', 'Seitliche Trittbretter', 'Pedane laterali', 'Боковые подножки'),
    'rasgo_rieles': ('Rieles en el techo', 'Roof rails', 'Rails de toit', 'Rack no teto', 'Dachreling', 'Barre longitudinali sul tetto', 'Рейлинги на крыше'),
    'rasgo_barras': ('Barras portaequipaje en el techo', 'Roof rack crossbars', 'Barres de toit', 'Barras de teto para bagagem', 'Dachgepäckträger', 'Barre portapacchi sul tetto', 'Багажные дуги на крыше'),
    'rasgo_aros_negros': ('Aros negros', 'Black wheels', 'Jantes noires', 'Rodas pretas', 'Schwarze Felgen', 'Cerchi neri', 'Чёрные диски'),
    'rasgo_aros_bitono': ('Aros de dos tonos', 'Two-tone wheels', 'Jantes bicolores', 'Rodas em dois tons', 'Zweifarbige Felgen', 'Cerchi bicolore', 'Двухцветные диски'),
    'rasgo_aros_aluminio': ('Aros plateados', 'Silver wheels', 'Jantes argentées', 'Rodas prateadas', 'Silberne Felgen', 'Cerchi argentati', 'Серебристые диски'),
    'rasgo_techo_negro': ('Techo negro en contraste', 'Contrasting black roof', 'Toit noir contrasté', 'Teto preto contrastante', 'Schwarzes Kontrastdach', 'Tetto nero a contrasto', 'Контрастная чёрная крыша'),
    'rasgo_interior_claro': ('Interior en tono claro', 'Light-colored interior', 'Intérieur clair', 'Interior em tom claro', 'Helle Innenausstattung', 'Interni chiari', 'Светлый салон'),
    'rasgo_antiniebla': ('Faros antiniebla', 'Fog lights', 'Phares antibrouillard', 'Faróis de neblina', 'Nebelscheinwerfer', 'Fari fendinebbia', 'Противотуманные фары'),
    'rasgo_faros_led': ('Faros LED', 'LED headlights', 'Phares LED', 'Faróis de LED', 'LED-Scheinwerfer', 'Fari a LED', 'Светодиодные фары'),
    'rasgo_led_trasera': ('Barra de luz trasera de lado a lado', 'Full-width rear light bar', 'Bandeau lumineux arrière', 'Barra de luz traseira de ponta a ponta', 'Durchgehendes Rücklichtband', 'Fascia luminosa posteriore', 'Сплошная задняя световая полоса'),

    'uso_sedan': (
        'Compacto, rendidor y fácil de estacionar: ideal para moverse por Santiago.',
        'Compact, fuel-efficient and easy to park: ideal for getting around Santiago.',
        'Compacte, économe et facile à garer : idéale pour circuler dans Santiago.',
        'Compacto, econômico e fácil de estacionar: ideal para circular por Santiago.',
        'Kompakt, sparsam und leicht zu parken: ideal für Santiago.',
        'Compatta, parsimoniosa e facile da parcheggiare: ideale per muoversi a Santiago.',
        'Компактный, экономичный, легко парковать — удобен для поездок по Сантьяго.',
    ),
    'uso_suv': (
        'Cómoda en la ciudad y en carretera, con buen espacio para el equipaje.',
        'Comfortable in the city and on the highway, with plenty of luggage room.',
        'Confortable en ville comme sur la route, avec un bon espace pour les bagages.',
        'Confortável na cidade e na estrada, com bom espaço para bagagem.',
        'Bequem in der Stadt und auf der Autobahn, mit viel Platz fürs Gepäck.',
        'Comodo in città e in autostrada, con un buon spazio per i bagagli.',
        'Удобен в городе и на трассе, с просторным багажником.',
    ),
    'uso_familiar': (
        'Pensada para familias y grupos que quieren viajar juntos en un solo vehículo.',
        'Made for families and groups who want to travel together in one vehicle.',
        'Pensé pour les familles et les groupes qui veulent voyager ensemble.',
        'Pensado para famílias e grupos que querem viajar juntos em um só veículo.',
        'Für Familien und Gruppen, die gemeinsam in einem Fahrzeug reisen möchten.',
        'Pensato per famiglie e gruppi che vogliono viaggiare insieme.',
        'Для семей и компаний, которые хотят ехать вместе в одной машине.',
    ),
    'uso_aventura': (
        'Para salir del asfalto: caminos rurales, montaña y playas apartadas.',
        'For leaving the pavement: rural roads, mountains and secluded beaches.',
        'Pour quitter l’asphalte : pistes, montagne et plages isolées.',
        'Para sair do asfalto: estradas rurais, serra e praias afastadas.',
        'Für Touren abseits des Asphalts: Landwege, Berge und einsame Strände.',
        'Per uscire dall’asfalto: strade rurali, montagna e spiagge isolate.',
        'Для поездок вне асфальта: сельские дороги, горы и уединённые пляжи.',
    ),
    'uso_van': (
        'Para grupos, excursiones, eventos y traslados desde el aeropuerto.',
        'For groups, excursions, events and airport transfers.',
        'Pour les groupes, les excursions, les événements et les transferts depuis l’aéroport.',
        'Para grupos, excursões, eventos e traslados do aeroporto.',
        'Für Gruppen, Ausflüge, Veranstaltungen und Flughafentransfers.',
        'Per gruppi, escursioni, eventi e trasferimenti dall’aeroporto.',
        'Для групп, экскурсий, мероприятий и поездок из аэропорта.',
    ),

    # ——— Cercanía al aeropuerto ———
    'badge_cerca': (
        'Cerca del Aeropuerto del Cibao (STI)', 'Near Cibao Airport (STI)', 'Près de l’aéroport du Cibao (STI)',
        'Perto do Aeroporto do Cibao (STI)', 'Nahe dem Flughafen Cibao (STI)', 'Vicino all’aeroporto del Cibao (STI)',
        'Рядом с аэропортом Сибао (STI)',
    ),
    'cerca_aeropuerto': (
        'Estamos en Santiago, República Dominicana, cerca del Aeropuerto Internacional del Cibao (STI), el aeropuerto de Santiago.',
        'We are in Santiago, Dominican Republic, near Cibao International Airport (STI), Santiago’s airport.',
        'Nous sommes à Santiago, en République dominicaine, près de l’aéroport international du Cibao (STI), l’aéroport de Santiago.',
        'Estamos em Santiago, República Dominicana, perto do Aeroporto Internacional do Cibao (STI), o aeroporto de Santiago.',
        'Wir sind in Santiago, Dominikanische Republik, nahe dem internationalen Flughafen Cibao (STI), dem Flughafen von Santiago.',
        'Siamo a Santiago, Repubblica Dominicana, vicino all’aeroporto internazionale del Cibao (STI), l’aeroporto di Santiago.',
        'Мы находимся в Сантьяго, Доминикана, рядом с международным аэропортом Сибао (STI) — аэропортом Сантьяго.',
    ),
    'veh_retiro': (
        'Retíralo en nuestra oficina de Santiago, cerca del Aeropuerto del Cibao (STI), o coordina la entrega en el aeropuerto.',
        'Pick it up at our Santiago office, near Cibao Airport (STI), or arrange airport delivery.',
        'Retrait à notre bureau de Santiago, près de l’aéroport du Cibao (STI), ou livraison à l’aéroport sur demande.',
        'Retire no nosso escritório em Santiago, perto do Aeroporto do Cibao (STI), ou combine a entrega no aeroporto.',
        'Abholung in unserem Büro in Santiago, nahe dem Flughafen Cibao (STI), oder Lieferung zum Flughafen nach Absprache.',
        'Ritiro nel nostro ufficio di Santiago, vicino all’aeroporto del Cibao (STI), o consegna in aeroporto su richiesta.',
        'Получение в нашем офисе в Сантьяго, рядом с аэропортом Сибао (STI), или доставка в аэропорт по договорённости.',
    ),
    'sec_enlace_aeropuerto': (
        'Rent a car en el Aeropuerto del Cibao', 'Car rental at Cibao Airport', 'Location de voiture à l’aéroport du Cibao',
        'Aluguel de carros no Aeroporto do Cibao', 'Mietwagen am Flughafen Cibao', 'Noleggio auto all’aeroporto del Cibao',
        'Аренда авто в аэропорту Сибао',
    ),
}


def uso_y_rasgos(vehiculo):
    """(uso, características) del vehículo; los que no están en la lista usan su categoría."""
    nombre, uso, rasgos = VEHICULOS.get(vehiculo.pk, (None, None, ()))
    if nombre == vehiculo.nombre_corto:
        return uso, rasgos
    return USO_POR_CATEGORIA.get(getattr(vehiculo.categoria, 'slug', '')), ()

"""Textos escritos con las palabras que la gente usa para buscar, en los 7 idiomas.

En RD se busca «rent car» más que «rent a car»; también «renta car», «renta de autos» y
«alquiler de coches». Cada idioma lleva sus propias formas (Auto mieten, location auto...).
Cada frase va una o dos veces por página, dentro de un texto normal: Google penaliza el relleno.
"""

# (es, en, fr, pt, de, it, ru)
TEXTOS_BUSQUEDAS = {
    # ——— Inicio ———
    'sec_titulo': (
        'Rent car en Santiago: carros, jeepetas y vans',
        'Rent a car in Santiago, Dominican Republic, near STI airport',
        'Louer une voiture à Santiago, République dominicaine',
        'Alugar carro em Santiago, República Dominicana',
        'Auto mieten in Santiago, Dominikanische Republik',
        'Autonoleggio a Santiago, Repubblica Dominicana',
        'Прокат авто в Сантьяго, Доминикана',
    ),
    'sec_buscas': (
        '¿Buscas un rent car en Santiago de los Caballeros? En {empresa} tienes renta de vehículos por día desde USD$ {precio}. Le digas rent a car, renta car o alquiler de coches, aquí eliges tu carro en la web o por WhatsApp.',
        'Looking for rental cars in Santiago de los Caballeros? At {empresa} you can rent a vehicle by the day from USD$ {precio}. Whether you call it car rental or car hire, choose your car on the website or via WhatsApp.',
        'Vous cherchez une location auto à Santiago de los Caballeros ? Chez {empresa}, louez un véhicule à la journée dès {precio} USD. Choisissez votre voiture de location sur le site ou par WhatsApp.',
        'Procura uma locadora de carros em Santiago de los Caballeros? Na {empresa} você aluga um veículo por dia a partir de USD$ {precio}. Escolha seu carro no site ou pelo WhatsApp.',
        'Sie suchen einen Leihwagen in Santiago de los Caballeros? Bei {empresa} mieten Sie ein Fahrzeug ab {precio} USD pro Tag. Wählen Sie Ihr Auto auf der Website oder per WhatsApp.',
        'Cerchi una macchina a noleggio a Santiago de los Caballeros? Da {empresa} noleggi un veicolo al giorno da {precio} USD. Scegli la tua auto sul sito o via WhatsApp.',
        'Ищете, где взять машину напрокат в Сантьяго-де-лос-Кабальерос? В {empresa} аренда машины стоит от {precio} USD в день. Выберите автомобиль на сайте или в WhatsApp.',
    ),

    # ——— Flota ———
    'flota_texto': (
        'Renta de autos en Santiago de los Caballeros con el precio por día a la vista. Compara sedanes, jeepetas, vans y camionetas, mira qué días están libres y reserva en línea. La renta de carros es por día, y el alquiler de vehículos por varias semanas usa la misma tarifa diaria.',
        'Rental cars in Santiago de los Caballeros with the daily price in plain sight. Compare sedans, SUVs, vans and pickups, check which days are free and book online. Longer rentals use the same daily rate.',
        'Location auto à Santiago de los Caballeros avec le prix par jour affiché. Comparez berlines, SUV, vans et pick-up, consultez les jours libres et réservez en ligne. Le tarif journalier est le même pour plusieurs semaines.',
        'Alugue um carro em Santiago de los Caballeros com o preço por dia à vista. Compare sedãs, SUVs, vans e picapes, veja os dias livres e reserve online. O aluguel por várias semanas usa a mesma tarifa diária.',
        'Autovermietung in Santiago de los Caballeros mit sichtbarem Tagespreis. Vergleichen Sie Limousinen, SUVs, Vans und Pick-ups, prüfen Sie freie Tage und buchen Sie online. Auch für mehrere Wochen gilt derselbe Tagespreis.',
        'Auto a noleggio a Santiago de los Caballeros con il prezzo al giorno in vista. Confronta berline, SUV, van e pick-up, guarda i giorni liberi e prenota online. Per più settimane vale la stessa tariffa giornaliera.',
        'Прокат автомобилей в Сантьяго-де-лос-Кабальерос с понятной ценой за день. Сравните седаны, внедорожники, минивэны и пикапы, проверьте свободные даты и бронируйте онлайн. При аренде на несколько недель действует тот же дневной тариф.',
    ),

    # ——— Aeropuerto ———
    'aer_rentcar': (
        'Rent car en el aeropuerto de Santiago (Cibao, STI)', 'Rent a car at Santiago airport, Dominican Republic (STI)',
        'Louer une voiture à l’aéroport de Santiago (STI)', 'Alugar carro no aeroporto de Santiago (STI)',
        'Auto mieten am Flughafen Santiago (STI)', 'Autonoleggio all’aeroporto di Santiago (STI)',
        'Прокат авто в аэропорту Сантьяго (STI)',
    ),
    'aer_rentcar_txt': (
        'Si buscas un rent car en Santiago cerca del aeropuerto, nuestra oficina está en la ciudad y coordinamos la entrega en la terminal a tu llegada.',
        'If you need a rental car near Santiago airport, our office is in the city and we arrange delivery at the terminal when you land.',
        'Si vous cherchez une location auto près de l’aéroport de Santiago, notre bureau est en ville et nous organisons la livraison au terminal à votre arrivée.',
        'Se você procura um carro para alugar perto do aeroporto de Santiago, nosso escritório fica na cidade e combinamos a entrega no terminal na sua chegada.',
        'Wenn Sie einen Leihwagen nahe dem Flughafen Santiago suchen: Unser Büro ist in der Stadt, und wir vereinbaren die Übergabe am Terminal bei Ihrer Ankunft.',
        'Se cerchi una macchina a noleggio vicino all’aeroporto di Santiago, il nostro ufficio è in città e organizziamo la consegna al terminal al tuo arrivo.',
        'Если вам нужна машина напрокат рядом с аэропортом Сантьяго, наш офис находится в городе, а доставку к терминалу мы согласуем ко времени прилёта.',
    ),

    # ——— Tipos de vehículo (subtítulos) ———
    'sub_suv': (
        'Alquiler de jeepeta en Santiago', 'SUV and jeep rental in Santiago', 'Location de SUV et 4x4 à Santiago', 'Alugar SUV em Santiago',
        'SUV und Geländewagen mieten in Santiago', 'Noleggio SUV e fuoristrada a Santiago', 'Прокат внедорожников и джипов в Сантьяго',
    ),
    'sub_sedan': (
        'Alquiler de carros económicos en Santiago', 'Economy car rental in Santiago', 'Location de voiture économique à Santiago',
        'Aluguel de carro econômico em Santiago', 'Günstige Kleinwagen mieten in Santiago', 'Noleggio auto economiche a Santiago',
        'Прокат недорогих авто в Сантьяго',
    ),
    'sub_van': (
        'Alquiler de minibús y guagua en Santiago', 'Passenger van rental in Santiago', 'Location de minibus à Santiago',
        'Aluguel de van com lugar para o grupo em Santiago', 'Kleinbus mieten in Santiago', 'Noleggio pulmino a Santiago',
        'Прокат микроавтобусов в Сантьяго',
    ),
    'sub_pickup': (
        'Alquiler de camioneta en Santiago', 'Pickup truck rental in Santiago', 'Location de pick-up à Santiago', 'Aluguel de caminhonete em Santiago',
        'Pick-up mieten in Santiago', 'Noleggio pick-up a Santiago', 'Прокат пикапов в Сантьяго',
    ),
    'sub_lujo': (
        'Alquiler de carros de lujo en Santiago', 'Luxury car rental in Santiago, Dominican Republic', 'Location de voiture de luxe à Santiago',
        'Aluguel de carros de luxo em Santiago', 'Luxusauto mieten in Santiago', 'Noleggio auto di lusso a Santiago', 'Прокат люксовых авто в Сантьяго',
    ),

    # ——— Precios ———
    'pre_nav': ('Precios', 'Prices', 'Tarifs', 'Preços', 'Preise', 'Prezzi', 'Цены'),
    'pre_titulo': (
        'Precios de rent car en Santiago de los Caballeros', 'Car rental prices in Santiago, Dominican Republic',
        'Prix de location de voiture à Santiago, République dominicaine', 'Preços de aluguel de carros em Santiago, República Dominicana',
        'Mietwagen-Preise in Santiago, Dominikanische Republik', 'Prezzi noleggio auto a Santiago, Repubblica Dominicana',
        'Цены на аренду авто в Сантьяго, Доминикана',
    ),
    'pre_meta': (
        'Precios de rent car en Santiago desde USD$ {precio} por día. Tarifas de carros, jeepetas, vans y camionetas, y requisitos para rentar un carro.',
        'Car rental prices in Santiago from USD$ {precio} a day. Rates for cars, SUVs, vans and pickups, and what you need to rent a car.',
        'Prix de location de voiture à Santiago dès {precio} USD par jour. Tarifs des berlines, SUV, vans et pick-up, et documents nécessaires.',
        'Preços de aluguel de carros em Santiago a partir de USD$ {precio} por dia. Tarifas de sedãs, SUVs, vans e picapes, e requisitos para alugar.',
        'Mietwagen-Preise in Santiago ab {precio} USD pro Tag. Preise für Limousinen, SUVs, Vans und Pick-ups sowie Mietvoraussetzungen.',
        'Prezzi noleggio auto a Santiago da {precio} USD al giorno. Tariffe per berline, SUV, van e pick-up e requisiti per noleggiare.',
        'Цены на аренду авто в Сантьяго от {precio} USD в день. Тарифы на седаны, внедорожники, минивэны и пикапы, а также условия аренды.',
    ),
    'pre_lead': (
        'Aquí ves cuánto cuesta rentar un carro en Santiago, con el total para 7 y 30 días.',
        'See how much it costs to rent a car in Santiago, with the total for 7 and 30 days.',
        'Voici combien coûte la location d’une voiture à Santiago, avec le total pour 7 et 30 jours.',
        'Veja quanto custa alugar um carro em Santiago, com o total para 7 e 30 dias.',
        'Hier sehen Sie, was ein Mietwagen in Santiago kostet, mit dem Gesamtpreis für 7 und 30 Tage.',
        'Ecco quanto costa noleggiare un’auto a Santiago, con il totale per 7 e 30 giorni.',
        'Здесь указано, сколько стоит аренда авто в Сантьяго, с суммой за 7 и 30 дней.',
    ),
    'pre_barato_titulo': (
        '¿Buscas un rent car barato en Santiago?', 'Looking for a cheap rental car in Santiago?', 'Vous cherchez une location de voiture pas chère ?',
        'Procura aluguel de carro barato em Santiago?', 'Sie suchen einen günstigen Mietwagen?', 'Cerchi un noleggio auto economico a Santiago?',
        'Ищете недорогую аренду авто в Сантьяго?',
    ),
    'pre_barato': (
        'El más económico de nuestra flota es el {vehiculo}, a USD$ {precio} por día.', 'The cheapest in our fleet is the {vehiculo}, at USD$ {precio} a day.',
        'Le moins cher de notre flotte est le {vehiculo}, à {precio} USD par jour.', 'O mais econômico da nossa frota é o {vehiculo}, por USD$ {precio} por dia.',
        'Am günstigsten in unserer Flotte ist der {vehiculo} für {precio} USD pro Tag.', 'Il più economico della nostra flotta è {vehiculo}, a {precio} USD al giorno.',
        'Самый доступный автомобиль в нашем парке — {vehiculo}, {precio} USD в день.',
    ),
    'pre_tipos': (
        'Precios por tipo de vehículo', 'Prices by vehicle type', 'Tarifs par type de véhicule', 'Preços por tipo de veículo',
        'Preise nach Fahrzeugtyp', 'Prezzi per tipo di veicolo', 'Цены по типу автомобиля',
    ),
    'pre_todos': (
        'Precio de cada vehículo', 'Price of each vehicle', 'Prix de chaque véhicule', 'Preço de cada veículo', 'Preis jedes Fahrzeugs',
        'Prezzo di ogni veicolo', 'Цена каждого автомобиля',
    ),
    'pre_desde': ('Desde', 'From', 'Dès', 'A partir de', 'Ab', 'Da', 'От'),
    'pre_por_dia': ('Por día', 'Per day', 'Par jour', 'Por dia', 'Pro Tag', 'Al giorno', 'В день'),
    'pre_7': ('7 días', '7 days', '7 jours', '7 dias', '7 Tage', '7 giorni', '7 дней'),
    'pre_30': ('30 días', '30 days', '30 jours', '30 dias', '30 Tage', '30 giorni', '30 дней'),
    'pre_nota': (
        'Precios en dólares (USD). El total es la tarifa diaria por la cantidad de días. La entrega en aeropuertos se cobra aparte.',
        'Prices in US dollars (USD). The total is the daily rate times the number of days. Airport delivery is charged separately.',
        'Prix en dollars américains (USD). Le total correspond au tarif journalier multiplié par le nombre de jours. La livraison aux aéroports est facturée à part.',
        'Preços em dólares (USD). O total é a tarifa diária vezes o número de dias. A entrega em aeroportos é cobrada à parte.',
        'Preise in US-Dollar (USD). Der Gesamtpreis ist der Tagespreis mal Anzahl der Tage. Die Lieferung zum Flughafen wird extra berechnet.',
        'Prezzi in dollari (USD). Il totale è la tariffa giornaliera per il numero di giorni. La consegna in aeroporto si paga a parte.',
        'Цены в долларах США (USD). Итог — дневной тариф, умноженный на число дней. Доставка в аэропорт оплачивается отдельно.',
    ),
    'pre_requisitos': (
        'Requisitos para rentar un carro en Santiago', 'What you need to rent a car in Santiago', 'Conditions pour louer une voiture à Santiago',
        'Requisitos para alugar um carro em Santiago', 'Voraussetzungen für die Automiete in Santiago', 'Requisiti per noleggiare un’auto a Santiago',
        'Что нужно для аренды авто в Сантьяго',
    ),
    'faq_tarjeta_p': (
        '¿Qué tarjetas aceptan?', 'Which cards do you accept?', 'Quelles cartes acceptez-vous ?', 'Quais cartões vocês aceitam?',
        'Welche Karten akzeptieren Sie?', 'Quali carte accettate?', 'Какие карты вы принимаете?',
    ),
    'faq_tarjeta_r': (
        'Aceptamos todo tipo de tarjetas.', 'We accept all types of cards.', 'Nous acceptons tous les types de cartes.', 'Aceitamos todos os tipos de cartão.',
        'Wir akzeptieren alle Arten von Karten.', 'Accettiamo tutti i tipi di carte.', 'Мы принимаем все виды карт.',
    ),
    'faq_deposito_p': (
        '¿Cuánto es el depósito?', 'How much is the deposit?', 'Quel est le montant de la caution ?', 'Qual é o valor do depósito?',
        'Wie hoch ist die Kaution?', 'A quanto ammonta il deposito?', 'Какой нужен залог?',
    ),
    'faq_deposito_r': (
        'El depósito depende del tipo de vehículo. Te confirmamos el monto por WhatsApp antes de reservar.',
        'The deposit depends on the type of vehicle. We confirm the amount via WhatsApp before you book.',
        'La caution dépend du type de véhicule. Nous vous confirmons le montant par WhatsApp avant la réservation.',
        'O depósito depende do tipo de veículo. Confirmamos o valor pelo WhatsApp antes da reserva.',
        'Die Kaution hängt vom Fahrzeugtyp ab. Den Betrag bestätigen wir vor der Buchung per WhatsApp.',
        'Il deposito dipende dal tipo di veicolo. Ti confermiamo l’importo via WhatsApp prima della prenotazione.',
        'Залог зависит от типа автомобиля. Сумму мы подтвердим в WhatsApp до бронирования.',
    ),
}

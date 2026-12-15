"""Provincias cercanas a Santiago para la página «Rent a car en el Cibao», en los 7 idiomas."""

# (clave, provincia)
ZONAS = (
    ('la_vega', 'La Vega'),
    ('espaillat', 'Espaillat (Moca)'),
    ('puerto_plata', 'Puerto Plata'),
    ('hermanas_mirabal', 'Hermanas Mirabal (Salcedo)'),
    ('duarte', 'Duarte (San Francisco de Macorís)'),
    ('monsenor_nouel', 'Monseñor Nouel (Bonao)'),
    ('sanchez_ramirez', 'Sánchez Ramírez (Cotuí)'),
    ('valverde', 'Valverde (Mao)'),
    ('santiago_rodriguez', 'Santiago Rodríguez (Sabaneta)'),
    ('monte_cristi', 'Monte Cristi'),
    ('dajabon', 'Dajabón'),
    ('maria_trinidad', 'María Trinidad Sánchez (Nagua)'),
    ('samana', 'Samaná'),
)

# (es, en, fr, pt, de, it, ru)
TEXTOS_ZONAS = {
    'zon_titulo': (
        'Rent a car en el Cibao: Santiago y provincias cercanas', 'Car rental in the Cibao: Santiago and nearby provinces',
        'Location de voiture dans le Cibao : Santiago et provinces voisines', 'Aluguel de carros no Cibao: Santiago e províncias próximas',
        'Mietwagen im Cibao: Santiago und Nachbarprovinzen', 'Noleggio auto nel Cibao: Santiago e province vicine',
        'Аренда авто в Сибао: Сантьяго и соседние провинции',
    ),
    'zon_enlace': (
        'Rent a car en el Cibao', 'Car rental in the Cibao', 'Location de voiture dans le Cibao', 'Aluguel de carros no Cibao',
        'Mietwagen im Cibao', 'Noleggio auto nel Cibao', 'Аренда авто в Сибао',
    ),
    'zon_meta': (
        'Rent a car para La Vega, Moca, Puerto Plata, San Francisco de Macorís, Bonao, Mao y todo el Cibao. Desde USD$ {precio} al día en Santiago.',
        'Car rental for La Vega, Moca, Puerto Plata, San Francisco de Macorís, Bonao, Mao and the whole Cibao. From USD$ {precio} a day in Santiago.',
        'Location de voiture pour La Vega, Moca, Puerto Plata, San Francisco de Macorís, Bonao, Mao et tout le Cibao. Dès {precio} USD par jour à Santiago.',
        'Aluguel de carros para La Vega, Moca, Puerto Plata, San Francisco de Macorís, Bonao, Mao e todo o Cibao. A partir de USD$ {precio} por dia em Santiago.',
        'Mietwagen für La Vega, Moca, Puerto Plata, San Francisco de Macorís, Bonao, Mao und den ganzen Cibao. Ab {precio} USD pro Tag in Santiago.',
        'Noleggio auto per La Vega, Moca, Puerto Plata, San Francisco de Macorís, Bonao, Mao e tutto il Cibao. Da {precio} USD al giorno a Santiago.',
        'Аренда авто для поездок в La Vega, Moca, Puerto Plata, San Francisco de Macorís, Bonao, Mao и по всему Сибао. От {precio} USD в день в Сантьяго.',
    ),
    'zon_lead': (
        'Santiago queda en el centro del Cibao. Retira tu vehículo aquí y recorre las provincias de alrededor a tu ritmo.',
        'Santiago is at the center of the Cibao. Pick up your vehicle here and explore the surrounding provinces at your own pace.',
        'Santiago est au centre du Cibao. Retirez votre véhicule ici et parcourez les provinces voisines à votre rythme.',
        'Santiago fica no centro do Cibao. Retire seu veículo aqui e conheça as províncias vizinhas no seu ritmo.',
        'Santiago liegt im Zentrum des Cibao. Holen Sie Ihr Fahrzeug hier ab und erkunden Sie die Nachbarprovinzen in Ihrem Tempo.',
        'Santiago è al centro del Cibao. Ritira qui la tua auto e visita le province vicine con i tuoi tempi.',
        'Сантьяго находится в центре Сибао. Получите автомобиль здесь и путешествуйте по соседним провинциям в своём темпе.',
    ),
    'zon_entrega': (
        '¿Vives o te hospedas en una de estas provincias? Pregúntanos por WhatsApp si podemos llevarte el vehículo y cuánto cuesta.',
        'Live or staying in one of these provinces? Ask us on WhatsApp whether we can bring you the vehicle and how much it costs.',
        'Vous habitez ou séjournez dans l’une de ces provinces ? Demandez-nous par WhatsApp si nous pouvons livrer le véhicule et à quel prix.',
        'Mora ou está hospedado em uma dessas províncias? Pergunte pelo WhatsApp se podemos levar o veículo e quanto custa.',
        'Sie wohnen oder übernachten in einer dieser Provinzen? Fragen Sie per WhatsApp, ob wir das Fahrzeug bringen können und was es kostet.',
        'Vivi o alloggi in una di queste province? Chiedici su WhatsApp se possiamo portarti l’auto e quanto costa.',
        'Живёте или остановились в одной из этих провинций? Спросите в WhatsApp, можем ли мы доставить автомобиль и сколько это стоит.',
    ),
    'zon_lista_titulo': (
        'Provincias a las que puedes ir desde Santiago', 'Provinces you can reach from Santiago', 'Provinces accessibles depuis Santiago',
        'Províncias aonde ir a partir de Santiago', 'Von Santiago erreichbare Provinzen', 'Province raggiungibili da Santiago',
        'Провинции, куда можно поехать из Сантьяго',
    ),
    'zona_la_vega': (
        'Jarabacoa y sus saltos de agua, las montañas de Constanza y el Santo Cerro.', 'Jarabacoa and its waterfalls, the mountains of Constanza and Santo Cerro.',
        'Jarabacoa et ses cascades, les montagnes de Constanza et le Santo Cerro.', 'Jarabacoa e suas cachoeiras, as montanhas de Constanza e o Santo Cerro.',
        'Jarabacoa mit seinen Wasserfällen, die Berge von Constanza und der Santo Cerro.', 'Jarabacoa e le sue cascate, le montagne di Constanza e il Santo Cerro.',
        'Харабакоа с водопадами, горы Констансы и холм Санто-Серро.',
    ),
    'zona_espaillat': (
        'Moca, los ríos de Jamao al Norte y la costa de Gaspar Hernández.', 'Moca, the rivers of Jamao al Norte and the coast at Gaspar Hernández.',
        'Moca, les rivières de Jamao al Norte et la côte de Gaspar Hernández.', 'Moca, os rios de Jamao al Norte e o litoral de Gaspar Hernández.',
        'Moca, die Flüsse von Jamao al Norte und die Küste bei Gaspar Hernández.', 'Moca, i fiumi di Jamao al Norte e la costa di Gaspar Hernández.',
        'Мока, реки Хамао-аль-Норте и побережье Гаспар-Эрнандес.',
    ),
    'zona_puerto_plata': (
        'El teleférico, los 27 Charcos de Damajagua, Sosúa y Cabarete.', 'The cable car, the 27 Charcos de Damajagua waterfalls, Sosúa and Cabarete.',
        'Le téléphérique, les 27 cascades de Damajagua, Sosúa et Cabarete.', 'O teleférico, as 27 cachoeiras de Damajagua, Sosúa e Cabarete.',
        'Die Seilbahn, die 27 Wasserfälle von Damajagua, Sosúa und Cabarete.', 'La funivia, le 27 cascate di Damajagua, Sosúa e Cabarete.',
        'Канатная дорога, 27 водопадов Дамахагуа, Сосуа и Кабарете.',
    ),
    'zona_hermanas_mirabal': (
        'La Casa Museo Hermanas Mirabal y los murales de Salcedo.', 'The Mirabal Sisters House Museum and the murals of Salcedo.',
        'La maison-musée des sœurs Mirabal et les fresques de Salcedo.', 'A Casa Museu das Irmãs Mirabal e os murais de Salcedo.',
        'Das Museum der Schwestern Mirabal und die Wandbilder von Salcedo.', 'La casa museo delle sorelle Mirabal e i murales di Salcedo.',
        'Дом-музей сестёр Мирабаль и муралы Сальседо.',
    ),
    'zona_duarte': (
        'San Francisco de Macorís y las fincas de cacao.', 'San Francisco de Macorís and its cocoa farms.', 'San Francisco de Macorís et ses plantations de cacao.',
        'San Francisco de Macorís e as fazendas de cacau.', 'San Francisco de Macorís und die Kakaoplantagen.', 'San Francisco de Macorís e le piantagioni di cacao.',
        'Сан-Франсиско-де-Макорис и плантации какао.',
    ),
    'zona_monsenor_nouel': (
        'Bonao y sus ríos, a mitad de camino hacia Santo Domingo.', 'Bonao and its rivers, on the way to Santo Domingo.', 'Bonao et ses rivières, sur la route de Saint-Domingue.',
        'Bonao e seus rios, no caminho para Santo Domingo.', 'Bonao und seine Flüsse, auf dem Weg nach Santo Domingo.', 'Bonao e i suoi fiumi, sulla strada per Santo Domingo.',
        'Бонао и его реки, по дороге в Санто-Доминго.',
    ),
    'zona_sanchez_ramirez': (
        'Cotuí y la presa de Hatillo.', 'Cotuí and the Hatillo reservoir.', 'Cotuí et le lac de barrage de Hatillo.', 'Cotuí e a represa de Hatillo.',
        'Cotuí und der Hatillo-Stausee.', 'Cotuí e il lago della diga di Hatillo.', 'Котуи и водохранилище Атильо.',
    ),
    'zona_valverde': (
        'Mao y Esperanza, en la ruta hacia la Línea Noroeste.', 'Mao and Esperanza, on the road to the northwest.', 'Mao et Esperanza, sur la route du nord-ouest.',
        'Mao e Esperanza, no caminho para o noroeste.', 'Mao und Esperanza, an der Straße nach Nordwesten.', 'Mao ed Esperanza, sulla strada per il nord-ovest.',
        'Мао и Эсперанса, по дороге на северо-запад.',
    ),
    'zona_santiago_rodriguez': (
        'San Ignacio de Sabaneta y el campo al pie de la Cordillera Central.', 'San Ignacio de Sabaneta and the countryside below the Central Range.',
        'San Ignacio de Sabaneta et la campagne au pied de la Cordillère centrale.', 'San Ignacio de Sabaneta e o campo ao pé da Cordilheira Central.',
        'San Ignacio de Sabaneta und das Land am Fuß der Zentralkordillere.', 'San Ignacio de Sabaneta e la campagna ai piedi della Cordigliera Centrale.',
        'Сан-Игнасио-де-Сабанета и сельская местность у подножия Центральной Кордильеры.',
    ),
    'zona_monte_cristi': (
        'El Morro, sus playas y las salinas.', 'El Morro, its beaches and the salt flats.', 'El Morro, ses plages et les salines.', 'El Morro, suas praias e as salinas.',
        'El Morro, seine Strände und die Salinen.', 'El Morro, le sue spiagge e le saline.', 'Эль-Морро, пляжи и соляные поля.',
    ),
    'zona_dajabon': (
        'El mercado fronterizo y los balnearios de Loma de Cabrera.', 'The border market and the natural pools of Loma de Cabrera.',
        'Le marché frontalier et les baignades de Loma de Cabrera.', 'O mercado da fronteira e os balneários de Loma de Cabrera.',
        'Der Grenzmarkt und die Badestellen von Loma de Cabrera.', 'Il mercato di confine e le piscine naturali di Loma de Cabrera.',
        'Приграничный рынок и природные купальни Лома-де-Кабрера.',
    ),
    'zona_maria_trinidad': (
        'Nagua, la Laguna Gri-Gri en Río San Juan y las playas de Cabrera.', 'Nagua, Gri-Gri Lagoon in Río San Juan and the beaches of Cabrera.',
        'Nagua, la lagune Gri-Gri à Río San Juan et les plages de Cabrera.', 'Nagua, a Laguna Gri-Gri em Río San Juan e as praias de Cabrera.',
        'Nagua, die Lagune Gri-Gri in Río San Juan und die Strände von Cabrera.', 'Nagua, la laguna Gri-Gri a Río San Juan e le spiagge di Cabrera.',
        'Нагуа, лагуна Гри-Гри в Рио-Сан-Хуане и пляжи Кабреры.',
    ),
    'zona_samana': (
        'Las Terrenas, el salto El Limón y, de enero a marzo, las ballenas jorobadas.', 'Las Terrenas, El Limón waterfall and, from January to March, humpback whales.',
        'Las Terrenas, la cascade El Limón et, de janvier à mars, les baleines à bosse.', 'Las Terrenas, a cachoeira El Limón e, de janeiro a março, as baleias-jubarte.',
        'Las Terrenas, der Wasserfall El Limón und von Januar bis März die Buckelwale.', 'Las Terrenas, la cascata El Limón e, da gennaio a marzo, le megattere.',
        'Лас-Терренас, водопад Эль-Лимон и горбатые киты с января по март.',
    ),
}

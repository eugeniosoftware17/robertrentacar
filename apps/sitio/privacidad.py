"""Política de privacidad en los 7 idiomas.

Describe lo que el sistema hace de verdad. Si se agrega un dato al formulario de
reserva, otro servicio externo o cookies nuevas, hay que actualizar el texto y la fecha.
"""
from datetime import date

ACTUALIZADA = date(2026, 12, 16)

# Cada sección usa dos textos: pri_<clave>_titulo y pri_<clave>.
SECCIONES = ('datos', 'uso', 'terceros', 'cookies', 'tiempo', 'derechos')

# (es, en, fr, pt, de, it, ru)
TEXTOS_PRIVACIDAD = {
    'pri_titulo': (
        'Política de privacidad', 'Privacy policy', 'Politique de confidentialité', 'Política de privacidade',
        'Datenschutzerklärung', 'Informativa sulla privacy', 'Политика конфиденциальности',
    ),
    'pri_meta': (
        'Qué datos personales pedimos al reservar un vehículo, para qué los usamos y cómo puedes consultarlos, corregirlos o borrarlos.',
        'What personal data we ask for when you book a vehicle, what we use it for and how you can access, correct or delete it.',
        'Quelles données personnelles nous demandons lors d’une réservation, pourquoi, et comment les consulter, les corriger ou les supprimer.',
        'Quais dados pessoais pedimos ao reservar um veículo, para que os usamos e como você pode consultá-los, corrigi-los ou apagá-los.',
        'Welche personenbezogenen Daten wir bei einer Buchung erheben, wofür wir sie nutzen und wie Sie sie einsehen, berichtigen oder löschen.',
        'Quali dati personali chiediamo quando prenoti un veicolo, per cosa li usiamo e come puoi consultarli, correggerli o cancellarli.',
        'Какие персональные данные мы запрашиваем при бронировании, для чего их используем и как их получить, исправить или удалить.',
    ),
    'pri_actualizada': (
        'Última actualización:', 'Last updated:', 'Dernière mise à jour :', 'Última atualização:', 'Letzte Aktualisierung:',
        'Ultimo aggiornamento:', 'Последнее обновление:',
    ),
    'pri_intro': (
        '{empresa} es responsable de los datos personales que nos das en este sitio. Los tratamos según la Ley 172-13 de la República Dominicana sobre protección de datos personales.',
        '{empresa} is responsible for the personal data you give us on this site. We handle it under Law 172-13 of the Dominican Republic on the protection of personal data.',
        '{empresa} est responsable des données personnelles que vous nous confiez sur ce site. Nous les traitons conformément à la loi 172-13 de la République dominicaine sur la protection des données personnelles.',
        '{empresa} é responsável pelos dados pessoais que você nos fornece neste site. Nós os tratamos conforme a Lei 172-13 da República Dominicana sobre proteção de dados pessoais.',
        '{empresa} ist für die personenbezogenen Daten verantwortlich, die Sie uns auf dieser Website geben. Wir verarbeiten sie nach dem Gesetz 172-13 der Dominikanischen Republik zum Schutz personenbezogener Daten.',
        '{empresa} è responsabile dei dati personali che ci fornisci su questo sito. Li trattiamo secondo la Legge 172-13 della Repubblica Dominicana sulla protezione dei dati personali.',
        '{empresa} отвечает за персональные данные, которые вы передаёте нам на этом сайте. Мы обрабатываем их по Закону 172-13 Доминиканской Республики о защите персональных данных.',
    ),
    'pri_datos_titulo': (
        'Qué datos pedimos', 'What data we ask for', 'Quelles données nous demandons', 'Quais dados pedimos', 'Welche Daten wir erheben',
        'Quali dati chiediamo', 'Какие данные мы запрашиваем',
    ),
    'pri_datos': (
        'Al reservar: nombre, apellido, cédula o pasaporte, teléfono, correo (opcional), número y vencimiento de la licencia, fechas de la renta y las notas que escribas. Si rentas el vehículo, el contrato puede incluir también tu dirección, nacionalidad, ocupación y los datos de un conductor adicional. Además, guardamos fotos o videos del estado del vehículo al entregarlo y devolverlo.',
        'When you book: first and last name, ID or passport, phone, email (optional), driver’s license number and expiry date, rental dates and any notes you write. If you rent the vehicle, the contract may also include your address, nationality, occupation and the details of an additional driver. We also keep photos or videos of the vehicle’s condition at pickup and return.',
        'Lors de la réservation : nom, prénom, pièce d’identité ou passeport, téléphone, e-mail (facultatif), numéro et date d’expiration du permis, dates de location et notes que vous écrivez. Si vous louez le véhicule, le contrat peut aussi inclure votre adresse, votre nationalité, votre profession et les données d’un conducteur supplémentaire. Nous conservons également des photos ou vidéos de l’état du véhicule à la remise et au retour.',
        'Ao reservar: nome, sobrenome, documento de identidade ou passaporte, telefone, e-mail (opcional), número e validade da carteira de motorista, datas do aluguel e as observações que você escrever. Se você alugar o veículo, o contrato também pode incluir seu endereço, nacionalidade, profissão e os dados de um condutor adicional. Também guardamos fotos ou vídeos do estado do veículo na entrega e na devolução.',
        'Bei der Buchung: Vor- und Nachname, Ausweis oder Reisepass, Telefon, E-Mail (freiwillig), Nummer und Ablaufdatum des Führerscheins, Mietdaten und Ihre Anmerkungen. Wenn Sie das Fahrzeug mieten, kann der Vertrag auch Ihre Adresse, Staatsangehörigkeit, Ihren Beruf und die Daten eines zusätzlichen Fahrers enthalten. Außerdem speichern wir Fotos oder Videos vom Zustand des Fahrzeugs bei Übergabe und Rückgabe.',
        'Quando prenoti: nome, cognome, documento d’identità o passaporto, telefono, e-mail (facoltativa), numero e scadenza della patente, date del noleggio e le note che scrivi. Se noleggi il veicolo, il contratto può includere anche indirizzo, nazionalità, professione e i dati di un conducente aggiuntivo. Conserviamo inoltre foto o video dello stato del veicolo alla consegna e alla restituzione.',
        'При бронировании: имя, фамилия, удостоверение личности или паспорт, телефон, эл. почта (необязательно), номер и срок действия водительских прав, даты аренды и ваши примечания. Если вы арендуете автомобиль, в договор могут войти также ваш адрес, гражданство, род занятий и данные дополнительного водителя. Мы также храним фото или видео состояния автомобиля при выдаче и возврате.',
    ),
    'pri_uso_titulo': (
        'Para qué los usamos', 'What we use it for', 'Pourquoi nous les utilisons', 'Para que os usamos', 'Wofür wir sie nutzen',
        'Per cosa li usiamo', 'Для чего мы их используем',
    ),
    'pri_uso': (
        'Para atender tu reserva, preparar el contrato, entregar y recibir el vehículo y comunicarnos contigo. También podemos enviarte correos para pedirte una reseña o mostrarte nuestros vehículos; puedes pedir en cualquier momento que dejemos de hacerlo.',
        'To handle your booking, prepare the contract, hand over and receive the vehicle and contact you. We may also email you to ask for a review or show you our vehicles; you can ask us to stop at any time.',
        'Pour traiter votre réservation, préparer le contrat, remettre et récupérer le véhicule et vous contacter. Nous pouvons aussi vous envoyer des e-mails pour vous demander un avis ou vous présenter nos véhicules ; vous pouvez nous demander d’arrêter à tout moment.',
        'Para atender sua reserva, preparar o contrato, entregar e receber o veículo e falar com você. Também podemos enviar e-mails para pedir uma avaliação ou mostrar nossos veículos; você pode pedir que paremos a qualquer momento.',
        'Um Ihre Buchung zu bearbeiten, den Vertrag vorzubereiten, das Fahrzeug zu übergeben und zurückzunehmen und Sie zu kontaktieren. Wir können Ihnen auch E-Mails senden, um Sie um eine Bewertung zu bitten oder unsere Fahrzeuge vorzustellen; Sie können dem jederzeit widersprechen.',
        'Per gestire la prenotazione, preparare il contratto, consegnare e ritirare il veicolo e contattarti. Possiamo anche inviarti e-mail per chiederti una recensione o mostrarti i nostri veicoli; puoi chiederci di smettere in qualsiasi momento.',
        'Чтобы обработать бронирование, подготовить договор, выдать и принять автомобиль и связаться с вами. Мы также можем присылать письма с просьбой оставить отзыв или с предложением наших автомобилей; вы можете отказаться от них в любой момент.',
    ),
    'pri_terceros_titulo': (
        'Con quién los compartimos', 'Who we share it with', 'Avec qui nous les partageons', 'Com quem os compartilhamos',
        'An wen wir sie weitergeben', 'Con chi li condividiamo', 'Кому мы их передаём',
    ),
    'pri_terceros': (
        'No vendemos tus datos. Solo los manejan los proveedores que hacen funcionar el sitio y el correo, y las autoridades cuando la ley lo exige. Si nos escribes por WhatsApp o redes sociales, también se aplican las políticas de esos servicios.',
        'We do not sell your data. It is only handled by the providers that run our website and email, and by the authorities when the law requires it. If you write to us on WhatsApp or social media, the policies of those services also apply.',
        'Nous ne vendons pas vos données. Elles ne sont traitées que par les prestataires qui font fonctionner le site et l’e-mail, et par les autorités lorsque la loi l’exige. Si vous nous écrivez par WhatsApp ou sur les réseaux sociaux, les politiques de ces services s’appliquent aussi.',
        'Não vendemos seus dados. Eles são tratados apenas pelos fornecedores que mantêm o site e o e-mail, e pelas autoridades quando a lei exige. Se você nos escrever pelo WhatsApp ou pelas redes sociais, também se aplicam as políticas desses serviços.',
        'Wir verkaufen Ihre Daten nicht. Zugriff haben nur die Anbieter, die Website und E-Mail betreiben, sowie Behörden, wenn das Gesetz es verlangt. Wenn Sie uns über WhatsApp oder soziale Netzwerke schreiben, gelten auch die Richtlinien dieser Dienste.',
        'Non vendiamo i tuoi dati. Li trattano solo i fornitori che fanno funzionare il sito e la posta elettronica, e le autorità quando la legge lo richiede. Se ci scrivi su WhatsApp o sui social, si applicano anche le politiche di quei servizi.',
        'Мы не продаём ваши данные. К ним имеют доступ только поставщики, обеспечивающие работу сайта и почты, а также органы власти, если этого требует закон. Если вы пишете нам в WhatsApp или соцсетях, действуют и правила этих сервисов.',
    ),
    'pri_cookies_titulo': (
        'Cookies y estadísticas', 'Cookies and statistics', 'Cookies et statistiques', 'Cookies e estatísticas', 'Cookies und Statistik',
        'Cookie e statistiche', 'Cookie и статистика',
    ),
    'pri_cookies': (
        'Usamos una cookie de seguridad para proteger el formulario de reserva y Google Analytics para saber cuántas personas visitan el sitio y qué páginas ven. Puedes bloquear o borrar las cookies en tu navegador; sin la de seguridad no podrás enviar el formulario, pero sí reservar por WhatsApp.',
        'We use a security cookie to protect the booking form, and Google Analytics to learn how many people visit the site and which pages they see. You can block or delete cookies in your browser; without the security one you cannot send the form, but you can still book via WhatsApp.',
        'Nous utilisons un cookie de sécurité pour protéger le formulaire de réservation, et Google Analytics pour savoir combien de personnes visitent le site et quelles pages elles consultent. Vous pouvez bloquer ou supprimer les cookies dans votre navigateur ; sans celui de sécurité, vous ne pourrez pas envoyer le formulaire, mais vous pourrez réserver par WhatsApp.',
        'Usamos um cookie de segurança para proteger o formulário de reserva e o Google Analytics para saber quantas pessoas visitam o site e quais páginas veem. Você pode bloquear ou apagar os cookies no navegador; sem o de segurança não poderá enviar o formulário, mas poderá reservar pelo WhatsApp.',
        'Wir verwenden ein Sicherheits-Cookie zum Schutz des Buchungsformulars und Google Analytics, um zu erfahren, wie viele Personen die Website besuchen und welche Seiten sie ansehen. Sie können Cookies im Browser blockieren oder löschen; ohne das Sicherheits-Cookie lässt sich das Formular nicht senden, Sie können aber per WhatsApp buchen.',
        'Usiamo un cookie di sicurezza per proteggere il modulo di prenotazione e Google Analytics per sapere quante persone visitano il sito e quali pagine vedono. Puoi bloccare o cancellare i cookie nel browser; senza quello di sicurezza non potrai inviare il modulo, ma potrai prenotare su WhatsApp.',
        'Мы используем защитный cookie для формы бронирования и Google Analytics, чтобы знать, сколько людей посещает сайт и какие страницы они смотрят. Вы можете заблокировать или удалить cookie в браузере; без защитного cookie форму отправить нельзя, но можно забронировать через WhatsApp.',
    ),
    'pri_tiempo_titulo': (
        'Cuánto tiempo los guardamos', 'How long we keep it', 'Combien de temps nous les conservons', 'Por quanto tempo os guardamos',
        'Wie lange wir sie speichern', 'Per quanto tempo li conserviamo', 'Сколько мы их храним',
    ),
    'pri_tiempo': (
        'El tiempo necesario para atender tu reserva, cumplir el contrato y las obligaciones legales, y resolver cualquier reclamo.',
        'As long as needed to handle your booking, fulfill the contract and legal obligations, and resolve any claim.',
        'Le temps nécessaire pour traiter votre réservation, respecter le contrat et les obligations légales, et résoudre toute réclamation.',
        'Pelo tempo necessário para atender sua reserva, cumprir o contrato e as obrigações legais e resolver qualquer reclamação.',
        'So lange, wie es für Ihre Buchung, den Vertrag, gesetzliche Pflichten und die Klärung von Ansprüchen nötig ist.',
        'Per il tempo necessario a gestire la prenotazione, rispettare il contratto e gli obblighi di legge e risolvere eventuali reclami.',
        'Столько, сколько нужно для обработки бронирования, исполнения договора и требований закона и разрешения возможных претензий.',
    ),
    'pri_derechos_titulo': (
        'Tus derechos', 'Your rights', 'Vos droits', 'Seus direitos', 'Ihre Rechte', 'I tuoi diritti', 'Ваши права',
    ),
    'pri_derechos': (
        'Puedes pedirnos ver tus datos, corregirlos, borrarlos u oponerte a que los usemos. Contáctanos y te ayudamos; podemos pedirte que confirmes tu identidad. Algunos datos del contrato debemos conservarlos si la ley lo exige.',
        'You can ask us to see, correct or delete your data, or object to our use of it. Contact us and we will help; we may ask you to confirm your identity. We must keep some contract data if the law requires it.',
        'Vous pouvez nous demander de consulter, corriger ou supprimer vos données, ou vous opposer à leur utilisation. Contactez-nous et nous vous aiderons ; nous pouvons vous demander de confirmer votre identité. Certaines données du contrat doivent être conservées si la loi l’exige.',
        'Você pode pedir para ver, corrigir ou apagar seus dados, ou se opor ao uso deles. Fale conosco e ajudaremos; podemos pedir que confirme sua identidade. Alguns dados do contrato devem ser mantidos se a lei exigir.',
        'Sie können Ihre Daten einsehen, berichtigen oder löschen lassen oder ihrer Nutzung widersprechen. Kontaktieren Sie uns, wir helfen Ihnen; eventuell bitten wir Sie, Ihre Identität zu bestätigen. Manche Vertragsdaten müssen wir aufbewahren, wenn das Gesetz es verlangt.',
        'Puoi chiederci di vedere, correggere o cancellare i tuoi dati, oppure opporti al loro uso. Contattaci e ti aiuteremo; potremmo chiederti di confermare la tua identità. Alcuni dati del contratto vanno conservati se la legge lo richiede.',
        'Вы можете запросить свои данные, исправить или удалить их либо возразить против их использования. Свяжитесь с нами, и мы поможем; возможно, мы попросим подтвердить вашу личность. Некоторые данные договора мы обязаны хранить, если этого требует закон.',
    ),
    'pri_formulario': (
        'Cómo usamos tus datos:', 'How we use your data:', 'Comment nous utilisons vos données :', 'Como usamos seus dados:',
        'So nutzen wir Ihre Daten:', 'Come usiamo i tuoi dati:', 'Как мы используем ваши данные:',
    ),
}

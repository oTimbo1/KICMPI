# zeeland_refinery-wireless_op_zr-seminar_wireless_21-11-2019_0

source:   zeeland_refinery-wireless_op_zr-seminar_wireless_21-11-2019_0.pdf
type:     pdf
pages:    15
language: nl

## Page 1
# Wireless meten op ZR

Theo Smit, E&I Reliability Engineer Process 1

In de rechterbovenhoek staat het logo van Zeeland Refinery, bestaande uit een gestileerde 'Z' in groen en blauw. In de rechteronderhoek staan de logotypes van TOTAL en LUKOIL.

## Page 2
# 1. Inleiding

## Te behandelen
- Wie ben ik/wij
- Waarom wireless HART
- Opbouw dekking ZR
- Huidige installed base
- Wat nog meer als alleen wireless HART
- Toekomst plannen
- Wireless HART versus bv LoRa
- Vragen

## Page 3
# 2. Wie ben ik / Wij

- Theo Smit, 57 jaar. In dienst van TRN/ZR sinds 1-1-1985.
- TRN, sinds 2009 ZR geheten, is in de basis een traditionele atmosferische olie raffinaderij waar in 1985 een conversie eenheid bij is geplaatst. De hydrocracker.
- Tegenwoordig is ZR een joint venture van TOTAL, 55% en Lukoil, 45%.
- Gelegen in het sloe gebied.

De afbeelding toont een satellietfoto van de Zeeland Refinery. Het complex ligt aan de kust, met een havengebied links waar schepen afgemeerd zijn. Er zijn talrijke industriële gebouwen en opslagtanks zichtbaar, verspreid over een groot terrein dat grenst aan landbouwgrond en wegen zoals Europaweg Oost en Wolphaarts weg. De locatie ligt in de buurt van de plaatsen Borsselen en Vlissingen-Oost. Rechts is het water zichtbaar, met een smalle strook zand of kustlijn. In de rechter onderhoek staat het logo van Zeeland Refinery, met daaronder de tekst "A TOTAL AND LUKOIL COMPANY" en de logo's van Total en Lukoil.

## Page 4
3. Waarom wireless HART

- In 2013 werd het plan opgevat om veel pompen van een dubbel seal te voorzien.
- Dit dubbel seal werd in het verleden opgevolgd dmv een manometer door de buiten operator
- Men wilde hier echter een indicatie op DCS van hebben, met een alarm
- Tevens was uitgesproken dat het alarm er een was waar niet direct op gereageerd hoeft te worden
- Uit kosten overweging is er voor gekozen om wireless instrumentatie te installeren
  - Kosten 1m multicore grondkabel leggen: €250,--
  - Er waren meerdere multicores nodig van meer dan 200 m. Per kabel leggen > €50.000
  - En dan alle singles nog
  - Basis set wireless HART €5.000. De transmitters zijn wel wat duurder dan de standaard.
  - We konden gebruik maken van een bestaand glasvezel netwerk, dit is erg belangrijk
  - Totale kosten besparing per instrument daardoor ca 70% (wireless t.o.v. bedraad)
- ZR gebruikt wireless HART uitsluitend voor indicatie en trending en voor alarmen waar niet direct een reactie voor nodig is (Warning)
- Waarom Wireless HART van Emerson:
  - Van begin af aan zijn onze fabrieken uitgerust met Rosemount (Emerson) metingen. Toen de wireless techniek zijn intrede deed is voor Emerson en dus Wireless HART gekozen en niet voor bv ISA 100.

## Page 5
4. Opbouw dekking ZR

ZR heeft nu 10 geïnstalleerde gateways en daarmee een raffinaderij wijde dekking.

De afbeelding is een plattegrond van de raffinaderij met tien gebieden die zijn aangeduid met nummers van 1 tot en met 10. De gebieden zijn in verschillende kleuren weergegeven: oranje, groen en blauw. Het gebied met nummer 1 is oranje en bevindt zich bovenaan het diagram. Het gebied met nummer 2 is oranje en ligt onderaan links. Het gebied met nummer 3 is oranje en ligt onderaan links, naast gebied 2. Het gebied met nummer 4 is groen en bevindt zich in het midden van het diagram. Het gebied met nummer 5 is groen en ligt naast gebied 4. Het gebied met nummer 6 is groen en ligt rechts van gebied 5. Het gebied met nummer 7 is blauw en bevindt zich rechtsboven in het diagram. Het gebied met nummer 8 is blauw en bevindt zich rechts van gebied 7. Het gebied met nummer 9 is blauw en bevindt zich links van gebied 8. Het gebied met nummer 10 is blauw en bevindt zich bovenaan in het midden van het diagram. De plattegrond toont ook verschillende pijpleidingen en installaties binnen de raffinaderij. In de linkeronderhoek staat de tekst "VAN CITTERSHAVEN".

## Page 6
# 5. Huidige installed base

- Ongeveer 250 metingen
- 1 gateway begint vol te raken, deze gaat gesplitst worden (er kunnen tot 100 instrumenten via 1 Gateway in lage update frequentie, deze gateway heeft instrumenten met hoge update frequenties)
- Type metingen, allen via Emerson
  - Druk
  - Verschil druk
  - Trilvork
  - Temperatuur
  - Corosie metingen
  - Wanddikte metingen
  - Ultra soon
  - Vibratie
- Type metingen buitenom Emerson is nog niet gelukt om deze in het netwerk te krijgen. Worden niet ingelezen. Protocol dichtgetimmerd?

## Page 7
6. Praktische omgang met Emerson wireless HART

- Het programmeren/configureren is eenvoudig, kan evt met een hand-held communicator
- Emerson heeft diverse software applicaties. Welke op zich wel werken, maar bugs vertonen
- Oplossing is niet direct voorhanden waardoor je niet tot een volledige uitbating van de mogelijkheden komt.
- ZR heeft (nog) geen infrastructuur om HART signalen in zijn DCS in te lezen. Ook hierdoor kun je niet van alle features gebruik maken.
- Wij maken op het beeldscherm voor operations geen onderscheid tussen bedrade en wireless metingen.
- Binnen 4 uur na plaatsing kan een instrument live staan op het DCS.
- Punt van aandacht is/wordt het cyber security verhaal: hoe houden we kwaadwillenden buiten?

## Page 8
6. Wat heeft ZR nog meer als alleen wireless HART

- Uptime, machine monitoring via 4g en de cloud
- Een applicatie om blinden te registreren, Blind-it in 4g
- Een plant dekkend wifi netwerk is in ontwikkeling, operators/technicians gaan dan met Ex tablet de fabrieken in
- De Rotating groep heeft een aantal bluetooth sensoren, die met de telefoon uit te lezen zijn, op test

## Page 9
7. Toekomst plannen

- Gate way splitsen, deze raakt vol
- Veel ultrasoon metingen toevoegen op flare leidingen om flare losses op te sporen
- Machine monitoring
- In het offsites gebied persmanometer van pompen vervangen door wireless pressure gauge
- Corrosie gevoelige delen voorzien van corrosie metingen

## Page 10
8. Wireless HART toekomst

Onze moeder maatschappij, TOTAL, slaat wireless HART over

Zij investeren in LoRa

- Reden, bij wireless ben je geïnteresseerd in de primaire proces value.
- Niet over de staat van de transmitter. Het is maar een trend/ alarm.
- Daarnaast heeft HART een korte reikwijdte, maar wel een grote bandbreedte nodig.
- LoRa heeft een grote reikwijdte, een kleine bandbreedte en stuurt alleen de PV door. Het laat aan de ontvanger over om de waarde in te schatten. De reliability verkrijg je dan door meerdere sensoren te plaatsen.
- Nadeel van LoRa, er zijn nog weinig ATEX sensoren. TOTAL laat deze nu ontwikkelen.

Mijn veronderstelling is dat LoRa de toekomst heeft.

- Overigens zonder dat wireless HART verdwijnt, ze kunnen naast/bij elkaar bestaan.

## Page 11
# Voorbeeld netwerk

De afbeelding toont een voorbeeld van een netwerkconfiguratie binnen een industriële installatie, waarschijnlijk een raffinaderij, zoals aangegeven door het logo in de rechter onderhoek. Het is een plattegrond met diverse pijpleidingen en apparaten, waarbij verschillende punten zijn gemarkeerd met identificatienummers.

De afbeelding bevat meerdere lijnen die de verbindingen tussen deze punten aangeven:
- Groene lijnen: waarschijnlijk actieve of primaire verbindingen.
- Rode gestippelde lijnen: mogelijk reserveverbindingen, alternatieve routes of onactieve verbindingen.

De belangrijkste punten op de afbeelding zijn:
- 831PIT046, 831PIT047, 831PIT048 (bovenaan)
- 201PT276 (in het midden links)
- 202PT017 (rechtsboven)
- W-OM-C-B16-R03 (linksboven)
- W-OM-C-BC16-R04 (midden links)
- W-OM-C-B16 (onderaan)
- W-OM-C-BC16-R03 (rechts onderaan)
- 038UT100 en 038UT101 (rechts onderaan)

Deze punten zijn verbonden via de lijnen zoals beschreven. De afbeelding geeft een overzicht van hoe de verschillende componenten van het netwerk met elkaar zijn verbonden, wat nuttig is voor het begrijpen van de stroomrichting of communicatiepaden binnen het systeem.

Het logo in de rechter onderhoek duidt op de Zeeland Refinery, een bedrijf dat onderdeel is van Total en Lukoil.

## Page 12
9. Vragen?

In het midden van de pagina staat een afbeelding van een hand die duim omhoog houdt, geplaatst binnen een groene cirkel. De afbeelding is licht vervormd en heeft een zachte gloed rondom.

In de rechteronderhoek staat het logo van Zeeland Refinery, met daaronder de tekst "A TOTAL AND LUKOIL COMPANY" en de logo's van Total en Lukoil.

De pagina is genummerd 12 in de linkeronderhoek.

## Page 13
# Reserve sheet

## Achtergrond info

Een technisch plattegrond van een industriële installatie, waarschijnlijk een raffinaderij, met talrijke aanduidingen en lijnen die verschillende punten en verbindingen markeren. De plattegrond is verdeeld in verschillende secties, aangeduid met cirkels en nummers (bijvoorbeeld 10, 11, 12, 13, 14, 15, 16, 17). Er zijn talloze punten aangegeven met codes zoals 200PT101, 201PT285, 201PT286, 201PT287, 201PT288, 201PT289, 201PT270, 201PT271, 201PT274, 201PT276, 201PT277, 201PT278, 201PT279, 201PT280, 201PT281, 201PT282, 201PT283, 201PT284, 201PT285, 201PT286, 201PT287, 201PT288, 201PT289, 201PT290, 201PT291, 201PT292, 201PT293, 201PT294, 201PT295, 201PT296, 201PT297, 201PT298, 201PT299, 201PT300, 201PT301, 201PT302, 201PT303, 201PT304, 201PT305, 201PT306, 201PT307, 201PT308, 201PT309, 201PT310, 201PT311, 201PT312, 201PT313, 201PT314, 201PT315, 201PT316, 201PT317, 201PT318, 201PT319, 201PT320, 201PT321, 201PT322, 201PT323, 201PT324, 201PT325, 201PT326, 201PT327, 201PT328, 201PT329, 201PT330, 201PT331, 201PT332, 201PT333, 201PT334, 201PT335, 201PT336, 201PT337, 201PT338, 201PT339, 201PT340, 201PT341, 201PT342, 201PT343, 201PT344, 201PT345, 201PT346, 201PT347, 201PT348, 201PT349, 201PT350, 201PT351, 201PT352, 201PT353, 201PT354, 201PT355, 201PT356, 201PT357, 201PT358, 201PT359, 201PT360, 201PT361, 201PT362, 201PT363, 201PT364, 201PT365, 201PT366, 201PT367, 201PT368, 201PT369, 201PT370, 201PT371, 201PT372, 201PT373, 201PT374, 201PT375, 201PT376, 201PT377, 201PT378, 201PT379, 201PT380, 201PT381, 201PT382, 201PT383, 201PT384, 201PT385, 201PT386, 201PT387, 201PT388, 201PT389, 201PT390, 201PT391, 201PT392, 201PT393, 201PT394, 201PT395, 201PT396, 201PT397, 201PT398, 201PT399, 201PT400, 201PT401, 201PT402, 201PT403, 201PT404, 201PT405, 201PT406, 201PT407, 201PT408, 201PT409, 201PT410, 201PT411, 201PT412, 201PT413, 201PT414, 201PT415, 201PT416, 201PT417, 201PT418, 201PT419, 201PT420, 201PT421, 201PT422, 201PT423, 201PT424, 201PT425, 201PT426, 201PT427, 201PT428, 201PT429, 201PT430, 201PT431, 201PT432, 201PT433, 201PT434, 201PT435, 201PT436, 201PT437, 201PT438, 201PT439, 201PT440, 201PT441, 201PT442, 201PT443, 201PT444, 201PT445, 201PT446, 201PT447, 201PT448, 201PT449, 201PT450, 201PT451, 201PT452, 201PT453, 201PT454, 201PT455, 201PT456, 201PT457, 201PT458, 201PT459, 201PT460, 201PT461, 201PT462, 201PT463, 201PT464, 201PT465, 201PT466, 201PT467, 201PT468, 201PT469, 201PT470, 201PT471, 201PT472, 201PT473, 201PT474, 201PT475, 201PT476, 201PT477, 201PT478, 201PT

## Page 14
# Reserve sheet

De afbeelding toont een technische tekening van een installatie met diverse componenten en aansluitingen. De tekening is gemaakt in zwart-wit en bevat verschillende labels en aanduidingen.

Op de tekening zijn de volgende elementen zichtbaar:

- Een component met de aanduiding "W-P1-C-BC88" aan de linkerkant.
- Een component met de aanduiding "W-P1-B-BC68-R01" onderaan links.
- Verschillende componenten met de aanduidingen "BC88 spare", "BC88 spare_2", "293PT218", "293PT214", "293PT216", "293PT220", en "221PT260".
- Een component met de aanduiding "261TT021" aan de rechterkant.
- De tekening bevat ook de aanduidingen "UNIT 261 KMU", "UNIT 293 SRU-3", en coördinaten zoals "N.618.50", "E.828.50", en "B.L. N.574.00".

Er zijn groene lijnen die verschillende componenten met elkaar verbinden, wat aangeeft dat er een bepaalde verbinding of stroomrichting is tussen deze elementen. Er is ook een rode gestippelde lijn die vanaf "W-P1-C-BC88" naar "W-P1-B-BC68-R01" loopt.

De tekening is onderdeel van een document van de Zeeland Refinery, een bedrijf dat onderdeel uitmaakt van Total en Lukoil. De pagina is genummerd als 14.

De afbeelding geeft een overzicht van de reservecomponenten en hun aansluitingen binnen het systeem. Het is een technische tekening die gebruikt wordt voor onderhoud en reparatie van de installatie.

## Page 15
# Reserve sheet

## Schema van procesgebieden

Linksboven is een schema te zien van twee procesgebieden: Procesgebied 2 en Procesgebied 1. In Procesgebied 2 zijn de volgende apparaten vermeld: W-P2-B-BC110, W-P2-A-BC59, W-P2-C-BC50, en W-P2-D-BC50. In Procesgebied 1 zijn de volgende apparaten vermeld: W-P1-A-BC20, W-P1-B-BC68, W-P1-C-BC88, en W-P1-C-BC88 (herhaald). Deze apparaten zijn verbonden met een centraal apparaat, 293-PT-220-a, dat ook de tag 293PT220_01 draagt. Van dit centrale apparaat vertrekken lijnen naar meerdere andere apparaten: 261TT021, 071UT631, 071UT630, en 071UT632.

## Gegevensscherm van het apparaat 293PT220_A

Rechtsboven is een scherm te zien met gedetailleerde informatie over het apparaat met tagnaam 293PT220_A. De HART-status is OK. De device ID is 00-1B-1E-11-F0-A5-8D-26-26-06-763411. De onderste waarde van het bereik is -0,500 en de bovenste waarde is 2,000, met een eenheid van bar en een lineaire overdrachtsfunctie. Het laatste join-gebeuren vond plaats op 09/1/19 om 10:29:35, met een totaal van 2 joins. Er is geen service geweigerd en het aantal gebeurtenissen is 0. De padstabiliteit is 100%, de RSSI is -56 dB, en de netwerkvertrouwelijkheid is 100%. De nabijgelegen apparaten zijn W-P1-C-BC88 met een stabiliteit van 65% en BC15 spare met een stabiliteit van 100%.

## Kaart met apparaten

Onderaan is een kaart te zien waarop verschillende apparaten zijn aangegeven. Het apparaat 293-PT-220-a (met tag 293PT220_01) is in het midden van de kaart geplaatst en heeft een beschrijving met de volgende gegevens: Voedingsspanning: 0,00 V, Updatefrequentie: 1800 s, Gemiddelde betrouwbaarheid: 96,47 procent, Apparaatstatus: Goed, Bereik: 76,20 m. Aan dit apparaat zijn apparaten verbonden zoals 293PT220, 221PT260, en 293PT216. De lijnen op de kaart geven de communicatieverbindingen tussen deze apparaten aan.

## Logo

Rechtsonder is het logo van Zeeland Refinery te zien, een joint venture van Total en Lukoil.

---

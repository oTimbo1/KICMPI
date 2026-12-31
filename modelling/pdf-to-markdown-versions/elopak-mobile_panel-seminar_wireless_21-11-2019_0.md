# elopak-mobile_panel-seminar_wireless_21-11-2019_0

source:   elopak-mobile_panel-seminar_wireless_21-11-2019_0.pdf
type:     pdf
pages:    6
language: nl

## Page 1
ELOPAK

Project Engineers
Erik Verlinde, Robin Joos

De afbeelding toont een collage van verschillende beelden gerelateerd aan ELOPAK. In het midden is een foto van twee mannen die een verpakking met de ELOPAK-logo en fruitafbeeldingen vasthouden. Een transparante lijn-tekening van een verpakking is over deze foto gelegd. Rechtsboven is een afbeelding van industriële machines in een fabriek, waaronder een grote cilindrische machine en een kleinere machine met een ventilator. Rechtsonder is een afbeelding van verschillende kleurrijke doppen, waaronder witte, blauwe, groene, oranje en gele doppen, waarvan sommige het ELOPAK-logo dragen.

## Page 2
# Project Upgrade seallijnen

## Project scope:

- Voldoen aan Machinerichtlijn
  - Van Siemens S5 naar Siemens S7 Safety PLC (S7-317F).
  - Ombouw naar drives met “Safe Torque Off” functie
  - Geïntegreerde safety systemen.
  - Gecertificeerde gasstraat volgens SCIOS scope 5.

- Profibus, Profinet real time communicatie.
  - OPC communicatie met Historian en SAP
  - Lessenaar vervangen door een HMI touchscreen.

- Mobile panel voor meer gebruikersgemak.
  - Mobile panel geeft een flexibele bediening.
  - Operator en monteur kunnen de productielijn volledig zelfstandig testen en bedienen.

Datum 21-11-2019 Erik Verlinde, Robin Joos

---

**Afbeelding beschrijving (in Dutch):**

Links op de pagina is een afbeelding van kleurrijke plastic doppen, waaronder een witte dop met het logo "ELOPAK" duidelijk zichtbaar. De achtergrond is lichtgrijs en de afbeelding heeft een rode rand. Het beeld suggereert een industriële of verpakkingssituatie, passend bij het thema van het project.

## Page 3
# Upgrade seallijnen
## Opbouw communicatie PLC installatie

De afbeelding toont een schematische weergave van de communicatie PLC-installatie voor de upgrade van de seallijnen. Het diagram illustreert de verbindingen binnen het Elopak bedrijfsnetwerk. Aan de linkerkant zijn twee Siemens PLC's te zien, die via een groene lijn verbonden zijn met een netwerkswitch. Deze switch is op zijn beurt verbonden met een access point en een HMI (Human Machine Interface) met een scherm dat grafieken en bedieningsknoppen toont. Daarnaast is er een fieldbus gateway MOVI-PLC® aangesloten op een SEW system bus (SBus), die maximaal 8 MOVITRAC® B eenheden ondersteunt. De afbeelding geeft een overzicht van de communicatiearchitectuur binnen het bedrijfsnetwerk.

Datum 21-11-2019 Erik Verlinde, Robin Joos

ELOPAK logo  
Together we make packaging work

## Page 4
# Upgrade seallijnen
## Engineering flexibele besturing

- Voorwaarden mobile wireless panel:
  - Voldoen aan de veiligheidsnormen van de Machinerichtlijn.
    - Hold-to-run knop
    - Twee handenbediening.
  - Profisafe volledig via Wifi, noodstop functioneert altijd.
  - Het kunnen laten draaien van de productielijn op jogsnelheid via het mobile panel
  - Draaiknop voor snelheidsregeling van de productielijn binnen toegestane jogsnelheden
  - Functietoetsen voor vast keuzemogelijkheden.
  - RFID, mobile panel besturing per lijn.
  - Voldoende bereik om langs de gehele productielijn de motoren aan te kunnen sturen.
  - Positioneren van branders en heaters via mobile panel

Keuze:
mobile panel van Siemens met een WIFI draadloze verbinding 2.4Ghz of 5Ghz band.

Datum 21-11-2019 Erik Verlinde, Robin Joos

De afbeelding links toont een mobiel paneel met een scherm en diverse knoppen en bedieningsdelen. Het is een ronde, zwarte apparatuur met een rode noodstopknop bovenaan, een groot centraal scherm en een rij van kleine knoppen onder het scherm. Aan de zijkanten zijn aansluitingen of poorten zichtbaar.

ELOPAK
Together we make packaging work

## Page 5
# Upgrade seallijnen

## Keuze bandbreedte 2.4Ghz of 5Ghz voor Mobile Panel

- In samenwerking met IT afdeling
  - Inventariseren Wifi devices
  - Vaststellen bereik IP adressen
  - Vaststellen beschikbare kanalen
  - Vaststellen band (2,4 GHz of 5 Gz)

- Keuze voor bandbreedte mobile Panel
  - 5Ghz.
  - Minder vrije kanalen maar minder deelnemers op dit netwerk.
  - Ieder mobile panel heeft zijn eigen kanaal.
  - Spreiding per kanaal is aanwezig.

---

**Datum 21-11-2019**  
Erik Verlinde, Robin Joos

*ELOPAK*  
Together we make packaging work

## Page 6
# Upgrade seallijnen

## Lessons Learned

- Antenne in de buurt van het mobile panel bleek vanwege de “kooi van Faraday” extra belangrijk voor onze toepassing.
- RFID niet op een metalen ondergrond monteren.
- Zorg dat er ruimte zit tussen de kanalen zodat overlap voorkomen wordt tussen de kanalen die voor de mobile panels worden gebruikt.
- Profinet is een real time communicatie protocol, het goed afstellen van de juiste cyclustijd is erg belangrijk gebleken.
- Radar signalen hebben in Nederland voorrang op overige wifi signalen. Als er Dynamic Freqution Selection kanalen gebruikt worden (vanaf kanaal 52 t/m 140) en er worden radar signalen gedetecteerd zullen de 5Ghz radio’s van de AP’s tijdelijk worden uitgezet.

> Radar signalen zijn zeer sterk en hebben een lange draaggolf.
> Zorg dat je niet in de buurt van de gereserveerde kanalen voor radar zit.

---

**Datum 21-11-2019**  
Erik Verlinde, Robin Joos

---

*De afbeelding links bovenaan toont een schermopname van een MobilePanel FLS7-5 met een grafiek die een piek in de frequentieband weergeeft. De x-as is gemarkeerd met frequentiekanalen (bijvoorbeeld 132, 136, 140, 149, 153, 157, 161, 16).*

*De afbeelding onderaan toont een diagram van IEEE-kanaalindelingen voor 2.4 GHz en 5 GHz banden, met aanduidingen voor UNII-1, UNII-2, UNII-2-Ext, UNII-3 en ISM. Er is een blauwe omcirkeling rond de frequentieband 5730 tot 5735 MHz, die wordt aangeduid als “Weather Radar”. De tekst in het diagram vermeldt: “In Nederland tot kanaal 140 beschikbaar”.*

*Het logo van ELOPAK staat rechts onderaan met de slogan: “Together we make packaging work”.*

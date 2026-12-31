# basf-sil-event-25-01-18

source:   basf-sil-event-25-01-18.pdf
type:     pdf
pages:    20
language: nl

## Page 1
# Functional Safety Management

KicMPI-bijeenkomst Safety Integrity Level (SIL)

Jan Luyts, BASF Antwerpen nv

Terneuzen, 25 januari 2018

Afbeelding van een industriële installatie

---

## EEN GEZOND BEDRIJF

Afbeelding van een industriële locatie met een oppervlakte van 6 km²  
**6**  
km²

Afbeelding van twee werknemers in een industrieel gebied  
**3.127**  
medewerkers

Afbeelding van een hand die een munt in een spaarvarken stopt  
**ca. 5**  
miljard euro

## Page 2
Nr. 1
in de chemie

358
productieve vestigingen

113.830
medewerkers

57
miljard euro

BASF IN DE WERELD

BASF SIS Approach

North America
FREEPORT
GEISMAR

Europe
ANTWERP
LUDWIGSHAFEN

South America, Africa, Middle East
SÃO PAULO

Asia Pacific
NANJING
SHANGHAI
HONG KONG
KUANTAN
SINGAPORE

Data 2016
> 100 Sites
> 710 Plants
> 18.800 SIF's
> 84.500 Devices

Regionaal hoofdkantoor
Verbund site
Geselecteerde productie locatie

7 25.01.2018/jl Functionele Veiligheidsbeheer

## Page 3
# BASF SIS Approach

Deze pagina toont een diagram dat de verschillende componenten van de BASF SIS (Safety Instrumented System) aanpak weergeeft. Het diagram bestaat uit een aantal blauwe zeshoeken, elk met een specifieke tekst erin:

- **Mandatory SIS Procedure** (Verplichte SIS-procedure)
- **Roles and Responsibilities** (Rol en verantwoordelijkheden)
- **Standard Forms for Specification and Proof Test** (Standaard formulieren voor specificatie en bewijs van test)
- **Continuous Fault Reporting and Analysis** (Continue foutmelding en analyse)
- **Pre-qualified instrumentation based on prior use (GSL)** (Vooraf goedgekeurde instrumentatie op basis van vorige gebruik (GSL))
- **Standard Hardware Structures (Typicals)** (Standaard hardwarestructuren (typische))
- **Standard Software Designs (SPLC Toolkit)** (Standaard softwareontwerpen (SPLC Toolkit))

In het midden van het diagram is een afbeelding van een instrument te zien, met de tekst "Promass E" erop. De zeshoeken zijn op een manier gerangschikt die een netwerk of systeem suggereert.

De pagina bevat ook het BASF-logo in de rechterbenedenhoek, met de slogan "We create chemistry".

---

# BASF SIS Approach

Op deze pagina is een wereldkaart afgebeeld. Op de kaart zijn drie blauwe rechthoeken geplaatst met de volgende tekst:

- **G-P-EI 201M**
- **IEC 61508**
- **IEC 61511**

Er is een grote blauwe pijl getekend die vanaf de rechterkant van de kaart naar links wijst, wat een soort cyclus of stroom suggereert. De wereldkaart zelf heeft een rasterpatroon en toont alle continenten.

De pagina bevat ook het BASF-logo in de rechterbenedenhoek, met de slogan "We create chemistry".

## Page 4
# Management van Functionele Veiligheid & Levenscyclusvereisten

## Analyse

- Gevaar- en risicobeperking
- Toewijzing van veiligheidsfuncties aan beschermingslagen
- Veiligheidsvereisten specificatie voor het SIS

## Implementatie

- Ontwerp en ingenieurswerk van het SIS
- Ontwerp en ontwikkeling van andere risicoreductiemiddelen
- Installatie, inbedrijfstelling en validatie

## Operationele fase

- Operatie en onderhoud
- Modificatie
- Afsluiting

Deze diagram toont de structuur van het veiligheidslevenstijdperk. Aan de linkerkant staat "Beheer van functionele veiligheid en functionele veiligheidsbeoordeling en audit". In het midden staat "Veiligheidslevenstijdstructuur en -planning". Rechts staat "Verificatie".

---

## Projectmilestones

- Start van planning / Conceptuele planning
- SHE Review – Stap 1
- Definitie goedkeuring / Uitgebreide conceptuele planning
- SHE Review – Stap 2
- Autoriteitengesprek
- Toewijzing goedkeuring / Start gedetailleerde planning
- SHE Review – Stap 3
- Installatie
- SHE Review – Stap 4
- Start-up
- Operatie & Onderhoud

## Levenscyclusfase

**Verificatie & Validatie**

- Risicoanalyse (SIL-toewijzing)
- Specificatie
- Ontwerpbeoordeling
- Implementatie
- Fabrieksacceptatietest
- Veiligheidsvalidatie
- Voorstarttest
- Periodieke handmatige test
- Operatie & Onderhoud
- Modificatie

## Werkbladen

- SIF Overzichtslijst
- SIF Specificatiesheet
- Logica-diagram
- SPLC Configuratiesheet
- Technische bladen
- SIF Specificatie
- Testspecificatie
- Plantmodificatiesheet

## Normen

- BASF Globale apparaatnormen
- SPLC Toolkit
- Uitzonderingen op normen
- Typische documenten

## Tools

- BASF Risicomatrix
- w/o SIF Foutregistratie
- Kwantitatieve SIL-evaluatie
- BASF Apparaatgegevens
- Foutanalyse
- SIF Foutregistratie
- Fout

## Ondersteuning

- E&I Testcentrum
- E&I Expertteams
- Fabrikantengegevens
- Openbare data
- NAMUR data
- Operationele ervaring
- Testresultaten

---

© 2012 BASF SE

## Page 5
# Hazard and Risk Analysis

## ANALYSIS
Hazard and Risk Analysis
→ Allocation of safety functions to protection layers
→ Safety requirements specification for the SIS

## IMPLEMENTATION
Design and engineering of SIS
Design and development of other means of risk reduction
Installation, commissioning and validation

## OPERATION
Operation and Maintenance
Modification
Decommissioning

Management of functional safety and functional safety assessment and auditing
Safety life-cycle structure and planning
Verification

---

12 25.01.2018/jl Functional Safety Management

---

# Allocation of safety functions

## ANALYSIS
Hazard and Risk Analysis
→ Allocation of safety functions to protection layers
→ Safety requirements specification for the SIS

## IMPLEMENTATION
Design and engineering of SIS
Design and development of other means of risk reduction
Installation, commissioning and validation

## OPERATION
Operation and Maintenance
Modification
Decommissioning

Management of functional safety and functional safety assessment and auditing
Safety life-cycle structure and planning
Verification

---

### Risk Matrix

| Probability | Severity S1 | Severity S2 | Severity S3 | Severity S4 |
|-------------|-------------|-------------|-------------|-------------|
| P1          | A           | B           | C           | D           |
| P2          | A/B*        | B           | C           | E           |
| P3          | C           | D           | F           | F           |
| P4          | E           | F           | F           | F           |

**Probability:**
- P1: Gebeurd een paar keer per jaar of meer (of)
- P2: Gebeurd in de regel, maar niet vaak (ongeveer eens in 10 jaar)
- P3: Gebeurd bijna nooit, maar is denkbaar (ongeveer eens in 1.000 jaar)
- P4: Gebeurd nooit (minder dan eens per 10.000 jaar)

**Severity (gevolg):**
- S1: Op locatie: Potentieel voor één of meer fatale slachtoffers
- S2: Op locatie: Potentieel voor één of meer ernstige gewonden (onherstelbaar)
- S3: Op locatie: Potentieel voor één of meer lichte gewonden
- S4: Op locatie: Potentieel voor minder ernstige letsel, of onzichtbaar

---

### Risk Class

| Risk Class | Risk Level | Minimum Requirements |
|------------|------------|----------------------|
| A          | Extreme, totally unacceptable risk | Process or design change preferred |
| B          | Very large, unacceptable risk | Process / design change, or one protective measure of SIL 3 equivalent (PSV, SIS, etc.) |
| C          | Large, unacceptable risk | Process / design change, or one protective measure of SIL 2 equivalent (PSV, SIS, etc.) |
| D          | Medium, acceptable risk, which should be further reduced | One monitoring device of high quality with documented testing |
| E          | Small, acceptable risk, which may be further reduced | One monitoring device |
| F          | Very small, acceptable risk | None |

---

13 25.01.2018/jl Functional Safety Management

## Page 6
# Safety Requirements Specifications

## Safety Requirements Specifications
### Faults within Instrumented Installations

**Fault in a SIF**

→ **without effect on a SIF**

→ **With effect on a SIF**

**Safe (active) fault**
- Triggers the protective function unnecessarily
- Plant is sent into a safe state
- Reduces the availability of production

**Dangerous (passive) fault**
- Hinder the protective function in case of demand
- Plant continues to run, even though a shutdown is necessary
- Reduces the process safety

## Page 7
# Veiligheidsvereisten Specificaties
## Fouten binnen Instrumenteerde Installaties

```
Random Hardware Failure
Spontaneuze Breuk
Fouten door veroudering
• Random fouten door natuurlijke factoren

Faulty Safety
Instrumented
Function

Systematische Fouten
Ontwerp Fout
• Onvoldoende specificatie, 
verkeerde ontwikkelingsmethode, 
verkeerd modelleren, 
softwarefout, verkeerde sensorlocatie, ...
Opererende omstandigheden
• Verkeerde apparaatselectie, ...
Interactief fout
• Opererend concept, 
sensorkalibratiefout, 
detector in bypassmodus, ...
```

Waarschuwingsteken

---

16 25.01.2018/jj Functionele Veiligheidsbeheer

---

# Veiligheidsvereisten Specificaties

```
ANALYSE
Hazard and Risk Analysis
Toewijzing van veiligheidsfuncties aan beschermingslagen
Veiligheidsvereisten specificatie voor het SIS

IMPLEMENTATIE
Ontwerp en engineering van SIS
Ontwerp en ontwikkeling van andere middelen voor risicoreductie
Installatie, inbedrijfstelling en validatie

OPERATIE
Operationeel en onderhoud
Modificatie
Decommissie
```

- Basisontwerprichtlijnen voor SIF:
  ▶ SIF's moeten zo eenvoudig mogelijk zijn
  ▶ SIF's mogen niet worden uitgevoerd in het BPCS (bijv. "standaard" DCS)
  ▶ Een breuk op basis van een gevaarlijke fout in een SIF is niet toelaatbaar
  ▶ Een gevaarlijke fout kan niet leiden tot een gevaarlijke situatie
  ▶ Tripfuncties mogen niet automatisch worden gereset nadat de procesvariabele weer naar haar normale waarde is teruggekeerd
  ▶ Wanneer mogelijk, moeten apparaten worden gebruikt die in het geval van een specifieke fout de mogelijkheid hebben om naar een vooraf bepaalde veilige toestand over te gaan
  ▶ Analogewaarden moeten worden gebruikt zoveel mogelijk
  ▶ Maatregelen moeten worden genomen om de online diagnostische dekking te vergroten, bijv. via A-B-kanaalvergelijking voor analoge signalen, signaalplausibiliteitscontroles of andere middelen
  ▶ SIF's en de componenten die deel uitmaken van een SIS (bijv. transmitter, voeding, I/O kaart van een logica-oplosser) moeten duidelijk gemarkeerd zijn

→ Goede Ingenieurspraktijken

---

17 25.01.2018/jj Functionele Veiligheidsbeheer

## Page 8
# Safety Requirements Specifications

- Algemene plantinformatie
- Vereisten van Technologie en Operatie
  - SIF Beschrijving
  - Vereisten van Risicoanalyse
  - Veiligheidsgerelateerde proceswaarden en hun tripgrenzen
  - Veiligheidsgerelateerde procesuitvoer en toegewezen acties
  - Operationele vereisten
    - Handmatige acties of
    - Tijd van ononderbroken werking
    - Reparatietijd
    - ...

*Afbeelding: Een formulier met de titel "Specificatie & Review Form for Safety Instrumented Function (SIF)" van BASF. Het formulier bevat verschillende secties zoals "SIF Technische Gegevens", "Vereisten uit Risicoanalyse" en "Operatieve vereisten". Er zijn velden voor invoer van gegevens, zoals tag nummers, waarden, en tijdspannen. De afbeelding is een schets van een document met een gestructureerde lay-out.*

---

# Safety Requirements Specifications

- Vereisten van Procescontrole / E&I
  - Gedetailleerde functie
  - Vereisten voor diagnostiek
  - Interfaces
  - Speciale vereisten voor sensoren en/of eindelementen op basis van omgevingsomstandigheden of gevraagde betrouwbaarheid/accuratesse
- Regionale vereisten
- Rollen en Verantwoordelijkheden
  - Technologie: Personen die diep betrokken zijn bij het proces en deelneemt aan of de resultaten van de veiligheidsreview kennen
  - E&I: Personen die deelnemen aan of de resultaten van de veiligheidsreview kennen
  - Verantwoordelijkheid voor volledigheid en juistheid van de SIF-vereisten, inclusief wijzigingsaanvraag op basis van de veiligheidsreview
  - Vier-oog-principe

*Afbeelding: Een formulier met de titel "SIF Process Control - E&I" van BASF. Het formulier bevat verschillende secties zoals "Vereisten voor Procescontrole", "Vereisten voor Diagnostiek" en "Interfaces". Er zijn velden voor invoer van gegevens, zoals tag nummers, waarden, en tijdspannen. De afbeelding is een schets van een document met een gestructureerde lay-out.*

## Page 9
# Ontwerp en ingenieurswerk van SIS

## Sensor- en eindcomponentgroepen

De afbeelding toont een schema dat de levenscyclus van functionele veiligheid weergeeft, met fasen zoals Analyse (waaronder risicoanalyse en toewijzing van veiligheidsfuncties), Implementatie (waaronder ontwerp en ingenieurswerk van SIS) en Operationeel (waaronder onderhoud en decommissie). Aan de rechterkant zijn twee diagrammen te zien: een voor Sensor Groups en een voor Final Element Groups. De Sensor Groups worden weergegeven als een lijst met drie groepen, elk met een uniek nummer (1001, 1002, 2003) en een reeks symbolen die waarschijnlijk verschillende sensoren of detectie-eenheden vertegenwoordigen. De Final Element Groups tonen drie schematische weergaven van eindcomponenten, elk met een nummer (1001, 1002) en een label "Block and Bleed", wat suggereert dat deze componenten betrekking hebben op het blokkeren en afvoeren van vloeistoffen of gassen in een veiligheidsstelsel.

---

# Ontwerp en ingenieurswerk van SIS

## SIF Standaard Hardware Structuur

De afbeelding toont weer hetzelfde schema voor de levenscyclus van functionele veiligheid. Aan de rechterkant zijn twee diagrammen te zien: een voor "SIF Standard Hardware Structures" en een voor "Typicals". Het eerste diagram illustreert een Sensor Group en een Final Element Group, met aanduidingen voor "Installing" en "Final y", wat suggereert dat dit een schematische weergave is van de fysieke installatie van sensoren en eindcomponenten in een veiligheidsstelsel. Het tweede diagram, getiteld "Typicals", toont een andere configuratie van een veiligheidsstelsel met verschillende componenten en verbindingen. Onder het tweede diagram staat de opmerking: "Limits of Standard HW Structures have to be taken in to account", wat betekent dat de beperkingen van de standaard hardwarestructuren moeten worden overwogen.

---

20 25.01.2018/jl Functionele Veiligheidsbeheer

21 25.01.2018/jl Functionele Veiligheidsbeheer

## Page 10
# Ontwerp en ingenieurswerk van SIS

## Analyse

- Alleen veldapparatuur of logica-oplossingen die voldoen aan BASF’s “Globale Standaardlijst (GSL) voor Instrumentatie” mogen worden gebruikt voor nieuwe Safety Instrumented Functions.
- Apparatuur die niet op de GSL staat mag alleen worden gebruikt als:
  - Het kan worden aangetoond dat het apparaat bewezen is in gebruik in een chemische installatieomgeving gedurende minstens één jaar vóór de datum van levering aan BASF zonder enige gevaarlijke storing, en
  - De regionale werkgroep verantwoordelijk (bijv. in BASF SE: CoE Instrumentatie, BASF Corporation I&C COE, etc.) voor dat type apparaat heeft goedgekeurd en een risicobeperking is uitgevoerd.
- SPLC’s die werken als logica-oplossing mogen alleen worden gebruikt voor SIS als ze zijn gecertificeerd door een onafhankelijke organisatie (bijv. TUV).

## Ontwerp en ingenieurswerk van SIS – BASF Standaardapparaat

- Test volgens IEC 770 en NE95 in het E&I uitrustingstestcentrum
  - Controle van specificatie (gewenste functies van het apparaat)
  - Controle van invloedrijke factoren (U, T, p, EMC, ...)
  - Belasting/stress tests (bijv. ballkleppen of schakelversterkers 100.000 schakelingen, drukgevoelers 500.000 belastingveranderingen)
- Werkplaatscontrole
- Operationele ervaring (volgens NE130)
  - Periode van één tot twee jaar
  - Evaluatie van gebruik, parameterisatie, storingen

---

*Opmerking: De afbeelding is een schematische weergave van de levenscyclus van functionele veiligheid, met onderdelen zoals Analyse, Implementatie en Operationeel gebruik. Het bevat ook een lijst van vereisten voor het ontwerp en gebruik van SIS-apparatuur volgens BASF-standaarden.*

## Page 11
# Ontwerp en ingenieurswerk van SIS
## BASF Wereldwijde Standaardapparatuurlijst

- Normalisatie van apparatuur en installatiematerialen is een essentiële methode om de E&I-planning, engineering, installatie en onderhoudsactiviteiten te verbeteren.
- Belangrijke voordelen
  - Kosten
  - Voorraad aan reserveonderdelen
  - Kwaliteitszorg
  - Beschikbaarheid
  - Gebruik in veiligheidsinstrumentatiesystemen
  - Centrale documentatie

BASF Wereldwijde Standaardapparatuurlijst (G-S-EI 790)

---

# Ontwerp en ingenieurswerk van SIS
## Wereldwijde Standaardapparatuurlijst voor Logica-oplossers

- SPLC’s of hardwired systemen mogen alleen worden gebruikt voor SIS als ze zijn gecertificeerd volgens IEC 61508 door een onafhankelijke organisatie (bijv. TÜV) en op de BASF Standaardapparatuurlijst staan!

Afbeeldingen van verschillende industriële apparaten en een certificaat van TÜV

---

24 25.01.2018/jj Functionele Veiligheidsbeheer

25 25.01.2018/jj Functionele Veiligheidsbeheer

## Page 12
# Ontwerp en ingenieurswerk van SIS
## Toepassingssoftware

- **BASF-Standaard Softwarestructuren**
  - BASF SPLC-toolkit voor toepassingssoftware
    - Geoptimaliseerd voor gebruik met BASF-standaard hardwarestructuren
  - Parameterisatie in plaats van programmeren
    - Veiligheid en economische efficiëntie

IEC 61511-compliant SIS-toepassingssoftwarebibliotheek met vooraf gedefinieerde functieblokken met geïntegreerde diagnostiek. De bibliotheek is verbonden met meerdere fabrikanten (Manufacturer 1, Manufacturer 2, ..., Manufacturer n).

HIMA-toepassingssoftwarestructuur met verschillende groene en gele blokken die de softwarecomponenten vertegenwoordigen.

Triconex-toepassingssoftwarestructuur met een complexe schakeling van componenten.

---

# Ontwerp en ingenieurswerk van SIS
## Veiligheid en Economische Efficiëntie

- **Niveaus van Integratie (DCS / SIS)**

**GEBRUIKTE PLATFORMEN (INTERFACED)**
- + Afzonderlijke platforms (Veiligheid & Controle)
- + Robuustheid (bijv. cyberdreiging)
- + Onafhankelijkheid van levenscyclus (Migratie)
- - DCS-SIS-interface nodig
- - Verdeelde taken (projectbeheer)

**GEBRUIKTE PLATFORMEN (INTEGRATED)**
- + Vereenvoudigde HMI-integratie / connectiviteit
- + Klein kostenefficiëntie (ontwerpstatioon)
- + Leveranciers van één leverancier
- - Vulnerabiliteit (bijv. cyberaanval op ES, HMI etc.)
- - Afhankelijkheid van DCS levenscyclus
- - Gemeenschappelijke ontwerpstatioon (knelpunt)
- - Hoge complexiteit van SIS-ingenieurswerk in levenscyclus

**GEBRUIKTE PLATFORMEN (COMMON)**
- + Kostenefficiëntie (Controller)
- - Vulnerabiliteit (bijv. cyberaanval op ES, HMI etc.)
- - Afhankelijkheid van DCS levenscyclus
- - Knelpunt door gemeenschappelijke ontwerpstatioon
- - Hoge complexiteit van SIS-ingenieurswerk in levenscyclus
- - Hoge inspanning voor veranderingen in levenscyclus
- - Beschikbaarheid (foutieve DCS-operatie kan plant afsluiten)

---

*Pagina 26 en 27, 25.01.2018/ji, Functionele Veiligheidsbeheer*

## Page 13
# Ontwerp en ingenieurswerk van SIS
## PFD van een veiligheidsgestuurde functie

```
Σ PFD_S + Σ PFD_LS + Σ PFD_A = PFD_SIF
```

Standaard hardwarestructuren (Typicals) die zijn gevalideerd voor SIL2 en SIL3 hardware veiligheidsintegriteitsvereisten.

---

# Installatie, inbedrijfstelling en validatie

- Installatie
- FAT (Factory Acceptance Test)
- SAT (Site Acceptance Test)
- PSAT (Pre Startup Test)
  - Gestapeld test of functiegericht test (Pipe to Pipe)

De afbeelding links toont een overzicht van de veiligheidslevencyclus, met onder andere de fasen Analyse, Implementatie en Operationele fase. De fase 'Installatie, inbedrijfstelling en validatie' is prominent weergegeven als een centrale stap binnen de implementatiefase. Rechts zijn voorbeelden van documenten getoond die gebruikt worden bij de gestapeld test of functiegericht test (Pipe to Pipe).

## Page 14
# Installatie, inbedrijfstelling en validatie

## Analyse
- Risicoanalyse
- Toewijzing van veiligheidsfuncties aan beschermingslagen
- Veiligheidsvereisten specificatie voor het SIS

## Implementatie
- Ontwerp en ingenieurswerk van het SIS
- Ontwerp en ontwikkeling van andere middelen voor risicoreductie
- Installatie, inbedrijfstelling en validatie

## Operationele fase
- Operatie en onderhoud
- Modificatie
- Afsluiting

### SHE Stap 4 Review
- Validatie dat het SIS is gebouwd, geïnstalleerd en getest volgens de SRS
- Testprocedure(s) voor de reguliere bewijsvergadering zijn in plaats
- Veiligheidsadviezen die van toepassing zijn op het SIS zijn opgelost of geïmplementeerd
- Opleiding van medewerkers is voltooid
- Documentatie is volledig voltooid
- Testresultaten zijn gedocumenteerd en ondertekend door BASF SIS Ingenieur en Plant Manager

---

# Operatie en onderhoud

## Analyse
- Risicoanalyse
- Toewijzing van veiligheidsfuncties aan beschermingslagen
- Veiligheidsvereisten specificatie voor het SIS

## Implementatie
- Ontwerp en ingenieurswerk van het SIS
- Ontwerp en ontwikkeling van andere middelen voor risicoreductie
- Installatie, inbedrijfstelling en validatie

## Operationele fase
- Operatie en onderhoud
- Modificatie
- Afsluiting

### Operatie
- Periodieke bewijsvergadering
- Onderhoud
- Test na reparatie
- Test na modificatie

De afbeeldingen aan de rechterkant tonen voorbeelden van documenten die gebruikt worden bij de operatie en onderhoudsfase. Deze documenten bevatten tabellen en velden voor het registreren van testresultaten, onderhoudsactiviteiten en andere relevante informatie.

## Page 15
# Modification

## Diagram: Functional Safety Life Cycle

Een diagram dat de functionele veiligheids levenscyclus weergeeft, verdeeld in drie hoofdsecties: ANALYSIS, IMPLEMENTATION en OPERATION. De sectie ANALYSIS bevat: Hazard and Risk Analysis, Allocation of safety functions to protection layers, en Safety requirements specification for the SIS. De sectie IMPLEMENTATION bevat: Design and engineering of SIS, Design and development of other means of risk reduction, en Installation, commissioning and validation. De sectie OPERATION bevat: Operation and Maintenance, Modification, en Decommissioning. Aan de linkerkant staat een kolom met "Management of functional safety and functional safety assessment and auditing" en "Safety life-cycle structure and planning". Rechts van het diagram staat een kolom met "Verification".

## Types of Modification

- Plant modification / Trip point change / Parameter change

## Plant Modification Sheet Form

- Description of the modification or change
- Reason for the change
- Identified hazards which may be affected
- Analysis of the impact of the modification activity on the SIS

## Additional documentation

- Hard- & software changes, new device data sheets, ...

## Test

- As PSAT but only for the affected SIF part
- If possible use of automatic application software comparison

---

# Decommissioning

## Diagram: Functional Safety Life Cycle

Een diagram dat de functionele veiligheids levenscyclus weergeeft, verdeeld in drie hoofdsecties: ANALYSIS, IMPLEMENTATION en OPERATION. De sectie ANALYSIS bevat: Hazard and Risk Analysis, Allocation of safety functions to protection layers, en Safety requirements specification for the SIS. De sectie IMPLEMENTATION bevat: Design and engineering of SIS, Design and development of other means of risk reduction, en Installation, commissioning and validation. De sectie OPERATION bevat: Operation and Maintenance, Modification, en Decommissioning. Aan de linkerkant staat een kolom met "Management of functional safety and functional safety assessment and auditing" en "Safety life-cycle structure and planning". Rechts van het diagram staat een kolom met "Verification".

## Hazard analysis

- Update of the hazard and risk assessment
- Determination which subsequent safety life cycle phases shall need to be revisited
- Functional safety during the execution of the decommissioning activities
- The impact of decommissioning of a SIS on adjacent operating units and facility services

## The results shall be used to re-implement the relevant requirements including re-verification and re-validation.

## MOC procedure

## Page 16
# Verificatie en Validatie

- Continue inspectie in elke stap van het veiligheidsleven
  → Verificatie
  - For-Eyes-Principe → een persoon die onafhankelijk is van de huidige werkstap
  - Verantwoordelijk: E&I ingenieur, leidinggevende ingenieur, asset- en/of onderhoudsmanager

- Functionele Veiligheidsbeoordeling → Validatie
  - Technisch expert
  - Surveyor
  - Autoriteiten
  - ...

## Projectmilestones

Start van planning/ Conceptuele planning

SHE Review – Stap 1

Definitie goedkeuring/ Ext. concept planning

SHE Review – Stap 2

Autoriteiten gesprek

Goedkeuring aanschaf/ Start detailplanning

SHE Review – Stap 3

Installatie

SHE Review – Stap 4

Start op

Operation & Maintenance

## Levenscyclusfase

Verificatie & Validatie

G-P-EI 201 M Elektrische & Instrumentatie - Kwaliteitscontrole en Plantveiligheid – E&I Veiligheidsconcept

### Werkbladen

- Risicoanalyse (SIL-toewijzing)
- Specificatie
- Ontwerpbeoordeling
- Implementatie
- Factory acceptatie test
- Pre start-up test
- Veiligheidsvalidatie
- Periodieke handmatige test
- Operation & Maintenance
- Modificatie

### Standaarden

- BASF Globale apparaatstandaarden
- SPLC Toolkit
- Uitzondering op standaarden
- Typische ontwerpen

### Tools

- BASF Risico Matrix
- E&I Testcentrum
- E&I Expertteams
- Fabrikantdata
- Openbare data
- Quantitatieve SIL Beoordeling
- BASF Apparaatdata
- NAMUR data
- Foutanalyse
- SIF Foutlogboek
- Fout

### Ondersteuning

- SIF Overzichtslijst
- SIF Specificatieblad
- Logica Diagram
- SPLC Configuratieblad
- Technische bladen
- SIF Specificatie
- Test specificatie
- Plant modificatieblad

Operatieve ervaring
Testresultaten

## Page 17
# Automatiseringssicherheit

## Sicherheit für Sicherheitsinstrumentensysteme

Diagramm: Sicherheitsarchitektur eines SIS-Systems

Das Diagramm zeigt die Architektur eines Sicherheitsinstrumentensystems (SIS). Es ist in zwei Hauptzonen unterteilt:

- **Zone A: Kern-SIS** – Enthält Sensoren, Endgeräte und einen Logiklöser (inkl. I/O).
- **Zone B: Erweitertes SIS** – Enthält zusätzliche Komponenten wie Feld-Eingabepanel/HMI, Engineering Station und AMS Handheld.

Außerdem sind externe Systeme wie PIMS, BPCS/DCS (mit CPU, HMI, ES) sowie die IT-Infrastruktur dargestellt. Die gesamte Struktur wird als „Peripherie“ bezeichnet.

---

# Überwachung und Analyse für SIS

Benutzeroberfläche von NAMUR.smart

Die Abbildung zeigt die Login-Seite der Software „NAMUR.smart“, ein Werkzeug zur Fehleranalyse und Berichterstattung von SIS. Es ist ein Eingabefeld für E-Mail und Passwort vorhanden, sowie eine Option „Passwort vergessen?“. Der Titel der Anwendung lautet „SIS Malfunction Analysis and Reporting Tool“. Die Softwareversion ist 0.3.5 (© 2016).

## Page 18
# Vergelijking van Betrouwbaarheidsgegevens

```
Manufacturer
Data from
• Laboratory
• FMEDA

Malfunction Database
Data from
• Industry Malfunction
Database (NAMUR)

Manufacturer
Data from
• Proven in Use
• Field Return

Public Industry
Database
Data from
• e.g. OREDA Handbook

MTTFd 10.000 - 100 Years     500 - 100 Years     50 - 20 Years
```

---

# SIF Malfunctie Registratie - BASF-concept

```
Informatie
Infobrieven
Speciale acties

Verbetering van
de G-P-EI-201M

Terugmelding
standaardtoestel

NAMUR NE93

Leveranciers

Quality Gate
TC Automation
FR PLT Geräte
FR Sicherheitskonzept

Toestellen-
data

SIL conform
DIN EN 61511

BASF Typicals
G-P-EI-201M

Terugmeldingen

Bedrijf

Storingen

Foutenregistratie
(SMART)

Fouten

Maintenance

Experten
Werkgroepen

Foutenanalyse
```

*Afbeelding: Een foto van een industriële installatie met pijpleidingen en torens, die het bedrijf voorstelt.*

---

38 25.01.2018/jl Functionele Veiligheidsbeheer

39 25.01.2018/jl Functionele Veiligheidsbeheer

## Page 19
# NAMUR.smart to BASF-concept

## Onderzoek naar gevaarlijke fouten

**Willekeurige fouten**
- Verificatie van foutenpercentages λ<sub>DU</sub> (statistiek)
- Verificatie gSDL (Standaardapparatuur)
- Verificatie van BASF Veiligheidsconcept (totaal verlies)

**Systeematische fouten**
- Zwakke puntanalyse
- Verificatie van Testprocedures
- Verificatie van Onderhoudsprocedures

---

## Verdeling van Fouten van Instrumenten

De afbeelding toont een cirkeldiagram dat de verdeling van fouten weergeeft. De grootste sectie, in donkerblauw, is gelabeld als "Veilig". De tweede sectie, in lichtblauw, is gelabeld als "Gevaarlijk". Vanuit de "Gevaarlijke" sectie vertrekken lijnen naar drie categorieën:

1. **Systeematische Ingenieurswerking** – verbonden met "Menselijke en organisatorische factoren".
2. **Systeematische Operaties** – verbonden met "Menselijke en organisatorische factoren".
3. **Willekeurige Hardware** – verbonden met "PFD relevant".

Deze categorieën geven aan waar de oorzaken van gevaarlijke fouten kunnen liggen, met een onderscheid tussen menselijke/organisatorische factoren en hardware die relevant is voor de PFD (Probability of Failure on Demand).

## Page 20
Functional Safety Management

Een illustratie toont een witte 3D-figuur die naast een grote blauwe vraagteken staat, wat symbolisch kan zijn voor onzekerheid of vragen over functionele veiligheidsbeheer. Naast deze illustratie is een diagram van een hexagonale structuur te zien, bestaande uit meerdere hexagonen die verschillende onderdelen van het functionele veiligheidsbeheer vertegenwoordigen. De hexagonen bevatten de volgende tekst:

- Mandatory SIS Procedure
- Roles and Responsibilities
- Standard Forms for Specification and Proof Test
- Continuous Fault Reporting and Analysis
- Pre-qualified instrumentation based on prior use (GSL)
- Standard Hardware Structures (Typicals)
- Standard Software Designs (SPLC Toolkit)

Deze hexagonen zijn geïllustreerd met afbeeldingen die de inhoud van elk onderdeel verduidelijken, zoals schermen, technische tekeningen en softwareinterfacebeelden.

43 25.01.2018/jj Functional Safety Management

We create chemistry

# dow_-_sil_bijeenkomst_25-01-18

source:   dow_-_sil_bijeenkomst_25-01-18.pdf
type:     pdf
pages:    53
language: nl

## Page 1
# SIL bijeenkomst KiC
25 Januari 2018
Biobase

Kees Kaijser
DOW

Jan 2018, KK
PERSONAL AND CONFIDENTIAL
Slide 1

## Page 2
# IEC 61511 in Dow

* Algemeen,
* Waarom,
* IEC 61511 en Dow
* Wat doen we anders of verschillend of.............
* Wat maakt het moeilijk.
* Hebben we oplossingen?

Jan 2018, KK PERSONAL AND CONFIDENTIAL Slide 2

## Page 3
# SIS Life Cycle

## SIS Life Cycle

De afbeelding toont een stroomdiagram van de levenscyclus van een Safety Instrumented System (SIS). Het diagram is opgedeeld in twee hoofdstromen, met een rode omlijning rond de eerste vier fasen die verband houden met LOPA (Layer of Protection Analysis).

### Fase 1: Conceptuele Procesontwerp
De eerste fase is het conceptuele procesontwerp.

### Fase 2: Analyse van Procesgevaarlijkheid
De tweede fase is de analyse van procesgevaarlijkheid. Deze fase is onderdeel van de LOPA-analyse, wat wordt aangegeven door de rode omlijning en het label "LOPA" aan de linkerkant.

### Fase 3: Bepaling van SIS-behoefte
De derde fase is het bepalen van de behoefte aan een SIS.

### Fase 4: Definieer doel-SIL
De vierde fase is het definiëren van het doel-SIL (Safety Integrity Level).

Na deze vier fasen leidt een pijl naar Fase 5: Ontwerp SIS. De stroom verloopt vervolgens naar Fase 6: Installatie SIS, daarna naar Fase 7: Inbedrijfstelling SIS, en vervolgens naar Fase 8: Operatie & Onderhoud SIS.

Uit Fase 8 leidt een pijl terug naar Fase 5, wat aangeeft dat er mogelijk herontwerping of aanpassing van het SIS kan plaatsvinden tijdens de operatie en onderhoudsfase. De stroom eindigt bij Fase 9: Decommissie SIS.

De afbeelding bevat ook een logo van Dow in de rechterbovenhoek, en de tekst "PERSONAL AND CONFIDENTIAL" onderaan het midden. In de linkeronderhoek staat "jan. 2018" en in de rechteronderhoek staat "Slide 3".

## Page 4
# De Laag van Bescherming Analyse

## Laag van Bescherming

| **Beschermings** | **Scenario Definitie** |
|------------------|------------------------|
| **Gat**          | **Beschrijving van Onbegeerde Gevolg** | **LOPA Doel Factor** | **Initiërende Gebeurtenis Factor** | **Aanwakkerende Factor** | **Waarschijnlijkheid van Expositie** |
| **Doel is 0 of minder** | **Scenario en Geval Nummer** | **HELP Voor Gevolg** | **HELP Voor TF** | **HELP Voor Initiërende Gebeurtenis** | **HELP Voor Aanwakkerend** | **HELP Voor POE** |
|                  | Geef een volledige Beschrijving van het onbegeerde gevolg | Lijst chemicaliën en hoeveelheid betrokken | Beschrijf de initiërende gebeurtenis | Noteer de waarschijnlijkheid van ontsteking of toxische aanwakkerende factor. | Beschrijf de voorwaarde van de waarschijnlijkheid van expositie |
|                  | **Veiligheidsanalyse** | | | | |
|                  | **Zakelijke Analyse** | | | | |

## Analyse Werkblad

| **Onafhankelijk? Dus ook alle instrumenten etc.?** | **Onafhankelijke Beschermingslagen** | **Andere veiligheidsgerelateerde beschermingssystemen** |
|----------------------------------------------------|--------------------------------------|--------------------------------------------------------|
| **Plant Integriteit Ontwerp (Mechanische Integriteitsproblemen)** | **BPCS Controle Actie** | **Operator reageert op alarms en geschreven procedures** | **SIS Functie A** | **SIS Functie B** | **Drukverlaagings Apparaat** | **SRPS 1** | **SRPS 2** | **SRPS 3** |
| **PERSOONLIJK EN VERTRUST** |                                                        |                                                        |                                                        |                                                        |                                                        |                                                        |                                                        |

Januari, 2018

## Page 5
# IEC 61511 in Dow

## Beschermlagen Volledig Onafhankelijk?

- Wat als ze op 1 LS liggen?
- Andere Instrumenten voor SIS ?
- Richtlijnen voor control functies ( BPCS )
- Fit for purpose ?
- Bewezen performance ( Prior Use) ?
- Testen ???? 

Jan 2018, KK PERSONAL AND CONFIDENTIAL Slide 5

## Page 6
# IEC 61511 in Dow

## De start van de SIS specificatie (SRS)

**Section 1**
PE/Man Rep enters LOPA process information into Section 1 before leaving SIS WP Step 4.3 (GPM 12.17)

- PE/Man Rep names
- Plant Name and Area
- SIF Number:
  - Computer Type & ID:
  - Required SIL:
- SIF Description
- LOPA Reference
- P&ID References
- HIPS?
  - If yes, enter HIPS Tag No:
- Design Loop Response Time - dLRT (i.e. minimum MART)
  - (units)
- Assumptions & Calculations:
- Allowable SIF Leak Rate
  - (enter amount with units)
- Assumptions & Calculations:
- Sharing Analysis
  - Show your work on the "Sharing Analysis" Tab
    - Is there component sharing within a single Scenario?
      - Go to Sharing Analysis

**PERSONAL AND CONFIDENTIAL**

## Page 7
Section 1
PE/Man Rep enters LOPA process information into Section 1 before leaving SIS WP Step 4.3 (GPM 12.17)

PE/Man Rep names
Joe Manrep & PE Bigwig

Plant name and area
Building 900 Chemical Process

SIF Number:
SIF-411 Computer type & ID: Mod5: A Required SIL: SIL-2

SIF Description
De V-400 hete Dowtherm J voorsupply blokklepels A:DO(045) en B:DO(042) worden gesloten wanneer de inhoudstemperatuur van V-215 groter is dan 100 graden C om een dampafvoer af te voeren of uitrusting te voorkomen die door een verlies van temperatuurcontrole wordt veroorzaakt. De sluiting van de kleppen wordt aangekondigd door A:DC(983) van de SIF-lus A:ALM(394) die is getriggerd.

LOPA Reference
Chemical Process Master LOPA Scenarios 1000.01, 1001.01, 1002.01

P&ID References
B-411-00900

HIPS?
Ja
Als ja, vul HIPS Tag No. in: HIPS-411

Design Loop Response Time - dLRT (i.e. minimum MART)
394.0 Seconden (eenheden)

Assumptions & Calculations:
Gebruik de MART MALR-tab van het RAST-tool wanneer het V-215-DCEP_Decomp uitrusting is geladen, met DOWTHERM J als verwarmingsvloeistof, met een hoge temperatuur instelwaarde van 100 graden C. (zie MART_MALR-tab van dit formulier)

Allowable SIF Leak Rate
0.75 lb/min (voer hoeveelheid met eenheden in)

Assumptions & Calculations:
Gebruik de MART MALR-tab van het RAST-tool wanneer het V-215-DCEP_Decomp uitrusting is geladen, met DOWTHERM J als verwarmingsvloeistof, met een hoge temperatuur instelwaarde van 100 graden C. (zie MART_MALR-tab van dit formulier)

Sharing Analysis
Toon je werk op de "Sharing Analysis" Tab
Is er componentdeling binnen één scenario?
Ja
Ga naar Sharing Analysis

PERSONAL AND CONFIDENTIAL

## Page 8
# IEC 61511 in Dow

Analyse van welke componenten delen?

## Sharing Analysis:
Kopieer LOPA scenario-informatie in de tabel hieronder (pas de tabel aan indien nodig) OF kopieer scenario-informatie en plak direct uit LOPA.

Let op de functies die zijn geïdentificeerd als beschermingslagen in LOPA in de tabel hieronder.

| LOPA credit | Sensors | Final Elements | Logic Solvers | Brief Functional Description |
|-------------|---------|----------------|---------------|------------------------------|
| Initiating Event | | | | |
| BPCS/Alarm #1 Protection | | | | |
| BPCS/Alarm #2 Protection | | | | |
| SIF Function A | | | | |
| SIF Function B | | | | |
| Pressure Relief | | | | |
| Safety Related Protection Systems | | | | |

PERSONAL AND CONFIDENTIAL

## Page 9
# IEC 61511 in Dow

## Sharing Analysis

Toon je werk op de "Sharing Analysis" Tab  
Is er componenten deling binnen een enkele Scenario?

Beschrijf elke Sensor DELING tussen BPCS-IE-Alarm-en/of-SIF, inclusief eventuele enable/disable/compensatie instrumenten:

Beschrijf elke Logic Solver DELING tussen BPCS-IE-Alarm-en/of-SIF:

Beschrijf elke Final Element DELING tussen BPCS-IE-Alarm-en/of-SIF:

## SIF Design Requirements

Sensor Vereiste Accuraatheid voor SIF:  
Business Betrouwbaarheidsvereiste (Foutige trips per 100 jaar):

## Logic Solver Details

Trip Setpoint:

## Final Element Details

Final Element Fail State:

## Additional information

Is handmatige shutdowncapaciteit voor de SIF loop nodig?  
Moet SIS na trip (gevange trip) handmatig worden gereset?

Wordt een Technology SME betrokken om de eindontwerp van de SIF Loop te goedkeuren?

Zijn er speciale vereisten voor de installatie van SIF die overleven na een grote ramp (bijv. brand)?

Zijn er enable/disable/compensatie instrumenten nodig voor dit SIS?

Wordt deze SIF verwacht om in "Low Demand" modus te functioneren (zie opmerking)?

Wat is een aanvaardbare uitvalinterval voor het testen van sensoren?

Wat is een aanvaardbaar uitvalinterval voor het testen van eindcomponenten?

Ja of Nee  
Maanden  
Maanden

PERSONAL AND CONFIDENTIAL

## Page 10
DOW

# Sharing Analysis

Toon je werk op de "Sharing Analysis" Tab

Is er componenten deling binnen een enkele Scenario? Ja

Ga naar Sharing Analysis

Beschrijf elke **Sensor** DELING tussen BPCS-IE-Alarm-en/of-SIF, inclusief eventuele enable/disable/compensatie instrumenten:

Temperatuur-transmitters zijn gedeeld tussen de BPCS IE en de SIL2 SIF loop

Beschrijf elke **Logic Solver** DELING tussen BPCS-IE-Alarm-en/of-SIF:

MODV A is gedeeld tussen de BPCS IE, de BPCS PF, en de SIL2 SIF loop

Beschrijf elke **Final Element** DELING tussen BPCS-IE-Alarm-en/of-SIF:

Geen

# SIF Design Requirements

Sensor vereiste nauwkeurigheid voor SIF: 1.00%

Zakelijke betrouwbaarheidsvereiste (Foutieve trips per 100 jaar): Standaard 97%

# Logic Solver Details

Trip Setpoint 100 Deg C

# Final Element Details

Final Element Fail State Fail Closed

# Additional information

Is handmatige shutdowncapaciteit voor de SIF loop nodig? Nee

Moet SIS handmatig worden gereset na trip (latched trip)? Ja - voor veiligheid

Moet een Technology SME betrokken zijn om de eindontwerp van de SIF Loop te goedkeuren? Ja

Zijn er speciale vereisten voor de installatie van SIF die overleven een grote ramp (bijv. brand)? Nee

Zijn er eventuele enable/disable/compensatie instrumenten nodig voor deze SIS? Nee

Wordt deze SIF verwacht om te functioneren in "Low Demand" modus (zie opmerking)? Laag Aanvraag

Wat is een aanvaardbare uitvalinterval voor het testen van sensoren? 12 Maanden

Wat is een aanvaardbaar uitvalinterval voor het testen van eindcomponenten? 12 Maanden

PERSONAL AND CONFIDENTIAL

## Page 11
# IEC 61511 in Dow

## Berekening van de invloed van Sharing op de totale Risico-reductie

De berekening om de invloed van de Sharing te bepalen op de totale Risico reductie.

### SIS A met BPCS Ctrl I.E.

#### SIS A
| SE       | LS       | FE       |
|----------|----------|----------|
| 5,55E-04 | 2,66E-04 | 2,64E-03 |
| **3,46E-03** |

#### Sharing and/or Common Cause
| SE       | LS   | FE       |
|----------|------|----------|
| 1,30E-05 | N/A  | 1,11E-04 |
| **1,24E-04** |

#### System Failure
| SE       | LS       | FE   |
|----------|----------|------|
| 1,81E-04 | 1,40E-04 | N/A  |
| **3,21E-04** |

### Berekening

- **3,46E-03**
- **+**
- **1,24E-04**
- **= 3,59E-03**

- **3,59E-03**
- **+**
- **3,21E-04**
- **= 3,91E-03**

### Resultaten

- **Total :** 3,91E-03
- **Calc'd IPL :** 2,41

---

Jan 2018, KK  
PERSONAL AND CONFIDENTIAL  
Slide 11

## Page 12
# SIS Life Cycle

## SIS Life Cycle

De afbeelding toont een stroomdiagram van de levenscyclus van een SIS (Safety Instrumented System). De cyclus is verdeeld in negen fasen, die in een bepaalde volgorde worden uitgevoerd, met mogelijk terugkerende stappen voor validatie.

### Fasen

- **Fase 1: Conceptuele procesontwerp**
- **Fase 2: Analyse van procesgevaar**
- **Fase 3: Bepaling van SIS-behoefte**
- **Fase 4: Definieer doel-SIL (Safety Integrity Level)**
- **Fase 5: Ontwerp SIS**
- **Fase 6: Installeer SIS**
- **Fase 7: Kommissie SIS**
- **Fase 8: Bedien & onderhoud SIS**
- **Fase 9: Decommissie SIS**

### Validatie

Er is een blauwe verticale balk met de tekst "Validate SIS" die de fasen 6 en 7 omvat. Dit wijst erop dat deze fasen onderdeel zijn van een validatiefase voor het SIS.

### Stroomlijn

De stroomlijnen tonen de volgorde van de fasen:
- Van Fase 1 naar Fase 2, dan naar Fase 3 en vervolgens naar Fase 4.
- Van Fase 4 gaat de stroom naar Fase 5.
- Van Fase 5 gaat de stroom naar Fase 6, daarna naar Fase 7.
- Van Fase 7 gaat de stroom naar Fase 8, en vervolgens naar Fase 9.
- Er is een terugkerende stroomlijn van Fase 9 terug naar Fase 5, wat suggereert dat na decommissie mogelijk een herontwerp of herinstalleerproces kan plaatsvinden.

### Aanwijzingen

- De tekst "PERSONAL AND CONFIDENTIAL" staat onderaan het diagram.
- De datum "jan. 2018" staat links onderaan.
- De aanduiding "Slide 12" staat rechts onderaan.
- Het logo van "Dow" is in de rechterbovenhoek te zien.

De afbeelding is een presentatieslide en bevat geen andere visuele elementen zoals tabellen of grafieken.

## Page 13
# Relaties tussen beginselen voor verliespreventie

De afbeelding toont een schema dat de relaties weergeeft tussen verschillende beginselen voor verliespreventie (LPP). Bovenaan staat het beginsel LPP 1.8, met de beschrijving “Hazard identification & quantification” (Hazard identificatie en kwantificatie). Vanuit dit beginsel vertrekken drie pijlen naar drie andere beginselen:

- De linkse pijl wijst naar LPP 15.1, met de beschrijving “Instrument Installation” (Instrumentinstallatie).
- De middelste pijl wijst naar LPP 15.2, met de beschrijving “BPCS & ALARM protection layers” (BPCS- en ALARMbeschermingslagen).
- De rechtse pijl wijst naar LPP 15.4, met de beschrijving “SIS protection layers” (SIS-beschermingslagen).

De afbeelding bevat ook een logo van Dow in de rechterbovenhoek en een datum/maand in de linkeronderhoek: “2018-02-06January, 2011”. In de rechteronderhoek staat “Slide 13”.

Het schema illustreert dat het beginsel LPP 1.8 (hazard identificatie en kwantificatie) een voorwaarde is voor de uitvoering van de drie onderstaande beginselen, die allemaal gericht zijn op verschillende lagen van bescherming binnen een procesveiligheidsstelsel.

## Page 14
# IEC 61511 in Dow

## Diagram: Overlapping Circles with Target

Het diagram bestaat uit vier overlappende cirkels, die elk een specifieke component van het systeem beschrijven. In het midden van de cirkels bevindt zich een doelwit met een pijl erin, wat het centrale concept "SIS" (Safety Instrumented System) symboliseert.

De vier cirkels zijn als volgt gelabeld:

- **Fit for Application** (Aanpasbaarheid aan toepassing)
- **Architectural Part (HFT)** (Architectuurdeel (HFT))
- **Systematic Part (SC)** (Systeematische component (SC))
- **Random Part (PFD)** (Willekeurige component (PFD))

Boven het diagram staat een rode, ovale vorm met de tekst "NAMUR". Deze vorm is verbonden met het midden van de cirkels via een lijn, wat suggereert dat NAMUR een centrale rol speelt in de integratie of beoordeling van deze componenten.

## Onderaan de pagina

In de linkeronderhoek staat het logo van WIB (Process Automation Users' Association). In de rechteronderhoek staat het nummer 14, wat waarschijnlijk de pagina-indicator is. Daaronder staat de tekst "PERSONAL AND CONFIDENTIAL".

## Page 15
# IEC 61511 in Dow

## Prior-use Instruments
EMETL G6A-1020-00

- Doel: Een positieve identificatie van instrumenten die worden gebruikt in SIS opstellen.
- Zorgt ervoor dat de geselecteerde apparaten zijn ontworpen, geproduceerd en beheerd voor veiligheids toepassingen en succesvol functioneren in de bedoelde toepassing (bijv. toepassingsgeïnduceerde falen worden meegenomen). Documentatie van conformiteit met IEC 61508 wordt normaal gesproken door de instrumentleverancier verstrekt in de vorm van een “SIL-certificaat” en kan ook een Failure Modes and Effects Analysis (FMEA) rapport bevatten dat is uitgevoerd door een externe instantie zoals Exida of TÜV.
- Soortgelijke manieren worden beschreven in ISA TR84.00.04 Deel 1, Bijlage L of NAMUR aanbeveling NE130 (“Prior-use”-apparaten voor Veiligheid Instrumentele Systemen).

PERSONAL AND CONFIDENTIAL

## Page 16
# IEC 61511 in Dow

## Prior-use Instruments

De afbeelding toont een schema dat de verschillende fasen en vereisten voor instrumenten die vóór de invoering van IEC 61508 zijn gebruikt, beschrijft. Het schema is opgedeeld in twee hoofdscenario’s (Case 1 en Case 2), met een verticale as die onderscheidt tussen fabrikant en gebruiker, en een horizontale as die de verschillende fasen van het proces aangeeft.

### Case 1: zonder IEC 61508

- **Fabrikant**: De fabrikant moet de instrumenten ontwerpen en produceren zonder aan IEC 61508 te voldoen.
- **Gebruiker**: De gebruiker moet de instrumenten conform de basisvereisten van NE95 gebruiken. Daarnaast moet er een veiligheidsanalyse worden uitgevoerd. Verder moet er een operatieperiode van één jaar zijn met 10 apparaten, waarbij de gebruiker ook company-specific fault statistics (bedrijfsspecifieke foutstatistieken) moet bijhouden en rapporteren.

### Case 2: volgens IEC 61508

- **Fabrikant**: De fabrikant moet de instrumenten ontwerpen en produceren volgens IEC 61508.
- **Gebruiker**: De gebruiker moet de instrumenten conform de basisvereisten van NE95 gebruiken. Daarnaast moet er een veiligheidsanalyse worden uitgevoerd. Verder moet er een operatieperiode van half een jaar zijn met 10 apparaten, waarbij de gebruiker ook company-specific fault statistics (bedrijfsspecifieke foutstatistieken) moet bijhouden en rapporteren.

### Milestones

- **Ontwikkeling en productie**: De instrumenten moeten worden ontwikkeld en geproduceerd.
- **Algemene SIL-keuring**: De instrumenten moeten worden gekeurd op algemene SIL (Safety Integrity Level) volgens IEC 61508.
- **Getest als apparaat voor veiligheidssystemen**: De instrumenten moeten worden getest en worden gekeurd als apparaat voor veiligheidssystemen.
- **Veldtest in verschillende toepassingen**: De instrumenten moeten worden getest in het veld in verschillende toepassingen.
- **“Prior use” status (voor de procesindustrie)**: De instrumenten moeten een “prior use” status krijgen voor de procesindustrie.
- **Verificatie van “Prior-use” status**: De “prior use” status moet worden gevalideerd.

De afbeelding bevat ook een logo van Dow in de rechterbovenhoek en een opmerking onderaan dat het document persoonlijk en vertrouwelijk is.

## Page 17
# IEC 61511 in Dow

## Tabel: Overzicht van toegestane apparaten volgens IEC 61511

| Prior Use Evidence Nr. | responsible TRN | Devicetyp | Manufacturer | Modell Nr. | AMSL STATUS | AMSL Database Name | AMSL Description |
|------------------------|-----------------|-----------|--------------|------------|-------------|--------------------|------------------|
| EMETL_xxxx | PLT | Vibrating switch | Endress+Hauser | Soliphant II FTM 50, 51 or 52 | Acceptable | ENDRESS+HAUSER (INSTRUMENTS) SOLIDS (SILO / HOPPERS) - VIBRATING SWITCH - LEVEL MEASUREMENT | |
| EMETL_xxxx | PLT | Vibrating switch | Endress+Hauser | FDL 60 Series w/FTL 670 | Acceptable | ENDRESS+HAUSER (INSTRUMENTS) SWITCHES - VIBRATING - LIQUID (SIS APPLICATIONS) - LEVEL MEASUREMENT | |
| EMETL_xxxx | PLT | Nuclear | Endress+Hauser | Gammapiлот M FMG60 | Acceptable | ENDRESS+HAUSER (INSTRUMENTS) TRANSMITTER - NUCLEAR - LEVEL MEASUREMENT | |
| EMETL_xxxx | PLT | Nuclear | Vega | PROTRAC series 30 | Acceptable | VEGA | TRANSMITTER - NUCLEAR - LEVEL MEASUREMENT |
| EMETL_xxxx | PLT | Free space radar | Endress+Hauser | FMR 50, FMR 51, FMR 52, FMR 53 | Acceptable | ENDRESS+HAUSER (INSTRUMENTS) TRANSMITTER - FREE SPACE RADAR (PROCESS CONTROL) - LEVEL MEASUREMENT | |
| EMETL_xxxx | PLT | Free space radar | Vega | Vegapuls 60 Series | Acceptable | VEGA | TRANSMITTER - FREE SPACE RADAR (PROCESS CONTROL) - LEVEL MEASUREMENT |
| EMETL_xxxx | PLT | Free space radar | Endress+Hauser | Micropilot FMR56, 57 | Acceptable | ENDRESS+HAUSER (INSTRUMENTS) TRANSMITTER - FREE SPACE RADAR - SOLIDS LEVEL MEASUREMENT | |
| EMETL_xxxx | PLT | Free space radar | Vega | Vegapuls 68 | Acceptable | VEGA | TRANSMITTER - FREE SPACE RADAR - SOLIDS LEVEL MEASUREMENT |
| EMETL_xxxx | PLT | Ultrasound | Vega | Vegason 51-56 (602) Series | Acceptable | VEGA | TRANSMITTER - ULTRASONIC - LEVEL MEASUREMENT |
| EMETL_xxxx | PLT | Pressure | Emerson | 3051 series | Acceptable | EMERSON (ROSEMOUNT PRESSURE TRANSMITTERS) - STANDARD P & D/P CELL - LEVEL MEASUREMENT | |
| EMETL_xxxx | PLT | Pressure | Yokogawa | EJA series | Acceptable | YOKOGAWA ELECTRIC CORPORATION TRANSMITTERS - STANDARD P & D/P CELL - LEVEL MEASUREMENT | |
| EMETL_xxxx | PLT | Pressure | Emerson | 3051 series | Acceptable | EMERSON (ROSEMOUNT PRESSURE TRANSMITTERS) - REMOTE OR DIRECT MOUNT SEAL SYSTEM - LEVEL MEASUREMENT | |
| EMETL_xxxx | PLT | Pressure | Yokogawa | EJA series | Acceptable | YOKOGAWA ELECTRIC CORPORATION TRANSMITTERS - REMOTE OR DIRECT MOUNT SEAL SYSTEM - LEVEL MEASUREMENT | |
| EMETL_xxxx | PLT | Guided wave radar | Vega | Vegaflex 80 Series | Acceptable | VEGA | TRANSMITTER - GUIDED WAVE RADAR (PROCESS CONTROL) - LEVEL MEASUREMENT |
| EMETL_xxxx | PLT | Guided wave radar | Endress+Hauser | Levelflex FMP5x series | Acceptable | ENDRESS+HAUSER (INSTRUMENTS) TRANSMITTER - GUIDED WAVE RADAR (PROCESS CONTROL) - LEVEL MEASUREMENT | |

**PERSONAL AND CONFIDENTIAL**

## Page 18
# Voorheen Gebruikte Instrumenten Werkblad

*   https://workspace.bsnconnect.com/sites/Instrument/GSISTRN/Shared%20Documents/Forms/AllItems.aspx?RootFolder=%2Fsites%2FInstrument%2FGSISTRN%2FShared%20Documents%2FPrior%20Use%20Documents&View=%7B343CBCD8%2D147C%2D46FA%2D8D63%2D9DDFFEA46F75%7D

## B1 Controlelijst Voorbeeld – Niveau
### Rosemount ERS

*   https://workspace.bsnconnect.com/sites/Instrument/GSISTRN/Shared Documents/Prior Use Documents/Level/Rosemount ERS

*   Controlelijsten en bijbehorende documentatie (handleidingen, certificaten, kwaliteitsstudies) op Sharepoint.
*   Werkblad moet worden geplaatst, mogelijk als link op de AMSL of SIS website

PERSONAL AND CONFIDENTIAL

## Page 19
# IEC 61511 in Dow

## vel · Rosemount_ERS

### New document or drag files here

**Documents** Explorer View ... Find a file

| Name                  | Modified | Modified By         |
|-----------------------|----------|---------------------|
| 01_Datasheet          | July 26   | Santos, Michele (MJ) |
| 02_User_Manual        | July 26   | Santos, Michele (MJ) |
| 03_Safety_Manual      | July 26   | Santos, Michele (MJ) |
| 04_SIL_Certificate    | July 26   | Santos, Michele (MJ) |
| 05_Quality_Test_Reports | July 26   | Santos, Michele (MJ) |
| 3051_S_ERS            | August 10 | Santos, Michele (MJ) |
| 00809-0100-4804       | July 26   | Santos, Michele (MJ) |
| fmeda_3051s_ers       | July 26   | Santos, Michele (MJ) |
| Prior use 3051S ERS System Rosemount | October 18 | Santos, Michele (MJ) |

---

**PERSONAL AND CONFIDENTIAL**

## Page 20
# IEC 61511 in Dow

## Form B1
**Safety Datasheet / Evidence Nr.:** PLT_TRN_xxxx

### 1. MANUFACTURER

| #1.1 | Manufacturer | Rosemount |
|---|---|---|
| #1.2 | Address | Emerson, Chanhasan, MN, USA<br>Adres om contact op te nemen voor veiligheidsgerelateerde vragen |
| #1.3 | AM/SL Identification | Geschikt voor SIS |
| #1.4 | X | Het kwaliteitsmanagementsysteem van de fabrikant (ISO 900x) is geëvalueerd als onderdeel van het AM/SL-goedkeuringsproces. |

### 2. GENERAL INFORMATION (1/2)

| #2.1 | Device designation and permissible types | 3051S Electronic Remote Sensors (ERS) System |
|---|---|---|
| #2.2 | Specification | Volgens Emetl-documenten (nummers) |
| #2.3 | Manufacturers Safety Manual | 00809-0100-4804 Rev AB |
| #2.4 | Safety related output signal | Analogische uitgangen kunnen worden gebruikt voor veiligheidsfuncties |

---

**PERSONAL AND CONFIDENTIAL**

## Page 21
# IEC 61511 in Dow

## Tabel 2.1 (onderdeel van een groter document)

| #2.4 | Safety related output signal | Analog output's can be used for safety function |
| --- | --- | --- |
| #2.5 | Fault current | mA values, (acc NE 43) |
| #2.6 | Process variable/function | Level. |
| #2.7 | Safety function | High, low level, |
| #2.8 | Device type acc. to IEC 61508-2 | ☐ Type A | X Type B |
| #2.9 | Operating mode | x Low demand | ☐ High demand or continuous |
| #2.10 | Systematic Capability (SC) of the device | SIL 2 for random integrity @ HFT = 0<br>SIL 3 for random integrity @ HFT = 1<br>SIL 3 for systematic integrity |
| #2.11 | Valid hardware version | 3051SAM, 3051SAL_P, or 3051SAL_S |
| #2.12 | Valid software version | Software revision should be 57 or higher |

## 2. ALGEMENE INFORMATIE (2/2)

| #2.12 | Application Restrictions | Use Emetl(guidance, installation) and selection tools. |
| --- | --- | --- |
| #2.13 | Application specific industrial standards | |
| #2.14 | Type of evaluation (check only one box) | ☐ Complete HW/SW evaluation parallel to development incl. FMEDA and change request acc. to IEC 61508-2, -3<br>☐ Evaluation of "Proven-in-use" performance for HW/SW incl. FMEDA and change request acc. to IEC 61508-2, -3<br>☐ Evaluation of HW/SW field data to verify "prior-use" acc. to IEC 61511 for most of our instruments the prior use criteria applies<br>☐ Evaluation by FMEDA acc. to IEC 61508-2 for devices w/o software |
| #2.15 | Evaluation through Report No. | Exida report number Nr./No.: ROS 10/04-83 R001 |
| #2.16 | Test documents | Int Users Ass WIB, XXXX |

---

**PERSONAL AND CONFIDENTIAL**

*Opmerking: De afbeelding bevat een tabel met technische specificaties en een tweede tabel met algemene informatie over de evaluatie van veiligheidsgerelateerde apparatuur volgens IEC 61511. De tekst is in het Engels, maar de instructie vroeg om de figuren/diagrammen/tables te beschrijven in het Nederlands. Daarom worden de tabellen hier als tekst weergegeven met een korte beschrijving in het Nederlands.*

*De eerste tabel bevat specifieke technische specificaties zoals veiligheidsgerelateerde uitgangssignalen, stroomwaarden bij fouten, procesvariabelen, veiligheidsfuncties, apparaattype conform IEC 61508-2, werkomstandigheden en geldige hardware- en softwareversies.*

*De tweede tabel bevat algemene informatie over toepassingsbeperkingen, toepassingsspecifieke industriestandaarden, evaluatiemethodes (waarbij slechts één optie moet worden aangevinkt), rapportnummer voor evaluatie en testdocumenten.*

*De afbeelding is gemarkeerd als "PERSONAL AND CONFIDENTIAL".*

## Page 22
THE DOW CHEMICAL COMPANY CHECKLIST/PERMIT/FORM
INSTRUMENTATION G6A-1020-01
GLOBAL 11-APR-2011
Page 3 of 3

3. FMEDA DATA

| Device | λSD | λSU | λDD | λDU | SFF |
|---|---|---|---|---|---|
| 3051 ERS System, Primary Sensor with Coplanar Sensor+Secondary Sensor with Coplanar Sensor | -- | 319 FIT | 897 FIT | 131 FIT | 90% |
| 3051 ERS System, Primary Sensor + Secondary Sensor with In-line Sensor or Model 3051S ERS System, Primary Sensor with In-Line Sensor + Secondary Sensor with Coplanar Sensor | -- | 237 FIT | 996 FIT | 114 FIT | 92% |
| 3051 ERS System, Primary Sensor with In-line Sensor + Secondary Sensor with In-Line Sensor | -- | 156 FIT | 1095 FIT | 97 FIT | 93% |

*1) Failure rate in FIT (failures in time = number of failures in 1E09 hours)
*2) Proof Test Coverage (Diagnostic coverage for manual proof tests)
*3) Safe Failure Fraction

PERSONAL AND CONFIDENTIAL

## Page 23
# IEC 61511 in Dow

## Prior use

Wat gebeurt er bij type, model, softwarewijzigingen

PERSONAL AND CONFIDENTIAL

## Page 24
# Vorige gebruik

## Flowdiagram: Voorafgaande gebruik en evaluatie van hardware- en softwarewijzigingen

Het diagram beschrijft een proces voor het beoordelen van wijzigingen in hardware en software, met betrekking tot instrumenten, en de daaraan gerelateerde stappen voor communicatie, evaluatie en eventuele aanpassingen.

**Startpunt**: Het proces begint bij "Hardware and Software Revision" (Hardware- en softwarewijziging).

**Vraag 1**: Is dit een niveau 5 of 2 / Hardware I of II wijziging?
- **Nee**: Er is geen verdere communicatie met de gebruiker. De wijziging wordt gecommuniceerd vooraf aan de instrumentlevering.
- **Ja**: De fabrikant moet een formulier invullen dat de wijzigingen beschrijft (zie NE 5.3).

**Volgende stap**: Communicatie met aankoopafdeling en communicatie van SMA/7/TST/TSL.

**Vraag 2**: Heeft de fabrikant correcte informatie geleverd?
- **Nee**: Creëer een QDPP (Quality Data Package Procedure).
- **Ja**: TST beoordeelt de wijziging.

**Vraag 3**: Is het instrument SG-gerelateerd (bron: Excel lijst)?
- **Ja**: Informeer de Instrument Community over DAS / Betrouwbaarheid.
- **Nee**: Ga verder naar volgende vraag.

**Vraag 4**: Vereist het instrument aanvullende tests in het veld (B2-checklijst)?
- **Ja**: Ga verder naar volgende vraag.
- **Nee**: Update de "Proven In Use" spreadsheet (Excel lijst) en ontwikkel een nieuwe B1-checklijst, handleidingen en datasheets.

**Vraag 5**: Vereist het instrument aanvullende controles om de kwalificatieprocedure te voltooien (inclusief type-test en Texas regenstormtest)?
- **Ja**: Een kwalificatieprocedure kan niet worden voltooid voor het nieuwe instrument.
- **Nee**: Geen verdere updates nodig.

**Einde**: Het proces eindigt bij "END".

---

**Aanvullende informatie**:
- De fabrikant moet een formulier invullen dat de wijzigingen beschrijft (zie NE 5.3).
- De fabrikant moet ook de instructiehandleidingen van het apparaat en eventuele andere componenten die nodig zijn voor communicatie met het MCS opgeven.
- Hardware I omvat alle componenten die nodig zijn voor communicatie met het MCS.
- Hardware II omvat alle andere veldapparatuurcomponenten (bijv. beveiliging, procesverbindingen, sensor-elementen).
- TST kan willekeurige veldinformatie verkrijgen (onderhoud, betrouwbaarheid of andere bronnen).

---

**Documentinformatie**:
- Auteur: KK
- Jaar: 2018
- Status: PERSONAL AND CONFIDENTIAL
- Slide nummer: 24

## Page 25
# Vorige gebruik

## Fabrikant

- § Niveau 1  
  Modificaties, tot zulk een mate dat compatibiliteit niet meer wordt verstrekt; handleidingen van het apparaat en/of MOS wijzigen.
- § Niveau 2  
  Modificaties in functionaliteit en werking; handleidingen van het apparaat en/of MOS wijzigen.  
  Compatibiliteit blijft gelden.
- § Hardware I  
  Omvat alle componenten die nodig zijn voor communicatie met de MOS.
- § Hardware II  
  Omvat alle andere veldapparaatcomponenten (bijv. behuizing, procesverbinding, sensoronderdeel).

## Diagram

Het diagram beschrijft een proces dat begint met "Start" en leidt tot "Hardware en Software Revisie". Daarna wordt bepaald of het een Niveau 1 of 2 is, of Hardware I of II. Als dit ja is (Y), moet de fabrikant een formulier invullen dat de wijzigingen beschrijft (volgens NE 53). Als dit nee is (N), is er geen verdere communicatie met de gebruiker nodig. De wijziging moet worden gecommuniceerd vooraf aan levering van het apparaat.

## Onderaan

2018, KK

PERSONAL AND CONFIDENTIAL  
Slide 25

## Page 26
# Vorige gebruik

## Diagram: Werkstroom voor het beoordelen van instrumenten

Het diagram illustreert een werkstroom die begint bij DOW. Vanuit DOW worden de volgende stappen uitgevoerd:

1. **Communiceren met aankoopafdeling** (Communicate Purchasing)
2. **Communiceren met SMAT/TST/TSTL** (Communicate SMAT/TST/TSTL)

Na deze stappen wordt een beslissing genomen op basis van de vraag: **Heeft de fabrikant correcte informatie geleverd?**

- Als het antwoord **Nee (N)** is, dan wordt een **QSP** (Quality System Procedure) aangemaakt.
- Als het antwoord **Ja (Y)** is, dan volgt de stap: **TST beoordeelt modificatie** (TST evaluate modification).

Daarna wordt een tweede beslissing genomen op basis van de vraag: **Is het instrument SIS gerelateerd (bron: Excel lijst)?**

- Als het antwoord **Nee (N)** is, dan wordt de **Instrumenten Gemeenschap** geïnformeerd over **DAS / Betrouwbaarheid**.
- Als het antwoord **Ja (Y)** is, dan gaat de stroom verder naar de volgende stap (die niet op het diagram is weergegeven).

Bij de eerste beslissing (fabrikant leverde correcte informatie) wordt ook een zijstroom getoond: **TST ontvangt willekeurig veldinformatie (onderhoud, betrouwbaarheid of andere bronnen)**.

De stroom is afgerond met een referentie naar de datum en auteur: **2018, KK**.

---

**Aanmerkingen:**

- De presentatie is gemarkeerd als **PERSONAL AND CONFIDENTIAL**.
- De slide is nummer **26**.
- Het logo van **Dow** is in de rechterbovenhoek zichtbaar.

## Page 27
# Vorige gebruik

De afbeelding toont een stroomdiagram dat de procedure beschrijft voor het beoordelen van instrumenten die vroeger zijn gebruikt. Het diagram begint met een beslissingspunt waarbij wordt gekeken of het instrument aanvullende tests vereist als veldtest (B2 checklist). Als antwoord “Nee” is, dan wordt de SIS en het instrument gecommuniceerd aan de Community DAS / Betrouwbaarheid. Vervolgens wordt de Proven in Use spreadsheet (Excel lijst) bijgewerkt en worden nieuwe B1 checklist, handleidingen en datasheets ontwikkeld. De procedure eindigt hier.

Als antwoord “Ja” is op de eerste vraag, dan wordt gekeken of het instrument aanvullende controles vereist om de kwalificatieprocedure te voltooien (inclusief type test). Als antwoord “Nee” is, dan wordt de Proven in Use spreadsheet bijgewerkt en worden nieuwe B1 checklist, handleidingen en datasheets ontwikkeld. De procedure eindigt hier.

Als antwoord “Ja” is op de tweede vraag, dan kan de kwalificatieprocedure niet worden voltooid voor het nieuwe instrument. Daarna zijn geen verdere updates nodig en eindigt de procedure.

De afbeelding bevat ook een logo van Dow in de rechterbovenhoek en een tekst “DOW” links onderaan. Onderaan staat vermeld: “2018, KK”, “PERSONAL AND CONFIDENTIAL” en “Slide 27”.

## Page 28
# IEC 61511 in Dow

TESTEN ????????

Jan 2018, KK PERSONAL AND CONFIDENTIAL Slide 28

## Page 29
# Testen van in-line stroomapparatuur

Bewijs test van Rosemount Micro Motion 1700/2700 serie Coriolis stroommeters  
Gedeeltelijke bewijs test elke 12 maanden, volledige kalibratie/inspectie elke 6 jaar

**Eén meter in een SIL 2**

KK PERSONAL AND CONFIDENTIAL Slide 29

## Page 30
# Testen van in-line stroomapparaten

Wanneer we een enkele Coriolis-meter hebben in een SIL2-toepassing.
Een prooftest met een dekking van 99 % geeft een prooftestfrequentie van 24 maanden. Voor een fabriek met een omloopfrequentie van 6 tot 8 jaar, kan dit problemen veroorzaken.

Het veiligheidsmanual van de leverancier biedt een optie om een prooftest uit te voeren met een dekking van 56 % (zie bijgevoegd Exida-rapport). Voor deze test is er geen noodzaak om de meter uit dienst te nemen. Wanneer we deze prooftest elke 12 maanden uitvoeren, toont de berekening aan dat we de missietijd kunnen instellen op 6 jaar. De missietijd is de tijd dat een component (de Coriolis-meter) uit dienst wordt genomen en volledig wordt geïnitialiseerd (onder veronderstelling van 100 % dekking).

KK PERSONAL AND CONFIDENTIAL Slide 30

## Page 31
# Testen van in-line stroomapparatuur

## Propix invoer / uitvoer

### Overzicht SE_01

- **Instr. Type:** Flow, coriolis
- **Test Interval [maanden]:** 12
- **Gebruiker gedefinieerde MTTF:** (ongevuld)
- **P&ID Tag:** (ongevuld)
- **Copy From:** (ongevuld)

### SE Data

- **Proof Test Coverage [%]:** 56.0
- **Mission Time (Overhaul Interval) [jaren]:** 6

---

### SIF Uitvoer

#### PFD Overzicht:

| | PFD Budget | PFD Calc'd | PFD budget gebruikt [%] | FTF [/100Y] | Hardware Config. | Beta [%] | MTTR (Hr) | SFF subsys | HFT Avail | HFT Req'd |
|---|---|---|---|---|---|---|---|---|---|---|
| Sensor Elementen: | 3.50E-03 | 3.503E-03 | 35.0 | 0.17 | 1oo1 | - | N/A | 0.84 | 0 | 0 |
| Logica Solver: | 1.50E-03 | N/A | N/A | N/A | N/A | - | - | N/A | N/A | N/A |
| Eind Elementen: | 5.00E-03 | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |
| ———— PFD Totaal: | N/A | N/A | N/A | N/A | | | | | | |

#### Sensor Elementen:

| | Test interv. [maand] | MTTF Base | MTTF Calc'd | SFF Base | SFF Calc'd | DC Calc'd | Lambda DU | Lambda DD | Lambda SU | Lambda SD | User def. | PFD Calc'd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sensor Type | 12 | 76.0 | 75.5 | 0.35 | 0.84 | 0.75 | 2.45E-07 | 7.38E-07 | 1.32E-07 | 3.97E-07 | No | 3.50E-03 |

---

KK  
PERSOONLIJK EN VERTRUST  
Slide 31

## Page 32
# Proof test from the manual

## Appendix B: Proof tests to reveal dangerous undetected faults

Volgens sectie 7.4.3.2.2 f) van IEC 61508-2 moeten bewijsproeven worden uitgevoerd om gevaarlijke fouten te onthullen die niet zijn gedetecteerd door diagnostische tests. Dit betekent dat het noodzakelijk is om aan te geven hoe gevaarlijke ongedetecteerde fouten, die zijn vastgesteld tijdens de Analyse van Foutmodi, Effecten en Diagnostiek, kunnen worden gedetecteerd tijdens bewijsproeven.

### B.1 Proof test 1

Bewijsproef 1 bestaat uit een eenvoudige HART-gevoerde min tot max uitgangstest, zoals beschreven in Tabel 12. Deze test detecteert ongeveer 56% van de mogelijke DU-fouten in de transmitter.

#### Tabel 12 Stappen voor Bewijsproef 1

| Stap | Actie |
|------|-------|
| 1    | Bypass de veiligheids PLC of neem andere geschikte actie om een vals trip te voorkomen |
| 2    | Verstuur een HART-commando naar de transmitter om naar de hoge alarmstroomuitgang te gaan en verifieer dat de analoge stroom die waarde bereikt<sup>9</sup>. |
| 3    | Verstuur een HART-commando naar de transmitter om naar de lage alarmstroomuitgang te gaan en verifieer dat de analoge stroom die waarde bereikt<sup>9</sup>. |
| 4    | Gebruik de HART-communicator om gedetailleerde apparaatstatus te bekijken om te controleren of er geen alarms of waarschuwingen aanwezig zijn in de transmitter |
| 5    | Controleer alle veiligheidskritieke configuratieparameters |
| 6    | Herstel de lus naar volledige werking |
| 7    | Verwijder de bypass van de veiligheids PLC of herstel anders de normale werking |

### B.2 Proof test 2

Een alternatieve bewijsproef 2, bestaande uit bewijsproef 1 met meetapparatuurverificatie, verificatie van de flowtube temperatuurmeting en een herstart van de sensor (om zachte fouten in RAM te detecteren), zal ongeveer 91% van de mogelijke DU-fouten in de flowmeter detecteren, wat resulteert in een Bewijsproefdekking van 91% voor de flowmeter.

## Page 33
Proof test van Rosemount 8800 serie vortex stroommeters

Wanneer we een enkele vortex meter hebben in een SIL2 toepassing. Het uitvoeren van een bewijsstest met een dekking van 99 %, geeft een bewijsstestfrequentie van 24 maanden. Voor een fabriek die een omwentelingsfrequentie heeft van 6 tot 8 jaar, kan dit problemen geven.

KK PERSONAL AND CONFIDENTIAL Slide 33

## Page 34
De veiligheidshandleiding van de leverancier biedt een optie om een bewijs test uit te voeren met een dekking van 82% (zie Exida rapport bijgevoegd). Voor deze test is er geen noodzaak om de meter uit dienst te nemen. Wanneer we deze prooftest elke 12 maanden uitvoeren, toont de berekening aan dat we de missietijd kunnen instellen op 8 jaar. De missietijd is de tijd dat een component (de vortexmeter) uit dienst genomen wordt en volledige kalibratie wordt uitgevoerd (onder de aannames van 100% dekking).

## Page 35
Appendix B Proof test to reveal dangerous undetected faults

According to section 7.4.3.2.2 f) of IEC 61508-2 proof tests shall be undertaken to reveal dangerous faults which are undetected by diagnostic tests. This means that it is necessary to specify how dangerous undetected faults which have been noted during the FMEDA can be detected during proof testing.

B.1 Suggested proof test

A suggested proof test is described in Table 10. This test will detect approximately 82% of possible DU failures in the 8800D.

Table 10 Steps for Proof Test

| Step | Action |
|------|--------|
| 1.   | Bypass the safety PLC or take other appropriate action to avoid a false trip. |
| 2.   | Connect a HART communicator to the flowmeter. Connect a current measuring device into the loop. (The safety PLC can be used for this purpose if it can display the current while bypassing the 8800D in the logic solver.) |
| 3.   | Use the HART communicator to force the output current to 22.6mA and ensure this is measured at the output. |
| 4.   | Use the HART communicator to force the output current to 12mA and ensure this is measured at the output. |
| 5.   | Use the HART communicator to force the output current to 3.6mA and ensure this is measured at the output. Remove the output current force. Remove the HART communicator. |
| 6.   | Ensure that with no flow the output is 4mA. |
| 7.   | Provide flow through the Flowmeter; ensure that the current output corresponds to the flow. (Reasonability check) |
| 8.   | Restore the loop to full operation. |
| 9.   | Remove the bypass from the safety PLC or otherwise restore normal operation. |

, KK

Slide 35

## Page 36
Proof test van Rosemount 8800 serie vortex stroommeters

Propix voor SIS invoer en uitvoer

De afbeelding toont een software-interface met twee hoofdsecties.

De bovenste sectie is een overzichtsvenster met de titel "Overview SE_01". Hierin zijn de volgende velden zichtbaar:
- Instr. Type: Flow, vortex (met een dropdown-menu)
- Test Interval [months]: 12 (met een dropdown-menu)
- User Defined MTTF: een checkbox die niet is aangevinkt
- Knoppen: "P&ID Tag" en "Copy From"

Onder deze velden zijn twee tabbladen zichtbaar: "SE Data" en "Proof Test Coverage & Mission Time". In het tabblad "Proof Test Coverage & Mission Time" staan de volgende waarden:
- Proof Test Coverage [%]: 82.0
- Mission Time (Overhaul Interval) [y]: 8.0

De onderste sectie is een venster met de titel "Propix for SIS - [Output Calculations]". Dit venster heeft een menu met de opties "File" en "Help", en drie tabbladen: "SIF Output", "Warnings & Remarks", en "MTTF Overview".

Het tabblad "SIF Output" bevat een tabel met de volgende kolommen:
- PFD Budget
- PFD Calc'd
- PFD budget used [%]
- FTF [/100Y]
- Hardware Config.
- Beta [%]
- MTTR (Hr.)
- SFF subsys
- HFT Avail
- HFT Req'd

De rijen van deze tabel zijn:
- Sensor Elements: 3.50E-03, 3.635E-03, 36.4, 0.38, 1oo1, -, N/A, 0.85, 0, 0
- Logic Solver: 1.50E-03, N/A, N/A, N/A, N/A, -, -, N/A, N/A, N/A
- Final Elements: 5.00E-03, N/A, N/A, N/A, N/A, N/A, N/A, N/A, N/A, N/A
- PFD Total: N/A, N/A, N/A, N/A, N/A, N/A, N/A, N/A, N/A, N/A

Onder deze tabel staat een tweede tabel met de titel "Sensor Elements". Deze tabel heeft de volgende kolommen:
- Sensor Type
- Test interv. [month]
- MTTF Base
- MTTF Calc'd
- SFF Base
- SFF Calc'd
- DC Calc'd
- Lambda DU
- Lambda DD
- Lambda SU
- Lambda SD
- User def.
- PFD Calc'd

De enige rij in deze tabel is:
- SE_01: Flow, vortex
- Test interv. [month]: 12
- MTTF Base: 50.0
- MTTF Calc'd: 49.14
- SFF Base: 0.5
- SFF Calc'd: 0.85
- DC Calc'd: 0.69
- Lambda DU: 3.59E-07
- Lambda DD: 8.03E-07
- Lambda SU: 3.59E-07
- Lambda SD: 8.03E-07
- User def.: No
- PFD Calc'd: 3.64E-03

In de onderste rechterhoek van het venster staat een knop "Menu", en in de onderste linkerhoek staat een knop "Return to Input". Er is ook een knop "Execute".

De afbeelding bevat ook een legenda: "Legend: OK (groen), Acceptable (geel), Not Acceptable (rood)".

In de onderste rechterhoek van de afbeelding staat het logo van Dow. In de onderste linkerhoek staat de tekst "KK". In de onderste middelste hoek staat de tekst "PERSONAL AND CONFIDENTIAL". In de onderste rechterhoek staat de tekst "Slide 36" en een pictogram van een luidspreker.

## Page 37
An derde voorbeeld

Bewijsproef van Endress & Hauser 80/83 serie Coriolis EO/PO/BO stroommeters IPG

Deelbewijsproef elke 24 maanden, volledige kalibratie/inspectie elke 15 jaar voor EO/PO/BO voedingsstroommeters als een 3oo3

KK PERSONAL AND CONFIDENTIAL Slide 37

## Page 38
An other example

Wanneer we 2 redundante coriolis meters hebben in een SIL2 toepassing. Met 10% van het PFD-budget beschikbaar, vanwege 3 parallelle voedingsstromen naar een reactor. Door een bewijs test uit te voeren met een dekking van 99%, verkrijgen we een bewijs test frequentie van 48 maanden.

PERSONAL AND CONFIDENTIAL
Slide 38

## Page 39
An other example

De veiligheids handleiding van de leverancier geeft een optie om een bewijs test te doen met een dekking van 90% (zie veiligheids handleiding bijgevoegd). Voor deze test is er geen behoefte aan het meter uit dienst nemen. Wanneer we deze bewijs test elke 24 maand doen, toont de berekening dat we de missietijd kunnen instellen op 15 jaar. De missietijd is de tijd dat een component (de coriolis meter) wordt verwijderd uit dienst en volledige kalibratie wordt uitgevoerd (onder de aannames van 100% dekking).

KK PERSONAL AND CONFIDENTIAL Slide 39

## Page 40
# IEC 61511 in Dow

## Nu de kleppen nog

Jan 2018, KK  
PERSONAL AND CONFIDENTIAL  
Slide 40

## Page 41
# SIS - Final elements
## The challenge of Seat Leakage Testing

Roy Lim  
Kees Meliefste  
Dow Benelux Terneuzen BV  

2018 PERSONAL AND CONFIDENTIAL 41

## Page 42
# Inhoud

- Introductie
- Zitplaatslekkage Testcriteria
- Mogelijke testmethoden voor zitplaatslekkage
  - Conclusies

2018 PERSONAL AND CONFIDENTIAL 42

## Page 43
# Inleiding

- Waarom zitplaatslekkage testen:
  - Bewijs testen IEC 61511-1:
  - Test om ongedetecteerde fouten in een veiligheidssysteem te onthullen zodat, indien nodig, het systeem kan worden hersteld naar zijn ontworpen functionaliteit.
  - Frequentie van bewijs testen bepaald door de PFD-berekening

2018 PERSONAL AND CONFIDENTIAL 43

## Page 44
# Inleiding

- Bewijsproef omvat:
  - Visuele inspectie
  - Vereiste stootduur
  - Vereiste falactie (signaal- en luchtvoorziening)
    - Vereiste zitplaatslekkage dichtheid
- Uitdagingen:
  - Testcriteria
  - Testmethode

2018 PERSONAL AND CONFIDENTIAL 44

## Page 45
# Test Criteria

## Overzicht van de testcriteria

De afbeelding toont een stroomdiagram dat de relatie tussen verschillende parameters en criteria voor de beoordeling van zitplaatslekkage in een klep (valve) uitlegt. Het diagram is onderverdeeld in drie hoofdcomponenten, elk met een specifieke rol in het bepalen van de toelaatbare lekkage.

### 1. Maximum Toelaatbare Zitplaatslekkage (MALR)

De bovenste component van het diagram is het **Maximum Allowable Seat Leakage Rate (MALR)**, uitgedrukt in massa-stroom eenheden. Dit is de maximale toegestane lekkage die als referentie dient voor de testcriteria.

- **Test Criteria**: De stroomsterkte en scenariocondities moeten 50% van het MALR zijn.
- **Test Method**: De test moet worden uitgevoerd als een in-line test of shop-test.

### 2. Minimum Toelaatbare Zitplaatslekkageklasse/Tightness

De tweede component is de **Minimum acceptable seat leakage class/tightness**. Deze waarde wordt bepaald op basis van de SRS-formulier (System Requirements Specification) en dient als een minimumstandaard voor de acceptabele lekkage.

- **PFD berekening**: De PFD (Probability of Failure on Demand) wordt berekend op basis van de volgende klassen:
  - **Non-Tight Shut-off**: Volgens IEC 60534-4: Leaking Class II, II, IV.
  - **Tight Shut-off**: Volgens IEC 60534-4: Leaking Class V, VI. Daarnaast geldt ook de API 598 standaard voor zachte en metalen zitplaatsen, inclusief de "Bubble Tight" specificatie.

### 3. Zitplaatslekkageklasse zoals gespecificeerd in de bestelblad

De onderste component is de **Seat leakage class as specified in the order spec. sheet**. Deze waarde wordt bepaald op basis van de specificaties in het bestelblad en dient als de definitieve eis voor de klep.

- **Valve Ordering**: De gespecificeerde zitplaatslekkageklasse moet gelijk of hoger zijn dan de minimum toelaatbare zitplaatslekkageklasse.

### Relatie tussen componenten

Er is een rode pijl die aangeeft dat de "Minimum acceptable seat leakage class/tightness" en de "Seat leakage class as specified in the order spec. sheet" **niet noodzakelijk hetzelfde zijn**. Dit betekent dat de minimum toelaatbare klasse (bepaald op basis van de SRS) kan verschillen van de gespecificeerde klasse in het bestelblad, wat een belangrijke overweging is bij het bepalen van de juiste klep.

---

**Opmerking**: Het document is gemarkeerd als "PERSONAL AND CONFIDENTIAL" en dateert uit 2018. Het is een interne documentatie van Dow.

## Page 46
# Mogelijke Testmethoden

- Testmethode:
  - Testcriterium (MALR)
  - Beschikbare metingen
  - Piping/systemconfiguratie

2018 PERSONAL AND CONFIDENTIAL 46

## Page 47
# Mogelijke Testmethoden

- Testcriterium (MALR):
  - 50% van MALR
- Niet altijd mogelijk om te testen onder scenariocondities
- Converteer MALR naar MALR<sub>test</sub> met vooraf gedefinieerde testmedium, drukken en temperatuur

    MALR @ scenariocondities  
    → Cv-berekening  
    → MALR<sub>test</sub> @ testcondities

2018 PERSONAL AND CONFIDENTIAL 47

## Page 48
# Mogelijke Testmethoden

- In-line testen ~ voorkeursmethode:
  - Testen met een klep geïnstalleerd in de lijn
- Afhankelijk van de MALR en de systeem- en/of pijpleidingconfiguratie
  - Testcategorie F of M
- Off-line testen:
  - Systeem- en/of pijpleidingconfiguratie is niet geschikt voor een in-line test
  - Strakke afsluitvereisten
  - Testcategorie S

2018 PERSONAL AND CONFIDENTIAL 48

## Page 49
# Mogelijke Testmethoden

## Testcategorieën:

- **Categorie F:**
  - Functietest & Reistest inclusief visuele bevestiging
    - Geen directe zitplaatslekkage-test
      - DC-bewijs test ~95%
      - 'Gedekte' zitplaatslekkage-test
        - Bijv. eens per 16 jaar in plaats van eens per 8 jaar

- **Categorie M:**
  - Zitplaatslekkage-testen met bijv. stroommeter, bubbelpot, drukmeting enz.

- **Categorie S:**
  - Zitplaatslekkage-test in de werkplaats

2018
PERSOONLIJK EN VERTRUST
49

## Page 50
# Mogelijke Testmethoden

## Start: Seat Leakage Test

Deze stroomdiagram beschrijft mogelijke testmethoden voor een seat leakage test, onderverdeeld in drie categorieën: F, M en S.

### Categorie F

- **Functietest?**
  - Ja → OK
  - Nee → Ga verder naar Flow meter?

- **Flow meter?**
  - Ja → OK
  - Nee → Ga verder naar Druktest?

### Categorie M

- **Druktest?**
  - Ja → OK (met aantekening: Volume flow meter (Rota meter))
  - Nee → Ga verder naar Bubble Pot?

- **Bubble Pot?**
  - Ja → OK
  - Nee → Ga verder naar Seat Leakage Test in shop

### Categorie S

- **Seat Leakage Test in shop**

---

## Aanvullende informatie

**Realistische Max. Toelaatbare Lekkagegraad in Massa-Stroom (SRS Form of Appendix C)**

**Functietest + Reis test inclusief visuele bevestiging:**
- MALR moet >> zijn
- Niet zwaar gebruik
- Goed onderhoudsverleden
- Visuele bevestiging
  - DI/DO check

**In-line flow meter of clamp-on etc.:**
- Max. toelaatbare onnauwkeurigheid ~5%
- Valideer de prestaties van de flow meter

**Druktest:**
- Vereiste resolutie van de meting
- Converteer drukverlies naar lekkagegraad
- Kosten voor opzetten van test versus shop test

**Bubble Pot:**
- Maximaal aantal bubbels dat geteld kan worden
- Converteer lekkagegraad naar aantal bubbels
- Kosten voor opzetten van test versus shop test

---

**2018**
**PERSONAL AND CONFIDENTIAL**
**50**

## Page 51
# Kleppen response tijden

Realistisch ?
Wat als bepaald is dat vanwege waterhammer de response tijd lang wordt ??

PERSONAL AND CONFIDENTIAL

## Page 52
PENSIOEN VERERGERT
GEHEUGENPROBLEEM

nee hoor,
dit is
m'n eerste

Jan 2018 , KK

Slide 52

## Page 53
# SIL bijeenkomst KiC BEDANKT

Kees Kaijser  
DOW

Jan 2018, KK  
PERSONAL AND CONFIDENTIAL  
Slide 53

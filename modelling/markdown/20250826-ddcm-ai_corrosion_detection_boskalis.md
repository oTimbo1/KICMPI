# 20250826-ddcm-ai_corrosion_detection_boskalis

source:   20250826-ddcm-ai_corrosion_detection_boskalis.pdf
type:     pdf
pages:    27
language: nl

## Page 1
```
Boskalis

AI and Imagery for Corrosion Inspections

Prashanth Lakshmi Narasimhan
Data-driven corrosion management
26 August 2025
```

De afbeelding toont een industriële haven met meerdere schepen en complexe pijpleidingen op een steunstructuur. In de voorgrond is een grijs schip met de naam "JAN VAN GENT" zichtbaar, dat aan een dok is afgemeerd. Aan de rechterkant van het beeld is een ander schip met de naam "CYRANO" te zien. Achter de schepen bevindt zich een uitgebreid industriële installatie met gele en blauwe constructies, waaronder kranen en pijpleidingen. Het water in de voorgrond is bewegend, wat suggereert dat het een levendige havenomgeving is. De lucht boven de scène is licht bewolkt, wat een helder maar niet zonnig weer suggereert.

## Page 2
# Inleiding

## Wat?
- Identificeer gebieden van corrosie in afbeeldingen/video’s genomen onder water door duikers.

## Waarom?
- (Gedeeltelijk) Automatiseer onderwaterinspectie en rapportage.
- Onderzoek de haalbaarheid van het gebruik van ML-technieken in het kader van onderwatercorrosie.

## Hoe?
- Voer binair beeldsegmentatie uit om de mate van corrosie te schatten.
- Voorspellen met ongeleidde & geleidde leermethoden en vergelijk de resultaten.

## Page 3
# Huidige Werkstroom (1/2)

Deze pagina toont een collage van zes afbeeldingen die de huidige werkstroom in de onderwateronderhoudsindustrie illustreren, met name in het kader van inspecties en reparaties aan schepen en haveninfrastructuur.

In de linkerbovenhoek is een foto te zien van een duiker in volledige uitrusting, waaronder een gele helm en een zuurstoftank, die zich op een blauwe metalen platform bevindt. Achter hem staat een groot schip met het IMO-nummer 9593505 zichtbaar op de romp. De duiker lijkt bezig te zijn met een inspectie of reparatie aan een rood geschilderde onderwaterinstallatie, mogelijk een propeller of een andere scheepsvorming, die op een houten plankenplatform is geplaatst. Er zijn ook gele touwen en houten paaltjes zichtbaar.

In het midden bovenaan is een breed panorama van een haven te zien. Een grote, gele container met het logo van Boskalis ligt op een vaartuig in het water. Aan de kade staan verschillende machines, waaronder een lange, witte kraanarm en een rode excavator. Er zijn ook andere schepen en havenschepen zichtbaar in de verte.

In de rechterbovenhoek is een foto van een duiker die zich in het water bevindt, dicht bij een houten of metalen pier. De duiker is verbonden aan een touw dat aan de pier is bevestigd en lijkt op een inspectie te zijn bezig met een onderwateroppervlak.

In het midden onderaan is een close-up van een onderwateroppervlak, waarschijnlijk een deel van een schip of haveninfrastructuur. Het oppervlak is bedekt met groene algen en er is een duidelijke scheur of beschadiging zichtbaar. De textuur van het materiaal lijkt op metaal of beton.

In de rechteronderhoek is een andere close-up van een onderwateroppervlak, waarop ook groene algen en mogelijk slijm zijn zichtbaar. Er zijn donkere vlekken en onregelmatigheden in het oppervlak, wat op corrosie of slijtage wijst.

De afbeeldingen illustreren de verschillende fasen van een onderwaterinspectie: vanaf het voorbereiden van de duiker op het platform tot de daadwerkelijke inspectie onder water en de visuele documentatie van beschadigingen. De aanwezigheid van Boskalis in de afbeeldingen wijst erop dat dit een project is binnen deze bedrijfsgroep.

De pagina is nummer 3 en bevat het logo van Boskalis in de linkerbenedenhoek.

## Page 4
# Current Workflow (2/2)

## 2.2.3. Foto's gaten paal 48

De afbeeldingen tonen vier close-up foto’s van gaten in paal 48, waarbij een meetinstrument gebruikt wordt om de diepte en afmetingen van de beschadigingen te bepalen. De handen van de inspecteur zijn zichtbaar, bedekt met groene handschoenen. In elk paneel is een meetlat of meetinstrument zichtbaar dat gebruikt wordt om de afmetingen van de gaten te meten. De foto’s zijn genummerd als Nr. 1 en Nr. 3 (de tweede foto is niet zichtbaar in deze weergave).

## 2.4.2. Overige ernstige imperfecties paal 55

| Nr. | Diepte t.o.v. NAP | Afmetingen (B x H) | Locatie      | Opmerkingen       |
|-----|-------------------|--------------------|--------------|-------------------|
| 1   | -2,00m            | 30mm x 30mm        | Oost         | 6,5mm pitting     |
| 3   | -2,28m            | 20mm x 20mm        | West         | 8mm pitting       |
| 4   | -2,10m            | 20mm x 20mm        | Noord West   | 7mm pitting       |
| 5   | -3,10m            | 150mm x 150mm      | Noord West   | Reparatie plaat   |
| 6   | -3,53m            | 150mm x 150mm      | Noord        | Reparatie plaat   |
| 7   | -3,60m            | 150mm x 150mm      | Zuid         | Reparatie plaat   |
| 8   | -3,35m            | 65mm x 85mm        | Zuid         | 8mm pitting       |

## 5.3.8. Coating paal 4

Ongeveer 40% coating schade.

## CONCLUSIE

Er is een grove algehele corrosie aangetroffen over de gehele damwand, met een hardnekkgige aangroei welke met 300bar reinigen niet overal loskomt.  
De minimaal gemeten wanddikte is 6.3 mm (paneel 21)  
De maximaal gemeten wanddikte is 12.6 mm (gemeten onder leidingbrug paneel 82)

## Page 5
# Huidige Workflow (2/2)

- Duikers worden gestuurd voor spotinspecties, wat de omvang van de beoordeling mogelijk beperkt.
- Bestaande rapporten hebben beperkte leesbaarheid, omdat ze zwaar afhankelijk zijn van afbeeldingen, tabellen en handmatige tekstuele beschrijvingen.

---

## 2.2.3. Foto's gaten paal 48

Deze sectie bevat vier foto’s (Nr. 1 tot en met Nr. 3) die de gaten op paal 48 tonen. Op de foto’s is een meetlat zichtbaar, waarmee de afmetingen van de gaten worden vastgelegd. De foto’s tonen ook een duikerhandschoen, wat suggereert dat de inspectie door een duiker werd uitgevoerd.

---

## 2.4.2. Overige ernstige imperfecties paal 55

| Nr. | Diepte t.o.v. NAP | Afmetingen (B x H) | Locatie     | Opmerkingen       |
|-----|-------------------|--------------------|-------------|-------------------|
| 1   | -2,00m            | 30mm x 30mm        | Oost        | 6,5mm pitting     |
| 3   | -2,28m            | 20mm x 20mm        | West        | 8mm pitting       |
| 4   | -2,10m            | 20mm x 20mm        | Noord West  | 7mm pitting       |
|     | -3,10m            | 150mm x 150mm      | Noord West  | Reparatie plaat   |
|     | -3,53m            | 150mm x 150mm      | Noord       | Reparatie plaat   |
|     | -3,60m            | 150mm x 150mm      | Zuid        | Reparatie plaat   |
|     | -3,35m            | 65mm x 85mm        | Zuid        | 8mm pitting       |

---

## 5.3.8. Coating paal 4

Ongeveer 40% coating schade.

---

## CONCLUSIE

Er is een grove algehele corrosie aangetroffen over de gehele damwand, met een hardnekkige aangroei welke met 300bar reinigen niet overal loskomt.  
De minimaal gemeten wanddikte is 6,3 mm (paneel 21).  
De maximaal gemeten wanddikte is 12,6 mm (gemeten onder leidingbrug paneel 82).

## Page 6
# Probleemstelling

- Bekijken van pitting in quaiwanden
- Verschillende set afbeeldingen onder verschillende omstandigheden

- 73 afbeeldingen zijn geselecteerd
- Gezuiverde afbeeldingen, voorverwerkt met croppen en herschalen

De afbeelding toont zes voorbeelden van quaiwanden met pitting. De bovenste rij bevat: een afbeelding met donkere en bruine vlekken op een grijze achtergrond; een afbeelding met witte en bruine vlekken in een waterige omgeving; en een afbeelding met gele en bruine vlekken op een gladde, verticale oppervlakte. De onderste rij bevat: een afbeelding met witte en roestbruine vlekken op een oppervlak met zichtbare tekens; een afbeelding met een groene, waterige vlek in een donkere omgeving; en een afbeelding met kleine, donkere vlekken op een lichte, textuurrijke oppervlakte.

In de linkeronderhoek staat het logo van Boskalis. In de rechteronderhoek staat het nummer 5.

## Page 7
# Benadering

- Onbewaakte leer technieken
- Bewaakte leer technieken

Boskalis  
6

## Page 8
# Benadering – Ongecontroleerde technieken (1/3)

## Ongecontroleerd leerproces

**Grijskaartdrempel [1]**

De afbeelding toont een zwart-wit foto van een boot op het water met drie personen erin. Rechts hiervan is de resultaatfoto na toepassing van de grijskaartdrempeltechniek te zien: de boot en de personen zijn in zwart, terwijl de achtergrond volledig wit is.

Onderaan de slide zijn drie grafieken weergegeven:

1. Een histogram van de kleurintensiteit van de originele afbeelding. De x-as geeft de kleurintensiteit (0 tot 255) aan, en de y-as geeft het aantal pixels aan. Er is een duidelijke piek rond de intensiteitswaarde 200.
2. Een grafiek die de nieuwe kleurintensiteit weergeeft na toepassing van de drempeltechniek. De x-as geeft de oorspronkelijke kleurintensiteit aan, en de y-as geeft de nieuwe kleurintensiteit aan. Er is een rode trapfunctie die de drempelwaarde aangeeft: pixels met een intensiteit van 150 of hoger worden opgevangen als wit (nieuwe intensiteit 255), en pixels met een intensiteit onder 150 blijven zwart (nieuwe intensiteit 0).
3. Een histogram van de nieuwe kleurintensiteit na toepassing van de drempeltechniek. De x-as geeft de kleurintensiteit aan, en de y-as geeft het aantal pixels aan. Er is een piek bij de intensiteitswaarde 255, wat aangeeft dat de meeste pixels nu wit zijn.

De slide is afkomstig van Boskalis en is nummer 7 in de presentatie.

## Page 9
# Benadering – Ongecontroleerde technieken (2/3)

## Ongecontroleerd leren technieken

- Grayscale Thresholding
- HSV Color Analysis [2]

**Afbeeldingen:**
Rechtsboven is een foto van een vogel in vlucht boven het water te zien, naast een witte lijntekening van dezelfde vogel. Daaronder is een foto van een blauwe stoel in een woonkamer, naast een witte lijntekening van de stoel.

**Pagina nummer:** 8

**Logo:** Boskalis (in linkeronderhoek)

## Page 10
# Benadering – Ongecontroleerde technieken (3/3)

## Ongecontroleerde leer technieken

- Grayscale Thresholding
- HSV Color Analysis
- Texture Analysis [3]

Rechts op de pagina is een diagram te zien dat een visuele voorstelling geeft van een proces. Het diagram bestaat uit drie afbeeldingen die met pijlen zijn verbonden, wat een sequentiële volgorde suggereert.

De bovenste afbeelding toont een zwart-wit beeld met een patroon van verticale strepen en lichte stippen. De middelste afbeelding toont meerdere overlappende rechthoekige segmenten, elk met een verschillend patroon van donkere lijnen op een lichtere achtergrond. De onderste afbeelding toont een tweedeling: aan de linkerkant is een gebied met een stippenpatroon en aan de rechterkant is een volledig zwart gebied.

In de linkerbovenhoek staat het logo van Boskalis, en in de rechteronderhoek staat het nummer 9.

## Page 11
# Benadering

Deze pagina toont een diagram dat twee hoofdcategorieën van leermethoden onderscheidt: ongecontroleerde leermethoden en gecontroleerde leermethoden.

Onder de categorie "Ongecontroleerde leermethoden" staan drie subcategorieën:
- Grayscale Thresholding
- HSV Color Analysis
- Texture Analysis

De categorie "Gecontroleerde leermethoden" heeft geen vermeldde subcategorieën in dit diagram.

In de linkerbovenhoek staat het logo van Boskalis, en rechts onderaan staat het paginanummer 10.

## Page 12
# Benadering – Gecontroleerde technieken (1/2)

- Maak trainingsdata aan zodat het model kan “leren” wat corrosie is.
- Manueel/Semi-automatisch annoteren van de data.
- Elke afbeelding van de 73 afbeeldingen is aangeduid als verroest (in wit) of niet (in zwart).

**Afbeelding:** Een zwart-wit beeld dat twee grote, onregelmatige zwarte vormen toont tegen een witte achtergrond. De vormen lijken op corrosiepatronen en zijn gescheiden door witte gebieden. Er zijn ook kleinere zwarte vlekken verspreid over het beeld.

11

## Page 13
# Benadering – Gecontroleerde Technieken (1/2)

- Maak trainingsdata aan zodat het model kan “leren” wat corrosie is.
- Manueel/Semi-automatisch annoteren van de data.
- Elke afbeelding van de 73 afbeeldingen is aangegeven als corrodeerd (in wit) of niet (in zwart).

---

**Bovenste afbeelding**: Een close-up van een oppervlak met zichtbare corrosie. De corrosie heeft een oranjebruine kleur en vormt onregelmatige, uitgespreide vlekken op het grijze, verweerde oppervlak.

**Onderste afbeelding**: Een zwart-wit masker dat de annotatie van de corrosie weergeeft. De gebieden die als corrodeerd zijn aangeduid (in wit) tonen de vormen en locaties van de corrosie, terwijl de niet-corrodeerde gebieden (in zwart) de rest van het oppervlak vertegenwoordigen.

---

## Page 14
# Benadering – Gecontroleerde Technieken (1/2)

- Maak trainingsdata aan zodat het model kan “leren” wat corrosie is.
- Manueel/Semi-automatisch annoteren van de data.
- Elke afbeelding van de 73 afbeeldingen is aangeduid als corrodeerd (in wit) of niet (in zwart).

De afbeeldingen tonen voorbeelden van corrosie op metalen oppervlakken. De bovenste twee afbeeldingen zijn kleurenfoto’s van corrosie: links een oppervlak met oranjebruine corrosieplekken op een grijze achtergrond, en rechts een verticale spleet met complexe, krullende corrosiepatronen. Onderaan is een zwart-wit masker afgebeeld dat de geïdentificeerde corrosiegebieden in wit weergeeft tegen een zwarte achtergrond. Rechts van dit masker staat een groot vraagteken.

In de linkerbovenhoek staat het logo van Boskalis, en rechts onderaan staat het paginanummer 11.

## Page 15
# Benadering – Geleidde technieken (2/2)

- Convolutionele neuronale netwerk-gebaseerde ML-model wordt gebruikt om corrosie detectie te modelleren

Een tabel met kolommen X₁, X₂, X₃, X₄, ..., waarvan de cellen beelden van corrosie bevatten.

Een diagram van een neuronale netwerkstructuur met een input-laag (X₁, X₂, X₃), een verborgen laag (β₁, β₂, β₃, β₄) en een output-laag (y₁, y₂). Er zijn pijlen die de verbindingen tussen de lagen aangeven.

Een raster van 0's en 1's, waarbij een 3x3 blok met 1's is gemarkeerd. De randen van dit blok zijn donkerder getint dan de rest van het raster.

Boskalis
12

## Page 16
# Benadering – Gecontroleerde technieken (2/2)

- Convolutionele neurale netwerk-gebaseerde ML-model wordt gebruikt om corrosie detectie te modelleren.

- Verschillende architecturen zijn beschikbaar, elk met hun eigen voordelen en beperkingen [4].

- We gebruiken twee state-of-the-art-modellen: SAM2-Unet (gebruikmakend van SAM2 van Meta) [5] en DeepLabV3-Resnet101 (van Google developers) [6].

---

**Afbeelding 1:** Een close-upfoto van een oppervlak met corrosie. Het oppervlak heeft een onregelmatige, ruwe textuur met lichtgele en bruine kleuren, waarbij een witachtig gebied in het midden zichtbaar is.

**Afbeelding 2:** Een schematische weergave van een neuronale netwerkarchitectuur. De invoer (Input) bestaat uit drie knopen x₁, x₂, en x₃, die verbindingen hebben met vier verborgen (Hidden) knopen β₁ tot β₄. Deze verborgen knopen zijn verbonden met twee uitvoer (Output) knopen y₁ en y₂.

**Afbeelding 3:** Een raster van 5x5 cellen. De centrale 3x3 blok is gemarkeerd met een donkergroene kleur en bevat alle waarden gelijk aan 1. De randcellen zijn wit en bevatten de waarde 0.

---

Boskalis

## Page 17
# Benadering

## Ongecontroleerde leermethoden
- Grayscale Thresholding
- HSV Color Analysis
- Texture Analysis

## Gecontroleerde leermethoden
- SAM2-UNet
- DeepLabv3

## Page 18
# Benadering – Foutschattingen

- MAE-waarde geeft een directe maat voor de segmentatieaccuraatheid (gevoelig voor klassenimbalance) – Hoe lager, hoe beter.

## Vergelijking grondwaarheid en voorspelling

De afbeelding toont twee matrices: links de grondwaarheid (9 pixels) en rechts de voorspelling (10 pixels). De grondwaarheid bestaat uit een 3x3 raster met negen pixels waarvan er acht gelijk zijn aan 0 en één gelijk is aan 1. De voorspelling bestaat uit een 5x2 raster met tien pixels waarvan er zeven gelijk zijn aan 0 en drie gelijk zijn aan 1. De grondwaarheid is gemarkeerd met een donkergroene omlijning en de voorspelling met een donkerroze omlijning.

## MAE berekening

MAE = Mean Absolute Error = Mean(|Grondwaarheid - Voorspelling|) = 3 / 25 ≈ 0.120

## Opmerking

Let op: andere metrieken die we gebruikten, waaronder Dice en IoU, zijn in deze presentatie overgeslagen.

---

Boskalis
14

## Page 19
# Resultaten – Baseline Vergelijking

- Gebruikte een verhouding van 70-30 voor trainings- en testgegevens, met 51 afbeeldingen voor training en 22 afbeeldingen voor testen.
- De 51 afbeeldingen werden uitgebreid tot 255 afbeeldingen (verhouding 1:5) via afbeeldingstransformatie.
- Stelde een baseline-test in met volledig zwarte en volledig witte maskers.

## Afbeeldingen

De afbeeldingen tonen vier verschillende maskers:

- **Originele afbeelding**: Een kleurrijke afbeelding met donkere en rode vlekken op een grijze achtergrond.
- **Ground truth**: Een zwart-wit masker waarin de donkere vlekken van de originele afbeelding als zwarte gebieden zijn weergegeven, terwijl de rest wit is.
- **All Black**: Een volledig zwart masker.
- **All White**: Een volledig wit masker.

## MAE-waarden

| MAE | 0.682 | 0.318 |

**Opmerking**: Let op de aanwezigheid van klassenongelijkheid, met een voorkeur voor wit (meer geërodeerde afbeeldingen in het dataset).

---

*Boskalis*

## Page 20
# Resultaten – Onbewaakte Technieken

Deze pagina toont resultaten van verschillende onbewaakte technieken voor beeldanalyse, vergeleken met een ground truth. Er zijn vier rijen afbeeldingen, elk met zes kolommen: de oorspronkelijke afbeelding, de ground truth, en drie verschillende technieken (Grayscale Threshold, HSV Analysis, Texture Analysis). Onderaan staan de MAE-waarden voor elke techniek.

## Afbeeldingen

**Rij 1:**
- **Oorspronkelijke afbeelding:** Een textuur met donkere en oranje gebieden.
- **Ground truth:** Een zwart-wit masker dat de objecten in de oorspronkelijke afbeelding aanduidt.
- **Grayscale Threshold:** Een zwart-wit beeld waarin de contrasten zijn versterkt, maar er is een duidelijke onduidelijkheid in de randen.
- **HSV Analysis:** Een zwart-wit beeld met een sterk contrast, maar met veel ruis of onregelmatigheden.
- **Texture Analysis:** Een zwart-wit beeld dat de textuur van het object benadrukt, met duidelijke randen.

**Rij 2:**
- **Oorspronkelijke afbeelding:** Een oppervlak met oranje en gele vlekken.
- **Ground truth:** Een zwart-wit masker dat de vlekken aanduidt.
- **Grayscale Threshold:** Een zwart-wit beeld met een onduidelijk contrast, waarbij sommige vlekken niet goed worden geïdentificeerd.
- **HSV Analysis:** Een bijna volledig zwart beeld, wat suggereert dat de techniek slecht werkt voor deze afbeelding.
- **Texture Analysis:** Een zwart-wit beeld met een duidelijke structuur, maar met veel ruis.

**Rij 3:**
- **Oorspronkelijke afbeelding:** Een oppervlak met witte vlekken en donkere vormen.
- **Ground truth:** Een zwart-wit masker dat de witte vlekken aanduidt.
- **Grayscale Threshold:** Een zwart-wit beeld met een duidelijke structuur, maar met onduidelijke randen.
- **HSV Analysis:** Een bijna volledig zwart beeld, wat suggereert dat de techniek slecht werkt voor deze afbeelding.
- **Texture Analysis:** Een zwart-wit beeld met een duidelijke structuur en randen.

**Rij 4:**
- **Oorspronkelijke afbeelding:** Een donkere vorm met een lichtere kern.
- **Ground truth:** Een zwart-wit masker dat de vorm aanduidt.
- **Grayscale Threshold:** Een zwart-wit beeld met een duidelijke structuur en randen.
- **HSV Analysis:** Een bijna volledig zwart beeld, wat suggereert dat de techniek slecht werkt voor deze afbeelding.
- **Texture Analysis:** Een zwart-wit beeld met een duidelijke structuur en randen.

## MAE-waarden

- Grayscale Threshold: 0.233
- HSV Analysis: 0.565
- Texture Analysis: 0.275

## Page 21
# Resultaten – Gecontroleerde technieken

De afbeelding toont een vergelijking van de resultaten van twee verschillende diepelerenmodellen, SAM2-UNet en Deeplabv3-resnet101, op basis van vier voorbeelden van corrosie op metalen oppervlakken. De resultaten worden vergeleken met de originele afbeeldingen en de bijbehorende ground truth (het juiste antwoord).

## Voorbeelden

Er zijn vier rijen met elk twee kolommen: de originele afbeelding en de ground truth. Daarnaast zijn er twee kolommen voor de voorspellingen van de modellen.

### Rij 1
- **Originele afbeelding**: Een metalen oppervlak met zichtbare corrosie, waarbij de corrosie zich voornamelijk in de rechterbovenhoek bevindt.
- **Ground truth**: Een zwart-wit masker dat de locatie van de corrosie aangeeft.

### Rij 2
- **Originele afbeelding**: Een metalen oppervlak met uitgebreide, oranjebruine corrosie.
- **Ground truth**: Een zwart-wit masker dat de locatie van de corrosie aangeeft.

### Rij 3
- **Originele afbeelding**: Een metalen oppervlak met een lange, horizontale vlek en enkele kleinere vlekken.
- **Ground truth**: Een zwart-wit masker dat de locatie van de corrosie aangeeft.

### Rij 4
- **Originele afbeelding**: Een metalen oppervlak met een grote, donkere vlek die lijkt op corrosie.
- **Ground truth**: Een zwart-wit masker dat de locatie van de corrosie aangeeft.

## Voorspellingen

De voorspellingen van de twee modellen worden vergeleken met de ground truth. De SAM2-UNet-model geeft een voorspelling die nauwkeuriger lijkt te zijn dan de voorspelling van het Deeplabv3-resnet101-model, zoals aangegeven door de MAE-waarden.

## Metrieken

De gemiddelde absolute fout (MAE) voor beide modellen is als volgt:
- SAM2-UNet: 0.049
- Deeplabv3-resnet101: 0.047

Deze waarden suggereren dat het Deeplabv3-resnet101-model een iets betere voorspelling geeft, maar de tekst in de afbeelding stelt dat de voorspellingen van SAM2-UNet de corrosie zelfs beter vastleggen.

## Conclusie

De afbeelding illustreert dat beide modellen goed presteren bij het detecteren van corrosie op metalen oppervlakken. De SAM2-UNet-model lijkt in sommige gevallen een betere voorspelling te geven, hoewel de MAE-waarde iets hoger is dan die van het Deeplabv3-resnet101-model.

## Page 22
# Takeaways

- Onsuperviseerde leermethoden waren onvoldoende voor nauwkeurige en betrouwbare corrosie detectie.
- Overgang naar supervisie leerbenaderingen met state-of-the-art modellen leverde meer nauwkeurige en generaliseerbare resultaten op.
- AI-modellen toonden potentieel om de corrosie detectie te automatiseren en te verbeteren.

## Page 23
# Toekomstige richtingen

- Uitbreiden van de classificatie om corrosie, roest, mariene groei, gaten en geschilderde oppervlakken te omvatten.
- Gebruik maken van dieptedata uit stereovisie of andere beeldtechnieken om de diepte van pitting nauwkeurig te meten.
- Automatiseren van inspecties met behulp van AUV-technologie.
- Verbeteren van rapportvisualisaties om de leesbaarheid voor klanten te verhogen.

---

Boskalis  
19

## Page 24
# Op de horizon

**Predictieve onderhoud**

**Digitale tweeling**

**Automatisering inspectie**

- Corrosie detectie
- AUV

**Verbeter rapportage**

- Diepte / dikte meting
- Omgeving

Boskalis
20

## Page 25
# Op de horizon

## Predictieve onderhoud

### Digitale tweeling

- **Automatisering inspectie**
  - Corrosie detectie
  - AUV

- **Verbeter rapportage**

- **Diepte / dikte meting**

- **Omgeving**

We zoeken naar samenwerkingen om onze plannen verder te ontwikkelen.

## Page 26
# Op de horizon

Corrosie detectie → Automatische inspectie → ... → Digitale tweeling → Predictieve onderhoud

We zoeken naar samenwerkingen om onze plannen verder te ontwikkelen.

Neem contact op:
prashanth.lakshmi.narasimhan@boskalis.com / sebastian.henrion@boskalis.com

## Page 27
# Referenties

[1] Grayscale Thresholding, https://learnopencv.com/otsu-thresholding-with-opencv/

[2] Durairaj, Hema. (2020). using HSV Color Space. Science & Technology Journal. 7. 37-41. 10.22232/stj.2019.07.01.05.

[3] Jain, Anil K., and Farshid Farrokhnia. "Unsupervised Texture Segmentation Using Gabor Filters." Pattern Recognition 24, no.12 (January 1991): 1167–86. https://doi.org/10.1016/0031-3203(91)90143-S.

[4] L. Alzubaidi et al., “Review of deep learning: concepts, CNN architectures, challenges, applications, future directions,” J Big Data, vol. 8, no. 1, p. 53, Mar. 2021, doi: 10.1186/s40537-021-00444-8.

[5] X. Xiong et al., “SAM2-UNet: Segment Anything 2 Makes Strong Encoder for Natural and Medical Image Segmentation,” Aug. 16, 2024, arXiv: arXiv:2408.08870. http://arxiv.org/abs/2408.08870.

[6] L.-C. Chen, G. Papandreou, F. Schroff, and H. Adam, “Rethinking Atrous Convolution for Semantic Image Segmentation,” Dec. 05, 2017, arXiv: arXiv:1706.05587. http://arxiv.org/abs/1706.05587

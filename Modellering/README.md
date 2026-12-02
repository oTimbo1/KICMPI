# PDF-classificatiemodel

## Wat doet het?
- Leest PDF's uit een map, ook uit submappen.
- Haalt tekst uit normale PDF's.
- Gebruikt OCR voor pagina's die voornamelijk uit scans bestaan.
- Kent meerdere tags toe binnen drie aparte groepen: kennisgebied, programma en project.
- Schrijft de resultaten naar een CSV-bestand.

## Installatie

1. Installeer Python 3.10 of nieuwer.
2. Installeer de Python-pakketten:

   ```bash
   pip install -r requirements.txt
   ```

3. Installeer daarnaast Tesseract OCR op de computer.
4. Installeer bij Tesseract ook de Nederlandse taaldata (`nld`). De Engelse taaldata (`eng`) is optioneel maar nuttig voor gemengde documenten.
5. Als Tesseract niet automatisch wordt gevonden, stel dan in `pdf_classifier.py` bij pytesseract het pad naar `tesseract.exe` in.

## Uitvoeren

```bash
python pdf_classifier.py --input "./pdfs" --output "resultaten.csv"
```

De eerste keer wordt het taalmodel gedownload. Daarvoor is internet nodig. Daarna kan het model lokaal draaien.

## Drempels aanpassen

Voorbeeld:

```bash
python pdf_classifier.py --input "./pdfs" --knowledge-threshold 0.40 --program-threshold 0.43 --project-threshold 0.43
```

Een hogere drempel geeft meestal minder tags. Een lagere drempel geeft meestal meer tags.

## Belangrijke beperking

Dit is een eerste semantische classificatieversie zonder training op jullie eigen voorbeelden. De scores zijn cosine-gelijkenisscores en geen betrouwbare kansen. Beoordeel een eerste set resultaten handmatig en stel de drempels en tagbeschrijvingen bij. Met een dataset van PDF's plus gecontroleerde tags kan daarna een echt supervised multi-label model worden getraind en geëvalueerd.

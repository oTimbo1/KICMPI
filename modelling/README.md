# Documenttags trainen en evalueren

De webapp extraheert inhoud, maakt chunks, genereert BGE-M3-embeddings en
bewaart de chunks en hun vectoren in Qdrant. Upload de gelabelde documenten
eenmalig via de webapp en wacht tot de jobs klaar zijn. Gebruik voor alle
bestanden hetzelfde embeddingmodel en schakel mock-embeddings uit vóór ingestie.
Als de documenten al verwerkt zijn, kun je meteen trainen.

Het script leest de opgeslagen vectoren uit Qdrant. Het koppelt
`labels.json` op de oorspronkelijke bestandsnaam (`source`) en controleert
tags tegen `taxonomy.json`. Gebruik één opgeslagen document per bestandsnaam.
Ontbrekende bestanden en dubbele documenten onderbreken de training zodat de
evaluatie het volledige gekozen corpus gebruikt.

Voer vanaf de hoofdmap van de repository uit op de Docker-host, met een Python 3.10+
omgeving en toegang tot de Qdrant-HTTP-poort.

```bash
python -m pip install -r modelling/requirements.txt
python modelling/train_tags.py --output /tmp/kicmpi-tag-model
```

Standaard leest het script `http://localhost:6333` en de collectie
`kicmpi_documents`. Gebruik `--qdrant-url` en `--collection` als jouw
Compose-configuratie andere waarden gebruikt.

Per document berekent het script de gemiddelde chunkvector. Logistische
regressie en gradient boosting trainen elk één binaire classificator per
trainbare tag. Beide krijgen dezelfde reproduceerbare, willekeurige
80/20-split per document (seed 42). Met 20 bestanden zijn dat 16
trainingsbestanden en 4 testbestanden. Een tag zonder positieve
trainingsvoorbeelden krijgt altijd een negatieve voorspelling. Een tag die
op elk trainingsbestand staat, krijgt altijd een positieve voorspelling.
De taxonomie kan ook tags bevatten waarvoor nog geen enkel document is
gelabeld. Die tags vallen buiten de modeluitvoer.

`report.json` bevat de split, het aantal chunks per document, micro-F1 over
alle gebruikte tags, macro-F1 over trainbare tags met positieve
testvoorbeelden, scores en aantallen per tag en voorspellingen per
testbestand. Een tag zonder positieve tests krijgt geen score per tag.
Gebruik de testset om de vaste modelinstellingen te evalueren. Voor
latere afstemming van modellen of drempels is extra validatiedata nodig.
Bij vier testbestanden kan één document de scores sterk beïnvloeden.

De twee `.joblib`-bestanden bevatten de modellen, de tagvolgorde en de
informatie om van documentvectoren naar tags te gaan. Voorspelling gebruikt
dezelfde gemiddelde chunkvector en dezelfde embeddingconfiguratie als de
training. Gebruik de modellen in dezelfde Python-pakketomgeving.

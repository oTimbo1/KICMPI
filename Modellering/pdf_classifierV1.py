import argparse
import logging
import re
import io

from pathlib import Path

import fitz
import numpy as np
import pandas as pd
import pytesseract

from PIL import Image, ImageOps, ImageEnhance
from sentence_transformers import SentenceTransformer

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"

DEFAULT_THRESHOLDS = {
    "kennisgebied": 0.5,
    "programma": 0.5,
    "project": 0.5
}

MAX_TAGS = {"kennisgebied": 4, "programma": 2, "project": 3}

TAGS = {
    "kennisgebied": {
        "Flensmanagement": "Flensverbindingen, pakkingen, boutverbindingen en afdichting",
        "Industrieel reinigen": "Industriële reiniging, hogedrukreiniging en chemische reiniging",
        "Inspectie & NDT": "Technische inspectie, niet-destructief onderzoek en ultrasoon onderzoek",
        "Asset Integrity": "Integriteit, betrouwbaarheid, levensduur en veiligheid van installaties",
        "Smart Maintenance": "Slim onderhoud, predictive maintenance en digitalisering",
        "Industriële robotica": "Industriële robots, automatisering en cobots",
        "Drones & inspectie": "Drones, UAV, luchtinspecties en inspecties op afstand",
        "Werken op hoogte": "Steigers, valbeveiliging en rope access",
        "Isolatie": "Thermische isolatie, industriële isolatie en isolatiematerialen",
        "Corrosie & coating": "Corrosie, roest, coatings en oppervlaktebehandeling",
        "ATEX & veiligheid": "Explosieve atmosferen, explosieveiligheid en industriële veiligheid",
        "Condition Monitoring": "Conditiebewaking, trillingsmetingen, sensoren en machine monitoring",
        "Onderhoudsmanagement": "Onderhoudsstrategie, onderhoudsplanning en onderhoudsprocessen",
        "AI & Data": "Artificial intelligence, machine learning, data science en data-analyse",
        "Circulair onderhoud": "Circulaire economie, hergebruik, recycling en duurzaam onderhoud",
        "Fugitieve emissies & lekdichtheid": "Lekkages, LDAR, gasdetectie en lekdichtheid",
        "Functionele veiligheid (SIL)": "Safety Integrity Level en veiligheidssystemen",
        "Wet- & regelgeving (CSRD, GACS, Arbobesluit)": "Wetgeving, regelgeving, normen en compliance",
        "Brandbeveiliging": "Brandpreventie, branddetectie en brandbestrijding",
        "Instrumentatie & regelkleppen": "Instrumentatie, regelkleppen en procesregeling",
        "Connectiviteit & IoT": "Internet of Things, communicatie en sensornetwerken",
        "Meet- & analysetechniek": "Meettechnieken, meetinstrumenten en kalibratie",
        "Maritieme corrosie": "Corrosie, schepen, offshore en zoutwater",
        "Waterstof & energietransitie": "Waterstof, duurzame energie en verduurzaming",
        "Water & milieu": "Waterkwaliteit, waterbehandeling en milieutechnologie",
        "Roterend materieel & smeertechniek": "Pompen, compressoren, turbines, lagers en smering",
        "Elektrische installaties & hoogspanning": "Elektrotechniek, hoogspanning en stroomvoorziening",
        "Lassen": "Lastechniek, lasverbindingen, lasinspectie en metaalbewerking",
        "Turnarounds & projectplanning": "Onderhoudsstops, shutdowns en projectplanning",
        "Civiele werken, graven & tijdelijke voorzieningen": "Civiele techniek, graafwerkzaamheden en infrastructuur",
        "Vakmanschap & arbeidsmarkt": "Technisch personeel, opleidingen, vaardigheden en arbeidsmarkt"
    },
    "programma": {
        "Innovatiehub voor Techniek & Veiligheid (ITV)": "Technische innovatie en industriële veiligheid",
        "Robotica & AI Lab": "Kunstmatige intelligentie, robots en automatisering",
        "Corrosielab": "Corrosieonderzoek, materiaalonderzoek en coatings",
        "Circulair Lab": "Circulaire economie, hergebruik en duurzame materialen"
    },
    "project": {
        "IRI (Industriële Robotica Innovatie)": "Robotontwikkeling en industriële automatisering",
        "Interreg Circulair Onderhoud": "Circulaire onderhoudstechnieken en hergebruik",
        "Interreg Smart Tooling": "Slimme gereedschappen, inspectierobots en automatisering",
        "Smart Maintenance Labs (OPZuid)": "Slimme onderhoudstechnologie en innovatie",
        "Project 6-25 (energie)": "Energiebesparing, energie-efficiëntie en verduurzaming",
        "Maintenance Value Park Terneuzen": "Industrieel onderhoud en samenwerking",
        "Test- en Onderzoekscentrum (ITV)": "Technische experimenten, onderzoek en testen",
        "Technologie Fieldlab (ITV)": "Praktijkonderzoek, technologieontwikkeling en innovatie"
    }
}


# ==================================================
# TEKST OPSCHONEN
# ==================================================

def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()


# ==================================================
# OCR CONTROLEREN
# ==================================================

def check_ocr(language):
    try:
        available = pytesseract.get_languages(config="")
        missing = set(language.split("+")) - set(available)

        if missing:
            logging.warning(f"OCR-taalpakketten ontbreken: {', '.join(missing)}")
            return False

        return True

    except Exception as error:
        logging.warning(f"OCR niet beschikbaar: {error}")
        return False


# ==================================================
# OCR UITVOEREN
# ==================================================

def ocr_page(page, language):
    best_text = ""

    for dpi in [300, 400]:
        pixmap = page.get_pixmap(dpi=dpi)
        image = Image.open(io.BytesIO(pixmap.tobytes("png")))
        image = ImageOps.autocontrast(ImageOps.grayscale(image))
        image = ImageEnhance.Contrast(image).enhance(1.5)

        for psm in [6, 11]:
            try:
                text = clean_text(pytesseract.image_to_string(
                    image, lang=language, config=f"--oem 3 --psm {psm}"
                ))

                if len(text) > len(best_text):
                    best_text = text

                if len(best_text) >= 80:
                    return best_text

            except Exception as error:
                logging.warning(f"OCR-fout: {error}")
                return best_text

    return best_text


# ==================================================
# PDF UITLEZEN
# ==================================================

def extract_pdf(path, language, min_chars, ocr_available):
    texts = []
    native_pages = ocr_pages = empty_pages = 0

    with fitz.open(path) as document:
        total_pages = len(document)

        for page in document:
            text = clean_text(page.get_text("text"))
            used_ocr = False

            if len(text) < min_chars and ocr_available:
                scanned = ocr_page(page, language)

                if len(scanned) > len(text):
                    text, used_ocr = scanned, True

            if not text:
                empty_pages += 1
            elif used_ocr:
                ocr_pages += 1
            else:
                native_pages += 1

            texts.append(text)

    extraction = (
        "Tekst + OCR" if native_pages and ocr_pages else
        "OCR" if ocr_pages else
        "Tekst" if native_pages else "Geen tekst"
    )

    text = clean_text(" ".join(texts))

    return text, {
        "extractie": extraction,
        "aantal_paginas": total_pages,
        "tekst_paginas": native_pages,
        "ocr_paginas": ocr_pages,
        "lege_paginas": empty_pages,
        "aantal_tekens": len(text)
    }


# ==================================================
# DOCUMENT EMBEDDING
# ==================================================

def document_embedding(model, text, batch_size):
    words = text.split()
    chunks = []

    for i in range(0, len(words), 130):
        chunks.append(" ".join(words[i:i + 160]))

        if i + 160 >= len(words):
            break

    embeddings = model.encode(
        chunks,
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    embedding = np.mean(embeddings, axis=0)

    return embedding / max(np.linalg.norm(embedding), 1e-12)


# ==================================================
# TAG EMBEDDINGS
# ==================================================

def prepare_labels(model, batch_size):
    return {
        group: model.encode(
            [f"{name}. {description}" for name, description in tags.items()],
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        for group, tags in TAGS.items()
    }


# ==================================================
# DOCUMENTEN CLASSIFICEREN
# ==================================================

def classify_documents(input_dir, output_csv, model_name, thresholds,
                       ocr_language, min_text_chars, batch_size):

    files = sorted(
        p for p in input_dir.rglob("*")
        if p.suffix.lower() == ".pdf" and p.is_file()
    )

    if not files:
        logging.warning("Geen PDF-bestanden gevonden.")
        return

    ocr_available = check_ocr(ocr_language)

    model = SentenceTransformer(model_name)
    label_embeddings = prepare_labels(model, batch_size)

    records = []
    successful = 0

    print(f"OCR beschikbaar: {ocr_available}")
    print(f"Aantal PDF-bestanden: {len(files)}")

    for index, path in enumerate(files, 1):

        print(f"\n{'=' * 90}")
        print(f"[{index}/{len(files)}] {path.name}")

        record = {"Bestandsnaam": path.name}
        rankings = {group: [] for group in TAGS}

        try:
            text, metadata = extract_pdf(
                path, ocr_language, min_text_chars, ocr_available
            )

            print(f"Extractie: {metadata['extractie']}")
            print(f"Pagina's: {metadata['aantal_paginas']}")
            print(f"OCR-pagina's: {metadata['ocr_paginas']}")
            print(f"Tekens: {metadata['aantal_tekens']}")

            if len(text) < 30:
                logging.warning("Te weinig tekst voor classificatie.")

            else:
                embedding = document_embedding(model, text, batch_size)

                for group, tags in TAGS.items():
                    scores = label_embeddings[group] @ embedding

                    rankings[group] = sorted(
                        zip(tags.keys(), scores),
                        key=lambda item: item[1],
                        reverse=True
                    )

                successful += 1

        except Exception as error:
            logging.error(f"{path.name}: {error}")
            rankings = {group: [] for group in TAGS}

        # Alle tags tonen in de terminal
        for group, ranked in rankings.items():

            selected = [
                (name, score) for name, score in ranked
                if score >= thresholds[group]
            ][:MAX_TAGS[group]]

            selected_names = {name for name, _ in selected}

            print(f"\n{group.upper()} | Drempel: {thresholds[group]}")
            print("-" * 90)

            for name, score in ranked:
                marker = "[TOEGEKEND]" if name in selected_names else ""
                print(f"{name:<65} {score:.4f} {marker}")

            # Alleen de beste tag opslaan in de CSV
            column = group.capitalize()

            if ranked:
                best_name, best_score = ranked[0]

                record[column] = best_name
                record[f"{column} score"] = round(float(best_score), 4)

            else:
                record[column] = ""
                record[f"{column} score"] = None

        records.append(record)

    # ==================================================
    # CSV EXPORTEREN
    # ==================================================

    columns = [
        "Bestandsnaam",
        "Kennisgebied",
        "Kennisgebied score",
        "Programma",
        "Programma score",
        "Project",
        "Project score"
    ]

    df = pd.DataFrame(records, columns=columns)

    output_csv.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(
        output_csv,
        index=False,
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
        na_rep=""
    )

    print(f"\n{'=' * 90}")
    print("CLASSIFICATIE VOLTOOID")
    print(f"Documenten: {len(records)}")
    print(f"Succesvol: {successful}")
    print(f"Niet geclassificeerd: {len(records) - successful}")
    print(f"CSV opgeslagen: {output_csv.resolve()}")


# ==================================================
# MAIN
# ==================================================

def main():
    parser = argparse.ArgumentParser(description="PDF-classificatie met vaste tags")

    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="resultaten.csv")
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--ocr-language", default="nld+eng")
    parser.add_argument("--min-text-chars", type=int, default=80)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--knowledge-threshold", type=float, default=DEFAULT_THRESHOLDS["kennisgebied"])
    parser.add_argument("--program-threshold", type=float, default=DEFAULT_THRESHOLDS["programma"])
    parser.add_argument("--project-threshold", type=float, default=DEFAULT_THRESHOLDS["project"])

    args = parser.parse_args()
    input_dir = Path(args.input)

    if not input_dir.is_dir():
        parser.error(f"Inputmap bestaat niet: {input_dir}")

    thresholds = {
        "kennisgebied": args.knowledge_threshold,
        "programma": args.program_threshold,
        "project": args.project_threshold
    }

    classify_documents(
        input_dir, Path(args.output), args.model, thresholds,
        args.ocr_language, args.min_text_chars, args.batch_size
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    main()
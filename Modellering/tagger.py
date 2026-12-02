import argparse
import csv
import difflib
import hashlib
import io
import json
import logging
import re
from pathlib import Path

import numpy as np
import pymupdf
import pytesseract
from PIL import Image, ImageOps

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MAX_TAGS = {"kennisgebied": 5}

# Oude taggroepen die automatisch in kennisgebied worden opgenomen
LEGACY_GROUPS = {"programma": "kennisgebied", "project": "kennisgebied"}

TAGS = {
    "kennisgebied": {
        "Flens & lekdichtheid": "Flensverbindingen, pakkingen, boutverbindingen, afdichting, lekkages, LDAR en gasdetectie",
        "Industrieel reinigen": "Industriële reiniging, hogedrukreiniging en chemische reiniging",
        "Inspectie & NDT": "Technische inspectie, niet-destructief en ultrasoon onderzoek, drones, UAV en inspecties op afstand",
        "Asset Integrity & Corrosie": "Integriteit, betrouwbaarheid, levensduur van installaties, corrosie, roest, coatings, isolatie, ook bij schepen, offshore en zoutwater",
        "Smart Maintenance & Monitoring": "Slim en predictive maintenance, digitalisering, conditiebewaking, trillingsmetingen, sensoren, IoT en meettechniek",
        "Onderhoudsmanagement": "Onderhoudsstrategie, onderhoudsplanning, onderhoudsprocessen, turnarounds en shutdowns",
        "Robotica & Automatisering": "Industriële robots, cobots, inspectierobots, slimme gereedschappen en automatisering",
        "AI & Data": "Artificial intelligence, machine learning, data science en data-analyse",
        "Veiligheid": "Industriële veiligheid, ATEX, SIL, functionele veiligheid, brandbeveiliging en werken op hoogte",
        "Regelgeving": "Wetgeving, normen, compliance, CSRD, GACS en Arbobesluit",
        "Energie & Milieu": "Waterstof, energietransitie, energiebesparing, verduurzaming, waterkwaliteit en milieutechnologie",
        "Circulair onderhoud": "Circulaire economie, hergebruik, recycling en duurzaam onderhoud",
        "Machines & Installaties": "Roterende machines, pompen, lagers, smering, elektrotechniek, hoogspanning, instrumentatie, regelkleppen en lassen",
        "Civiele werken": "Civiele techniek, graafwerkzaamheden en infrastructuur",
        "Vakmanschap": "Technisch personeel, opleidingen, vaardigheden en arbeidsmarkt",
        "Innovatie & Testen": "ITV, Maintenance Value Park Terneuzen, testcentrum, fieldlab, praktijkonderzoek en samenwerking",
    },
}

TAG_ALIASES = {
    "kennisgebied": {
        # Flens & lekdichtheid
        "Flensmanagement": "Flens & lekdichtheid",
        "Lekdetectie": "Flens & lekdichtheid",
        "Fugitieve emissies & lekdichtheid": "Flens & lekdichtheid",
        # Inspectie & NDT
        "NDT": "Inspectie & NDT",
        "NDO": "Inspectie & NDT",
        "niet-destructief onderzoek": "Inspectie & NDT",
        "Drone-inspectie": "Inspectie & NDT",
        "Drones & inspectie": "Inspectie & NDT",
        "drone-inspecties": "Inspectie & NDT",
        # Asset Integrity & Corrosie
        "Asset Integrity": "Asset Integrity & Corrosie",
        "Corrosie": "Asset Integrity & Corrosie",
        "Corrosie & coating": "Asset Integrity & Corrosie",
        "corrosie en coating": "Asset Integrity & Corrosie",
        "Maritieme corrosie": "Asset Integrity & Corrosie",
        "Isolatie": "Asset Integrity & Corrosie",
        "Corrosielab": "Asset Integrity & Corrosie",
        # Smart Maintenance & Monitoring
        "Smart Maintenance": "Smart Maintenance & Monitoring",
        "slim onderhoud": "Smart Maintenance & Monitoring",
        "Conditiebewaking": "Smart Maintenance & Monitoring",
        "Condition Monitoring": "Smart Maintenance & Monitoring",
        "conditiemonitoring": "Smart Maintenance & Monitoring",
        "Connectiviteit & IoT": "Smart Maintenance & Monitoring",
        "Meettechniek": "Smart Maintenance & Monitoring",
        "Meet- & analysetechniek": "Smart Maintenance & Monitoring",
        "Smart Maintenance Labs": "Smart Maintenance & Monitoring",
        "Smart Maintenance Labs (OPZuid)": "Smart Maintenance & Monitoring",
        # Onderhoudsmanagement
        "Turnarounds": "Onderhoudsmanagement",
        "Turnarounds & projectplanning": "Onderhoudsmanagement",
        # Robotica & Automatisering
        "Robotica": "Robotica & Automatisering",
        "Industriële robotica": "Robotica & Automatisering",
        "Robotica & AI Lab": "Robotica & Automatisering",
        "IRI": "Robotica & Automatisering",
        "IRI (Industriële Robotica Innovatie)": "Robotica & Automatisering",
        "Smart Tooling": "Robotica & Automatisering",
        "Interreg Smart Tooling": "Robotica & Automatisering",
        # Veiligheid
        "ATEX & veiligheid": "Veiligheid",
        "SIL": "Veiligheid",
        "Functionele veiligheid (SIL)": "Veiligheid",
        "Brandbeveiliging": "Veiligheid",
        "Werken op hoogte": "Veiligheid",
        # Regelgeving
        "Wet- & regelgeving (CSRD, GACS, Arbobesluit)": "Regelgeving",
        # Energie & Milieu
        "Waterstof & energietransitie": "Energie & Milieu",
        "Water & milieu": "Energie & Milieu",
        "Project 6-25": "Energie & Milieu",
        "Project 6-25 (energie)": "Energie & Milieu",
        # Circulair onderhoud
        "Circulair Lab": "Circulair onderhoud",
        "Circulair Onderhoud": "Circulair onderhoud",
        "Interreg Circulair Onderhoud": "Circulair onderhoud",
        # Machines & Installaties
        "Roterende machines": "Machines & Installaties",
        "Roterend materieel & smeertechniek": "Machines & Installaties",
        "Elektrotechniek": "Machines & Installaties",
        "Elektrische installaties & hoogspanning": "Machines & Installaties",
        "Instrumentatie": "Machines & Installaties",
        "Instrumentatie & regelkleppen": "Machines & Installaties",
        "Lassen": "Machines & Installaties",
        # Civiele werken
        "Civiele werken, graven & tijdelijke voorzieningen": "Civiele werken",
        # Vakmanschap
        "Vakmanschap & arbeidsmarkt": "Vakmanschap",
        # Innovatie & Testen
        "ITV": "Innovatie & Testen",
        "Innovatiehub voor Techniek & Veiligheid (ITV)": "Innovatie & Testen",
        "Maintenance Value Park": "Innovatie & Testen",
        "Maintenance Value Park Terneuzen": "Innovatie & Testen",
        "Testcentrum ITV": "Innovatie & Testen",
        "Test- en Onderzoekscentrum (ITV)": "Innovatie & Testen",
        "Test- & Onderzoekcentrum": "Innovatie & Testen",
        "Test- & Onderzoekscentrum": "Innovatie & Testen",
        "Fieldlab ITV": "Innovatie & Testen",
        "Technologie Fieldlab (ITV)": "Innovatie & Testen",
    },
}


def pdf_files(folder):
    return sorted(path for path in folder.rglob("*") if path.is_file() and path.suffix.lower() == ".pdf")


def normalize_name(name):
    """Hoofdletter-, punt-, streepje- en underscore-onafhankelijke bestandsnaam."""
    return re.sub(r"[^a-z0-9/]+", "_", name.replace("\\", "/").casefold()).strip("_")


def load_labels(source, folder, files):
    documents = json.loads(source.read_text(encoding="utf-8-sig"))["documenten"]
    if not isinstance(documents, list) or not documents:
        raise ValueError(f"{source}: verwacht een gevulde lijst 'documenten'.")
    lookup = {
        group: {name.casefold(): tag for name, tag in (
            {tag: tag for tag in tags} | TAG_ALIASES[group]
        ).items()}
        for group, tags in TAGS.items()
    }

    paths, display = {}, {}
    for path in files:
        relative = path.relative_to(folder).as_posix()
        display[normalize_name(relative)] = relative
        for key in (path.name, relative):
            paths.setdefault(normalize_name(key), set()).add(path)

    references, missing, seen = {}, [], set()
    for row in documents:
        name = row["bestand"].strip().replace("\\", "/")
        key = normalize_name(name)
        if not key or key in seen:
            raise ValueError(f"{source}: lege of dubbele bestandsnaam {name!r}.")
        seen.add(key)

        groups = row["tags"]
        if not isinstance(groups, dict) or not TAGS.keys() <= groups.keys():
            raise ValueError(f"{name}: vul alle taggroepen in.")
        unknown_groups = groups.keys() - TAGS.keys() - LEGACY_GROUPS.keys()
        if unknown_groups:
            raise ValueError(f"{name}: onbekende taggroep(en) {sorted(unknown_groups)}.")

        reference = {group: set() for group in TAGS}
        for source_group, labels in groups.items():
            group = LEGACY_GROUPS.get(source_group, source_group)
            if not isinstance(labels, list):
                raise ValueError(f"{name}: verwacht een lijst bij {source_group}.")
            for label in labels:
                label_key = " ".join(label.split()).casefold() if isinstance(label, str) else ""
                if label_key not in lookup[group]:
                    raise ValueError(f"{name}: onbekende tag {label!r} bij {source_group}.")
                reference[group].add(lookup[group][label_key])

        matches = paths.get(key, set())
        if not matches:
            close = difflib.get_close_matches(key, list(display), n=1, cutoff=0.6)
            hint = f" Bedoelde je {display[close[0]]!r}?" if close else ""
            logging.warning("%s: pdf niet gevonden in de map, wordt overgeslagen.%s", name, hint)
            missing.append(name)
            continue
        if len(matches) > 1:
            raise ValueError(f"{name}: gebruik een relatief pad voor deze dubbele bestandsnaam.")
        path = next(iter(matches))
        if path in references:
            raise ValueError(f"{name}: deze pdf is al gelabeld.")
        references[path] = reference
    return references, missing


def detect_ocr(language):
    try:
        if set(language.split("+")) <= set(pytesseract.get_languages()):
            return True
    except (pytesseract.TesseractNotFoundError, pytesseract.TesseractError):
        pass
    logging.warning("OCR is niet beschikbaar voor %s.", language)
    return False


def extract_text(path, language, ocr):
    with pymupdf.open(path) as pdf:
        pages = [" ".join(page.get_text().split()) for page in pdf]
        native_text = " ".join(pages).strip()

        if not ocr or len(native_text) >= 30:
            return native_text

        for index, page in enumerate(pdf):
            image = ImageOps.autocontrast(Image.open(io.BytesIO(
                page.get_pixmap(dpi=300, colorspace=pymupdf.csGRAY).tobytes("png")
            )))

            try:
                if image.height > image.width:
                    try:
                        orientation = pytesseract.image_to_osd(
                            image,
                            config="--dpi 300",
                            output_type=pytesseract.Output.DICT,
                        )
                        image = image.rotate(-orientation["rotate"], expand=True)
                    except pytesseract.TesseractError:
                        pass

                scanned = pytesseract.image_to_string(
                    image, lang=language, config="--psm 11"
                )
                pages[index] = max(pages[index], " ".join(scanned.split()), key=len)
            except pytesseract.TesseractError as error:
                logging.warning("%s, pagina %d: %s", path.name, page.number + 1, error)

        return " ".join(pages).strip()


def document_vectors(files, model, language, ocr):
    vectors = {}
    tokenizer = model.tokenizer
    chunk_size = model.max_seq_length - tokenizer.num_special_tokens_to_add(pair=False)
    for path in files:
        try:
            text = extract_text(path, language, ocr)
        except (OSError, RuntimeError, ValueError) as error:
            logging.warning("%s: %s", path.name, error)
            continue
        if len(text) < 30:
            logging.warning("%s: te weinig tekst.", path.name)
            continue

        tokens = tokenizer.encode(text, add_special_tokens=False, truncation=False, verbose=False)
        chunks = tokenizer.batch_decode([
            tokens[start:start + chunk_size] for start in range(0, len(tokens), chunk_size)
        ])
        if not chunks:
            continue
        vector = model.encode(chunks, normalize_embeddings=True, show_progress_bar=False).mean(axis=0)
        vectors[path] = vector / max(np.linalg.norm(vector), 1e-12)
    return vectors


def train_models(vectors, references):
    from sklearn.linear_model import LogisticRegression

    models = {}
    for group, tags in TAGS.items():
        for tag in tags:
            targets = [int(tag in references[path][group]) for path in vectors]
            if targets.count(1) >= 2 and targets.count(0) >= 2:
                models[group, tag] = LogisticRegression(class_weight="balanced").fit(
                    list(vectors.values()), targets
                )
    if not models:
        raise ValueError("Voeg per trainbare tag minstens twee leesbare positieve en twee negatieve voorbeelden toe.")
    return models


def calibrate(similarity, midpoint, scale):
    """Zet een cosine-similarity om naar een pseudo-kans, zodat zero-shot- en
    getrainde tags dezelfde schaal (0-1) delen. similarity == midpoint geeft 0,5."""
    return float(1.0 / (1.0 + np.exp(-(similarity - midpoint) / scale)))


def predict(vectors, model, trained, threshold, midpoint, scale):
    tag_keys = [(group, tag) for group, tags in TAGS.items() for tag in tags]
    descriptions = [f"{tag}. {TAGS[group][tag]}" for group, tag in tag_keys]
    tag_vectors = model.encode(descriptions, normalize_embeddings=True, show_progress_bar=False)
    predictions, best = {}, {}
    for path, vector in vectors.items():
        scores = {group: {} for group in TAGS}
        for (group, tag), similarity in zip(tag_keys, tag_vectors @ vector):
            classifier = trained.get((group, tag))
            scores[group][tag] = (
                float(classifier.predict_proba([vector])[0, 1])
                if classifier else calibrate(float(similarity), midpoint, scale)
            )

        predictions[path], best[path] = {}, {}
        for group, group_scores in scores.items():
            ranked = sorted(group_scores, key=group_scores.get, reverse=True)
            best[path][group] = (ranked[0], group_scores[ranked[0]])
            predictions[path][group] = [
                tag for tag in ranked[:MAX_TAGS[group]] if group_scores[tag] >= threshold
            ]
    return predictions, best


def metrics(tp, fp, fn):
    return {
        "tp": tp, "fp": fp, "fn": fn,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "f1": 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None,
    }


def evaluate(references, predictions, missing, folder):
    keys = ("tp", "fp", "fn")
    documents, failed = {}, []
    counts = {group: {tag: [0, 0, 0] for tag in tags} for group, tags in TAGS.items()}
    exact = 0
    for path, reference in references.items():
        name = path.relative_to(folder).as_posix()
        if path not in predictions:
            failed.append(name)
            continue
        documents[name] = {}
        for group, expected in reference.items():
            actual = set(predictions[path][group])
            outcomes = (actual & expected, actual - expected, expected - actual)
            for index, tags in enumerate(outcomes):
                for tag in tags:
                    counts[group][tag][index] += 1
            documents[name][group] = {
                "referentie": sorted(expected), "voorspeld": sorted(actual),
                **{key: sorted(tags) for key, tags in zip(keys, outcomes)},
            }
        exact += all(set(predictions[path][group]) == reference[group] for group in TAGS)

    per_group = {
        group: [sum(column) for column in zip(*tags.values())] for group, tags in counts.items()
    }
    return {
        "gelabelde_documenten": len(references) + len(missing),
        "geevalueerde_documenten": len(documents),
        "ontbrekende_pdfs": missing,
        "mislukte_voorspellingen": failed,
        "exact_match_accuracy": exact / len(documents) if documents else None,
        "micro": metrics(*(sum(column) for column in zip(*per_group.values()))),
        "per_groep": {group: metrics(*values) for group, values in per_group.items()},
        "per_tag": {
            group: {tag: metrics(*values) for tag, values in tags.items()}
            for group, tags in counts.items()
        },
        "per_document": documents,
    }


def save_csv(output, files, predictions, best):
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        groups = [group.capitalize() for group in TAGS]
        headers = [field for group in groups for field in (group, f"{group} score")]
        writer.writerow(["Bestandsnaam", *headers, *(f"{group} tags" for group in groups)])
        for path in files:
            scores = []
            for group in TAGS:
                tag, score = best.get(path, {}).get(group, ("", None))
                scores.extend([tag, "" if score is None else f"{score:.4f}".replace(".", ",")])
            selected = predictions.get(path, {})
            writer.writerow([path.name, *scores, *(" | ".join(selected.get(group, [])) for group in TAGS)])


def main():
    parser = argparse.ArgumentParser(description="PDF-tags voorspellen, trainen en evalueren")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--labels", type=Path)
    parser.add_argument("--train-input", type=Path)
    parser.add_argument("--train-labels", type=Path)
    parser.add_argument("--output", type=Path, default=Path("resultaten.csv"))
    parser.add_argument("--evaluation-output", type=Path, default=Path("evaluatie.json"))
    parser.add_argument("--threshold", type=float, default=0.5)
    parser.add_argument("--zero-shot-midpoint", type=float, default=0.35,
                        help="Cosine-similarity die voor niet-getrainde tags overeenkomt met score 0,5.")
    parser.add_argument("--zero-shot-scale", type=float, default=0.05,
                        help="Steilheid van de kalibratie voor niet-getrainde tags.")
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--ocr-language", default="nld+eng")
    parser.add_argument("--tesseract-cmd")
    args = parser.parse_args()

    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")

    if bool(args.train_input) != bool(args.train_labels):
        parser.error("Gebruik --train-input en --train-labels samen.")
    if not args.input.is_dir() or (args.train_input and not args.train_input.is_dir()):
        parser.error("De invoermappen moeten bestaan.")
    if not 0 <= args.threshold <= 1:
        parser.error("--threshold moet tussen 0 en 1 liggen.")
    if args.zero_shot_scale <= 0:
        parser.error("--zero-shot-scale moet groter dan 0 zijn.")
    outputs = [args.output] + ([args.evaluation_output] if args.labels else [])
    resolved_outputs = {path.resolve() for path in outputs}
    sources = {path.resolve() for path in (args.labels, args.train_labels) if path}
    if (len(resolved_outputs) != len(outputs) or resolved_outputs & sources
            or any(path.suffix.lower() == ".pdf" for path in resolved_outputs)):
        parser.error("Gebruik aparte uitvoerbestanden en behoud de invoerbestanden.")
    if args.tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = args.tesseract_cmd

    try:
        files = pdf_files(args.input)
        references, missing = load_labels(args.labels, args.input, files) if args.labels else ({}, [])
        training = {}
        if args.train_labels:
            training, absent = load_labels(args.train_labels, args.train_input, pdf_files(args.train_input))
            if absent:
                raise ValueError(f"Trainings-pdf’s ontbreken: {', '.join(absent)}.")

            def digest(path):
                with path.open("rb") as handle:
                    return hashlib.file_digest(handle, "sha256").digest()

            hashes = {digest(path) for path in training}
            if any(digest(path) in hashes for path in references):
                raise ValueError("Dezelfde pdf komt voor in de trainingsset en testset.")

        predictions, best, trained = {}, {}, {}
        ocr = False
        if files:
            from sentence_transformers import SentenceTransformer

            ocr = detect_ocr(args.ocr_language)
            model = SentenceTransformer(args.model)
            if training:
                trained = train_models(document_vectors(training, model, args.ocr_language, ocr), training)
            vectors = document_vectors(files, model, args.ocr_language, ocr)
            predictions, best = predict(
                vectors, model, trained, args.threshold, args.zero_shot_midpoint, args.zero_shot_scale
            )
        save_csv(args.output, files, predictions, best)
        if args.labels:
            report = evaluate(references, predictions, missing, args.input)
            report.update({
                "model": args.model, "drempels": dict.fromkeys(TAGS, args.threshold),
                "max_tags": MAX_TAGS, "ocr_beschikbaar": ocr, "ocr_talen": args.ocr_language,
                "zero_shot_kalibratie": {
                    "midpoint": args.zero_shot_midpoint, "scale": args.zero_shot_scale,
                },
                "getrainde_tags": {
                    group: [tag for tag in tags if (group, tag) in trained]
                    for group, tags in TAGS.items()
                },
                "zero_shot_tags": {
                    group: [tag for tag in tags if (group, tag) not in trained]
                    for group, tags in TAGS.items()
                },
            })
            args.evaluation_output.parent.mkdir(parents=True, exist_ok=True)
            args.evaluation_output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(
                f"Evaluatie: {report['geevalueerde_documenten']}/{report['gelabelde_documenten']} pdf’s "
                f"({len(missing)} niet gevonden). {report['micro']}"
            )
            if not report["geevalueerde_documenten"]:
                parser.exit(1, "Geen gelabelde pdf’s geëvalueerd. Zie het JSON-rapport.\n")
    except (ValueError, OSError, KeyError, AttributeError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
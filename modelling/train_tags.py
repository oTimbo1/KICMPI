"""Train and evaluate document tags using existing Qdrant chunk embeddings."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

import joblib
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.multiclass import OneVsRestClassifier


def read_labels(label_path, taxonomy_path):
    taxonomy = json.loads(taxonomy_path.read_text(encoding="utf-8"))
    labels = {}
    for entry in json.loads(label_path.read_text(encoding="utf-8"))["documenten"]:
        name = entry["bestand"]
        if name in labels:
            raise ValueError(f"Dubbel bestand in labels: {name}")
        tags = set()
        for group, values in entry["tags"].items():
            for value in values:
                if value not in taxonomy.get(group, {}):
                    raise ValueError(f"Onbekende tag in {name}: {group} / {value}")
                tags.add((group, value))
        if not tags:
            raise ValueError(f"Geen tags voor {name}")
        labels[name] = tags
    return labels


def load_features(url, collection, filenames):
    endpoint = f"{url.rstrip('/')}/collections/{quote(collection, safe='')}/points/scroll"
    documents = defaultdict(lambda: defaultdict(dict))
    payload = {
        "limit": 256,
        "with_payload": ["source", "doc_id", "chunk_index"],
        "with_vector": True,
        "filter": {"must": [{"key": "source", "match": {"any": sorted(filenames)}}]},
    }
    while True:
        request = Request(endpoint, json.dumps(payload).encode(),
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=60) as response:
            result = json.load(response)["result"]
        for point in result["points"]:
            fields = point["payload"]
            chunks = documents[fields["source"]][fields["doc_id"]]
            index = fields["chunk_index"]
            if index in chunks:
                raise ValueError(f"Dubbele chunkindex voor {fields['source']}: {index}")
            chunks[index] = point["vector"]
        if result["next_page_offset"] is None:
            break
        payload["offset"] = result["next_page_offset"]

    missing = sorted(filenames - documents.keys())
    if missing:
        raise ValueError("Geen opgeslagen chunks voor:\n" + "\n".join(missing))

    features, counts = [], []
    signatures = set()
    for name in sorted(filenames):
        copies = documents[name]
        if len(copies) != 1:
            raise ValueError(f"Meerdere doc_id's voor {name}; kies één versie in de corpus.")
        chunks = next(iter(copies.values()))
        vectors = np.asarray([chunks[i] for i in sorted(chunks)], dtype=np.float32)
        if vectors.ndim != 2 or not vectors.shape[1] or not np.isfinite(vectors).all():
            raise ValueError(f"Ongeldige chunkvectoren: {name}")
        signature = tuple(sorted(vector.tobytes() for vector in vectors))
        if signature in signatures:
            raise ValueError(f"Identieke chunkvectoren onder meerdere bestandsnamen: {name}")
        signatures.add(signature)
        features.append(vectors.mean(axis=0))
        counts.append(len(vectors))
    return np.stack(features), counts


def evaluate(y_train, y_test, predicted, tags):
    precision, recall, f1, support = precision_recall_fscore_support(
        y_test, predicted, zero_division=0
    )
    train_support = y_train.sum(axis=0)
    comparable = (support > 0) & (train_support > 0) & (train_support < len(y_train))
    return {
        "micro_f1": f1_score(y_test, predicted, average="micro", zero_division=0),
        "macro_f1_trainable_with_test_positives": (
            float(f1[comparable].mean()) if comparable.any() else None
        ),
        "per_tag": [
            {
                "group": group,
                "tag": tag,
                "train_positives": int(train_support[i]),
                "test_positives": int(support[i]),
                "trainable": bool(0 < train_support[i] < len(y_train)),
                "precision": float(precision[i]) if support[i] else None,
                "recall": float(recall[i]) if support[i] else None,
                "f1": float(f1[i]) if support[i] else None,
            }
            for i, (group, tag) in enumerate(tags)
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    directory = Path(__file__).resolve().parent
    parser.add_argument("--labels", type=Path, default=directory / "labels.json")
    parser.add_argument("--taxonomy", type=Path, default=directory / "taxonomy.json")
    parser.add_argument("--qdrant-url", default="http://localhost:6333")
    parser.add_argument("--collection", default="kicmpi_documents")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    try:
        labels = read_labels(args.labels, args.taxonomy)
        if len(labels) < 3:
            raise ValueError("Minimaal drie gelabelde documenten nodig.")
        features, chunk_counts = load_features(args.qdrant_url, args.collection, set(labels))
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, f"Training afgebroken: {exc}\n")

    names = sorted(labels)
    tags = sorted(set.union(*labels.values()))
    targets = np.array([[tag in labels[name] for tag in tags] for name in names], dtype=int)
    train, test = train_test_split(np.arange(len(names)), test_size=0.2, random_state=args.seed)
    y_train, y_test = targets[train], targets[test]
    train_support = y_train.sum(axis=0)
    trainable = (train_support > 0) & (train_support < len(train))

    report = {
        "collection": args.collection,
        "seed": args.seed,
        "train": [names[i] for i in train],
        "test": [names[i] for i in test],
        "chunk_counts": dict(zip(names, chunk_counts)),
        "models": {},
    }
    args.output.mkdir(parents=True, exist_ok=True)
    for name, estimator in {
        "logistic_regression": LogisticRegression(max_iter=1000),
        "gradient_boosting": GradientBoostingClassifier(random_state=args.seed),
    }.items():
        model = None
        predicted = np.tile(train_support == len(train), (len(test), 1))
        if trainable.any():
            model = OneVsRestClassifier(estimator).fit(features[train], y_train[:, trainable])
            predicted[:, trainable] = model.predict(features[test]).reshape(len(test), -1)
        report["models"][name] = evaluate(y_train, y_test, predicted, tags)
        report["models"][name]["predictions"] = [
            {
                "bestand": names[index],
                "actual": [tag for tag, present in zip(tags, actual) if present],
                "predicted": [tag for tag, present in zip(tags, guess) if present],
            }
            for index, actual, guess in zip(test, y_test, predicted)
        ]
        joblib.dump({
            "model": model,
            "tags": tags,
            "trainable": trainable,
            "constant_positive": train_support == len(train),
            "pooling": "mean",
            "vector_size": features.shape[1],
        }, args.output / f"{name}.joblib")

    (args.output / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"{len(train)} train, {len(test)} test. Resultaten: {args.output / 'report.json'}")


if __name__ == "__main__":
    main()

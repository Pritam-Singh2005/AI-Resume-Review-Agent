"""Compare skill matching methods against labels made by hand.

Usage: python evaluate.py data            (your real data)
       python evaluate.py example_data    (only to check that the script works)
"""
import csv
import sys
from pathlib import Path

from matching import exact_match, similarity

THRESHOLDS = [x / 100 for x in range(30, 91, 5)]


def load(folder: Path):
    rows = []
    with open(folder / "labels.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["present"].strip() not in ("0", "1"):
                raise ValueError(f"'present' must be 0 or 1: {r}")
            text = (folder / "resumes" / f"{r['resume_id'].strip()}.txt").read_text(encoding="utf-8")
            rows.append({"id": r["resume_id"].strip(), "skill": r["skill"].strip(),
                         "truth": r["present"].strip() == "1", "resume": text})
    return rows


def split(rows):
    """Every other resume tunes the threshold; the rest are only used for the final score."""
    ids = sorted({r["id"] for r in rows})
    tune_ids = set(ids[::2])
    return [r for r in rows if r["id"] in tune_ids], [r for r in rows if r["id"] not in tune_ids]


def metrics(truths, guesses):
    tp = sum(t and g for t, g in zip(truths, guesses))
    fp = sum(g and not t for t, g in zip(truths, guesses))
    fn = sum(t and not g for t, g in zip(truths, guesses))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}


def predict(row, method, threshold):
    exact = exact_match(row["resume"], row["skill"])
    if method == "exact":
        return exact
    semantic = row["score"] >= threshold
    return semantic if method == "semantic" else exact or semantic


def evaluate(rows, model=None):
    for row in rows:
        row["score"] = similarity(row["resume"], row["skill"], model)
    tune, test = split(rows)
    if not tune or not test:
        raise ValueError("Label at least two resumes.")
    results, errors = {}, []
    for method in ("exact", "semantic", "hybrid"):
        def f1_at(t):
            return metrics([r["truth"] for r in tune], [predict(r, method, t) for r in tune])["f1"]
        threshold = max(THRESHOLDS, key=f1_at)
        guesses = [predict(r, method, threshold) for r in test]
        results[method] = metrics([r["truth"] for r in test], guesses)
        results[method]["threshold"] = None if method == "exact" else threshold
        errors += [{"method": method, "resume_id": r["id"], "skill": r["skill"],
                    "truth": int(r["truth"]), "guess": int(g), "similarity": round(r["score"], 2)}
                   for r, g in zip(test, guesses) if g != r["truth"]]
    return results, errors, len(test)


if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "data")
    results, errors, size = evaluate(load(folder))
    print(f"Test pairs: {size}\n\n| Method | Precision | Recall | F1 | Threshold |\n|---|---|---|---|---|")
    for name, m in results.items():
        print(f"| {name} | {m['precision']:.2f} | {m['recall']:.2f} | {m['f1']:.2f} | {m['threshold'] or '-'} |")
    with open(folder / "errors.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, ["method", "resume_id", "skill", "truth", "guess", "similarity"])
        writer.writeheader()
        writer.writerows(errors)
    print(f"\n{len(errors)} mistakes saved to {folder / 'errors.csv'}")

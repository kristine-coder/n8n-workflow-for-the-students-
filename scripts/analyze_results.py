"""Compare the model classes with our own expected classes.

Reads:
  results/expected_classes.csv                          (written before the run)
  ~/.n8n-files/cities/results/classification_results.csv (written by n8n)
Writes:
  results/results_table.csv  and  results/summary.md

Usage:  python scripts/analyze_results.py
"""
import csv
from collections import Counter, defaultdict
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
EXPECTED_FILE = PROJECT_DIR / "results" / "expected_classes.csv"
MODEL_FILE = Path.home() / ".n8n-files" / "cities" / "results" / "classification_results.csv"
TABLE_FILE = PROJECT_DIR / "results" / "results_table.csv"
SUMMARY_FILE = PROJECT_DIR / "results" / "summary.md"

CLASSES = [
    "very_student_friendly",
    "partly_student_friendly",
    "hardly_student_friendly",
    "not_student_friendly",
    "insufficient_information",
    "needs_review",
]
POINTS = {
    "very_student_friendly": 3,
    "partly_student_friendly": 2,
    "hardly_student_friendly": 1,
    "not_student_friendly": 0,
}


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def short(label: str) -> str:
    return label.replace("_student_friendly", "").replace("insufficient_information", "insufficient")


def main() -> None:
    expected = {row["file_name"]: row for row in read_csv(EXPECTED_FILE)}
    model = {row["fileName"]: row for row in read_csv(MODEL_FILE)}

    rows = []
    for file_name, exp in sorted(expected.items()):
        got = model.get(file_name, {})
        model_class = got.get("model_class", "missing")
        rows.append(
            {
                "file_name": file_name,
                "city": exp["city"],
                "expected_class": exp["expected_class"],
                "model_class": model_class,
                "match": "yes" if model_class == exp["expected_class"] else "no",
                "model_answer": got.get("model_answer", ""),
            }
        )

    with TABLE_FILE.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    correct = sum(r["match"] == "yes" for r in rows)
    lines = ["# Results summary", ""]
    lines += [f"**Agreement:** {correct} of {len(rows)} PDFs ({correct / len(rows):.0%}) got the expected class.", ""]

    lines += ["## Results per PDF", "", "| File | City | Expected | Model | Match |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['file_name']} | {r['city']} | {short(r['expected_class'])} | {short(r['model_class'])} | {r['match']} |")

    counts = Counter(r["model_class"] for r in rows)
    lines += ["", "## Number of PDFs per class (model)", "", "| Class | PDFs |", "|---|---|"]
    lines += [f"| {c} | {counts.get(c, 0)} |" for c in CLASSES]

    used = [c for c in CLASSES if any(r["expected_class"] == c or r["model_class"] == c for r in rows)]
    confusion = Counter((r["expected_class"], r["model_class"]) for r in rows)
    lines += ["", "## Confusion table (rows = expected, columns = model)", ""]
    lines.append("| expected \\ model | " + " | ".join(short(c) for c in used) + " |")
    lines.append("|---" * (len(used) + 1) + "|")
    for exp_class in used:
        lines.append(f"| {short(exp_class)} | " + " | ".join(str(confusion[(exp_class, c)]) for c in used) + " |")

    city_points = defaultdict(list)
    for r in rows:
        if r["model_class"] in POINTS:
            city_points[r["city"]].append(POINTS[r["model_class"]])
    ranking = sorted(city_points.items(), key=lambda item: -sum(item[1]) / len(item[1]))
    lines += ["", "## City score (very=3, partly=2, hardly=1, not=0; average over the PDFs of a city)", ""]
    lines += ["| Rank | City | PDFs | Score |", "|---|---|---|---|"]
    for rank, (city, points) in enumerate(ranking, start=1):
        lines.append(f"| {rank} | {city} | {len(points)} | {sum(points) / len(points):.2f} |")

    wrong = [r for r in rows if r["match"] == "no"]
    lines += ["", "## Wrong cases", ""]
    lines += [f"- **{r['file_name']}**: expected {r['expected_class']}, model said `{r['model_answer']}`" for r in wrong] or ["- none"]

    SUMMARY_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

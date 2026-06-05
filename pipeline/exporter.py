"""Write enriched sentence data to JSON and CSV files."""

import csv
import json
from pathlib import Path

_CSV_FIELDS = ["book", "id", "speaker", "text", "translation", "grammar_pattern", "difficulty", "emotion"]


def export_json(data: list[dict], filepath: str | Path) -> None:
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def export_csv(data: list[dict], filepath: str | Path) -> None:
    if not data:
        return
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=_CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(data)

"""English study pipeline: YouTube transcript (or local text file) → enriched JSON/CSV.

Usage:
    # Mode 1: fetch from YouTube (requires network access)
    python main.py

    # Mode 2: read from local text files in pipeline/input/
    python main.py --from-files

    Local file names expected in pipeline/input/:
        lets_go_for_a_drive.txt
        happy_pig_day.txt
        i_really_like_slop.txt
"""

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from extractor import extract_transcript, read_text_file
from enricher import enrich_sentences
from exporter import export_json, export_csv

load_dotenv()

BOOKS = [
    {
        "title": "Let's Go for a Drive!",
        "video_id": "P52RfUrIjGI",
        "input_file": "lets_go_for_a_drive.txt",
    },
    {
        "title": "Happy Pig Day!",
        "video_id": "D1zLOMKyUVQ",
        "input_file": "happy_pig_day.txt",
    },
    {
        "title": "I Really Like Slop!",
        "video_id": "JKOmIw8PTQA",
        "input_file": "i_really_like_slop.txt",
    },
]

BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"
INPUT_DIR = BASE_DIR / "input"


def _safe_filename(title: str) -> str:
    return title.replace("'", "").replace("!", "").replace(" ", "_").lower()


def process_book(book: dict, from_files: bool) -> list[dict]:
    title = book["title"]

    print(f"\n{'='*50}")
    print(f"Book: {title}")
    print(f"{'='*50}")

    if from_files:
        filepath = INPUT_DIR / book["input_file"]
        print(f"  [1/2] Reading from file: {filepath.name}")
        raw = read_text_file(filepath)
    else:
        print(f"  [1/2] Extracting YouTube transcript (video: {book['video_id']})...")
        raw = extract_transcript(book["video_id"])

    print(f"        {len(raw):,} chars")

    print("  [2/2] Enriching with Claude...")
    sentences = enrich_sentences(raw, title)
    print(f"        {len(sentences)} sentences")

    for s in sentences:
        s["book"] = title

    outfile = OUTPUT_DIR / f"{_safe_filename(title)}.json"
    export_json(sentences, outfile)
    print(f"        Saved → {outfile.name}")

    return sentences


def main() -> None:
    parser = argparse.ArgumentParser(description="Elephant & Piggie English study pipeline")
    parser.add_argument(
        "--from-files",
        action="store_true",
        help="Read transcripts from local .txt files in pipeline/input/ instead of YouTube",
    )
    args = parser.parse_args()

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key.")
        sys.exit(1)

    if args.from_files:
        INPUT_DIR.mkdir(exist_ok=True)
        print(f"[Mode] Reading from local files in: {INPUT_DIR}/")
    else:
        print("[Mode] Fetching from YouTube (run with --from-files to use local text instead)")

    all_sentences: list[dict] = []

    for book in BOOKS:
        sentences = process_book(book, from_files=args.from_files)
        all_sentences.extend(sentences)

    export_json(all_sentences, OUTPUT_DIR / "all_sentences.json")
    export_csv(all_sentences, OUTPUT_DIR / "all_sentences.csv")

    print(f"\nDone! {len(all_sentences)} sentences total.")
    print(f"Output: {OUTPUT_DIR}/")
    print("  all_sentences.json  ← 전체 통합본")
    print("  all_sentences.csv   ← 스프레드시트용")
    for book in BOOKS:
        print(f"  {_safe_filename(book['title'])}.json")


if __name__ == "__main__":
    main()

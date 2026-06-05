"""Extract transcripts from YouTube read-aloud videos or local text files."""

from pathlib import Path

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import NoTranscriptFound


def extract_transcript(video_id: str) -> str:
    """Fetch and join all caption segments from a YouTube video."""
    try:
        api = YouTubeTranscriptApi()
        fetched = api.fetch(video_id, languages=["en"])
        return " ".join(seg.text for seg in fetched)
    except NoTranscriptFound as e:
        raise RuntimeError(f"No transcript available for video {video_id}: {e}")


def read_text_file(filepath: str | Path) -> str:
    """Read raw transcript text from a local file (fallback for offline use)."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    return path.read_text(encoding="utf-8").strip()

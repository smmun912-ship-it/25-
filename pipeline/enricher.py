"""Parse raw transcript into structured sentences using Claude API."""

import json
import re
import anthropic

_PROMPT = """다음은 Mo Willems의 Elephant & Piggie 시리즈 "{book_title}" YouTube 영상 자막입니다.

등장인물:
- Gerald: 코끼리 (신중하고 걱정이 많음)
- Piggie: 돼지 (활발하고 낙천적임)

자막 원문:
{raw_transcript}

위 내용을 한 발화(utterance)씩 분리하고, 아래 JSON 배열 형식으로만 반환하세요.
다른 설명이나 마크다운은 포함하지 마세요.

[
  {{
    "id": 1,
    "speaker": "Gerald",
    "text": "Let us go for a drive!",
    "translation": "드라이브 하러 가자!",
    "grammar_pattern": "Let's + 동사원형 (제안 표현)",
    "vocabulary": [
      {{"word": "drive", "meaning": "드라이브; 운전하다", "pos": "n/v"}}
    ],
    "difficulty": "A1",
    "emotion": "excited"
  }}
]

규칙:
- speaker: "Gerald" | "Piggie" | "Narrator"
- difficulty: "A1" | "A2" | "B1"
- vocabulary: 핵심 단어 1~3개만
- emotion: 한 단어 영어 (excited, sad, curious, surprised, happy, worried 등)
- JSON 배열만 반환"""


def enrich_sentences(raw_transcript: str, book_title: str) -> list[dict]:
    """Send transcript to Claude and return structured sentence list."""
    client = anthropic.Anthropic()

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": _PROMPT.format(
                    book_title=book_title, raw_transcript=raw_transcript
                ),
            }
        ],
    )

    raw = message.content[0].text.strip()

    # Strip markdown code fences if present
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    return json.loads(raw.strip())

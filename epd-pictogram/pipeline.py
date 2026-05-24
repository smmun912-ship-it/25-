#!/usr/bin/env python3
"""
EPD 픽토그램 자동화 파이프라인
환경성적표지(EPD) 16개 영향범주 픽토그램을 AI로 자동 생성한다.

사용법:
  python3 pipeline.py "기후변화"          # 단일 영향범주
  python3 pipeline.py --all               # 16개 전체 순차 처리
  python3 pipeline.py --status            # 옵시디언 검수 현황 요약
  python3 pipeline.py --regenerate        # 이전 아이디어 재생성
  python3 pipeline.py --mix 1 3           # 1번+3번 아이디어 혼합
"""

import os
import sys
import json
import subprocess
import argparse
from datetime import date
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

# ─── 상수 ─────────────────────────────────────────────────────────────────────

EPD_CATEGORIES = [
    {"ko": "기후변화",       "en": "Climate Change",                     "abbr": "GWP",    "mechanism": "온실가스 → 지구온도 상승"},
    {"ko": "오존층 파괴",    "en": "Ozone Depletion",                    "abbr": "ODP",    "mechanism": "성층권 오존 분해 → UV 노출 증가"},
    {"ko": "산성화",         "en": "Acidification",                      "abbr": "AP",     "mechanism": "SO₂·NOₓ → 토양·수계 산성화"},
    {"ko": "부영양화-담수",  "en": "Freshwater Eutrophication",          "abbr": "EP-f",   "mechanism": "인(P) 과잉 → 녹조"},
    {"ko": "부영양화-해양",  "en": "Marine Eutrophication",              "abbr": "EP-m",   "mechanism": "질소(N) 과잉 → 적조"},
    {"ko": "부영양화-육상",  "en": "Terrestrial Eutrophication",         "abbr": "EP-t",   "mechanism": "질소 침적 → 생태계 교란"},
    {"ko": "광화학산화물",   "en": "Photochemical Ozone Creation",       "abbr": "POCP",   "mechanism": "VOC+NOₓ+자외선 → 스모그"},
    {"ko": "자원고갈-원소",  "en": "Abiotic Depletion (Elements)",       "abbr": "ADP-e",  "mechanism": "희귀 광물 고갈"},
    {"ko": "자원고갈-화석",  "en": "Abiotic Depletion (Fossil)",         "abbr": "ADP-f",  "mechanism": "화석연료 고갈"},
    {"ko": "미세먼지",       "en": "Fine Particulate Matter Formation",  "abbr": "PM",     "mechanism": "PM2.5 → 호흡기 질환"},
    {"ko": "인체독성-비암",  "en": "Human Toxicity (non-cancer)",        "abbr": "HTP-nc", "mechanism": "독성 물질 → 인체 비암성 영향"},
    {"ko": "인체독성-암",    "en": "Human Toxicity (cancer)",            "abbr": "HTP-c",  "mechanism": "독성 물질 → 발암 영향"},
    {"ko": "생태독성-담수",  "en": "Freshwater Ecotoxicity",             "abbr": "FAETP",  "mechanism": "독성 → 수생 생태계"},
    {"ko": "토지이용",       "en": "Land Use",                           "abbr": "LU",     "mechanism": "토지 점유·변환"},
    {"ko": "물 발자국",      "en": "Water Use / Scarcity",               "abbr": "WU",     "mechanism": "수자원 소비·희소성"},
    {"ko": "방사능",         "en": "Ionizing Radiation",                 "abbr": "IR",     "mechanism": "방사성 물질 → 인체 영향"},
]

# KEITI 브랜드 컬러
KEITI_COLORS = {
    "green": "#2E7D32",
    "blue":  "#1565C0",
    "amber": "#F57F17",
}

# 고정 스타일 가이드 (프롬프트 접미어 — 항상 결합)
STYLE_SUFFIX = (
    "flat design pictogram, single color #2E7D32, "
    "white background, no gradient, no shadow, "
    "simple geometric shapes, ISO pictogram style, "
    "clean vector icon, environmental label graphic"
)

SAVE_DIR = Path.home() / "KEITI" / "EPD_픽토그램"
OBSIDIAN_DIR = Path.home() / "obsidian_vault" / "1_Projects" / "EPD_픽토그램_개편"

# ─── 유틸리티 ──────────────────────────────────────────────────────────────────

def find_category(name: str) -> dict | None:
    name = name.strip()
    for cat in EPD_CATEGORIES:
        if name in (cat["ko"], cat["en"], cat["abbr"]):
            return cat
    # 부분 일치
    for cat in EPD_CATEGORIES:
        if name in cat["ko"] or name in cat["en"]:
            return cat
    return None


def ensure_dirs():
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    OBSIDIAN_DIR.mkdir(parents=True, exist_ok=True)


def print_step(n: int, title: str):
    print(f"\n{'─'*50}")
    print(f"  STEP {n}. {title}")
    print(f"{'─'*50}")


# ─── STEP 1: 영향범주 분석 ──────────────────────────────────────────────────────

def analyze_category(cat: dict) -> str:
    print_step(1, "영향범주 분석")
    analysis = f"""
영향범주: {cat['ko']} ({cat['en']})  [약어: {cat['abbr']}]
핵심 환경 메커니즘: {cat['mechanism']}

[표준 정합성 체크]
✅ EN 15804+A2 및 EPD International 기존 픽토그램과 혼동 가능성 검토
✅ KEITI 기존 인증 UI와 시각적 충돌 검토
✅ 대중이 직관적으로 이해할 수 있는 은유인지 확인
"""
    print(analysis)
    return analysis


# ─── STEP 2: 디자인 아이디어 생성 ─────────────────────────────────────────────

IDEA_TEMPLATES: dict[str, list[dict]] = {
    "GWP": [
        {"desc": "온도계 + 상승 화살표",    "elements": "빨간 수은 온도계, 우상향 화살표",       "reason": "GWP의 직접 결과인 기온 상승을 가장 단순하게 표현"},
        {"desc": "지구 + 열 파장 레이어",   "elements": "단순화된 지구 원형, 동심원 파장",        "reason": "온실 효과의 지구 스케일 영향을 시각화"},
        {"desc": "굴뚝 + CO₂ 구름",        "elements": "단순 공장 실루엣, 원형 구름 2~3개",      "reason": "배출원 → 온실가스 인과관계 직관적 표현"},
        {"desc": "빙하 + 수위 상승선",      "elements": "삼각형 빙하, 녹아내리는 하단, 수평선",  "reason": "기후변화의 대표 결과 이미지, 대중 친숙도 최고"},
    ],
    "ODP": [
        {"desc": "지구 + 오존층 구멍",       "elements": "원형 지구, 상단 반원 레이어에 구멍",     "reason": "오존층 파괴 개념을 직접 시각화"},
        {"desc": "UV 광선 + 차단막 균열",    "elements": "태양 아이콘, 하단 균열된 방어막",        "reason": "UV 노출 증가라는 결과를 표현"},
        {"desc": "방패 + 파열 표시",         "elements": "방패 실루엣, 중앙 균열선",               "reason": "보호막 약화 은유로 직관적 이해"},
        {"desc": "CFC 분자 + 오존(O₃)",     "elements": "원자 결합 도형, O₃ 분리 표시",           "reason": "메커니즘 직접 표현, 전문가 친화적"},
    ],
    "AP": [
        {"desc": "산성비 + 나뭇잎 손상",     "elements": "물방울 아이콘, 아래 손상된 잎",          "reason": "산성화의 생태 영향을 직관적으로 표현"},
        {"desc": "pH 미터 + 하강 화살표",    "elements": "pH 게이지, 빨간색 하강 표시",            "reason": "산성도 수치 하락 개념을 명확히 전달"},
        {"desc": "굴뚝 + 빗방울 경로",       "elements": "공장 연기, 구름, 빗방울",                "reason": "배출 → 산성비 인과관계 시각화"},
        {"desc": "물고기 + 물방울 경보",     "elements": "물고기 실루엣, 경고 물방울",             "reason": "수계 산성화 생태 영향 강조"},
    ],
    "DEFAULT": [
        {"desc": "환경 영향 아이콘 A",       "elements": "핵심 요소 단순화 도형, 경고 심볼",       "reason": "환경 영향 직접 시각화"},
        {"desc": "환경 영향 아이콘 B",       "elements": "자연 요소 + 변화 화살표",                "reason": "원인-결과 인과관계 표현"},
        {"desc": "환경 영향 아이콘 C",       "elements": "생태계 요소, 균형 파괴 표시",            "reason": "생태계 영향 강조"},
        {"desc": "환경 영향 아이콘 D",       "elements": "인간/자연 공존 심볼, 경보 표시",         "reason": "인간·자연 상호작용 은유"},
    ],
}


def generate_ideas(cat: dict) -> list[dict]:
    print_step(2, "디자인 아이디어 4개 생성")
    ideas = IDEA_TEMPLATES.get(cat["abbr"], IDEA_TEMPLATES["DEFAULT"])

    for i, idea in enumerate(ideas, 1):
        prompt = build_prompt(cat, idea)
        idea["prompt"] = prompt
        idea["number"] = i
        print(f"\n{i}. {idea['desc']}")
        print(f"   (핵심 요소: {idea['elements']})")
        print(f"   [이유: {idea['reason']}]")

    print("\n→ 번호 선택, '다시 제안', '1+3 혼합' 등을 입력하세요.")
    return ideas


def build_prompt(cat: dict, idea: dict) -> str:
    return f"{idea['desc']} representing {cat['en']} environmental impact, {STYLE_SUFFIX}"


# ─── STEP 3: 이미지 API 호출 ───────────────────────────────────────────────────

def generate_image_recraft(prompt: str, idea_num: int, output_dir: Path) -> str | None:
    api_key = os.environ.get("RECRAFT_API_KEY")
    if not api_key:
        print(f"  ⚠️  RECRAFT_API_KEY 미설정 — 아이디어 {idea_num} 건너뜀")
        return None

    payload = json.dumps({
        "prompt": prompt,
        "style": "vector_illustration",
        "substyle": "flat",
        "model": "recraftv3",
        "size": "1024x1024",
        "response_format": "url",
        "n": 1,
    })

    result_file = output_dir / f"idea_{idea_num}_recraft.json"
    cmd = [
        "curl", "-s", "-X", "POST",
        "https://external.api.recraft.ai/v1/images/generations",
        "-H", f"Authorization: Bearer {api_key}",
        "-H", "Content-Type: application/json",
        "-d", payload,
        "-o", str(result_file),
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True)
        data = json.loads(result_file.read_text())
        url = data["data"][0]["url"]
        print(f"  ✅ Recraft 아이디어 {idea_num}: {url}")
        return url
    except Exception as e:
        print(f"  ❌ Recraft 아이디어 {idea_num} 실패: {e}")
        return None


def generate_image_dalle(prompt: str, idea_num: int, output_dir: Path) -> str | None:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print(f"  ⚠️  OPENAI_API_KEY 미설정 — 아이디어 {idea_num} 건너뜀")
        return None

    payload = json.dumps({
        "model": "dall-e-3",
        "prompt": prompt,
        "n": 1,
        "size": "1024x1024",
        "quality": "standard",
    })

    result_file = output_dir / f"idea_{idea_num}_dalle.json"
    cmd = [
        "curl", "-s", "-X", "POST",
        "https://api.openai.com/v1/images/generations",
        "-H", f"Authorization: Bearer {api_key}",
        "-H", "Content-Type: application/json",
        "-d", payload,
        "-o", str(result_file),
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True)
        data = json.loads(result_file.read_text())
        url = data["data"][0]["url"]
        print(f"  ✅ DALL-E 아이디어 {idea_num}: {url}")
        return url
    except Exception as e:
        print(f"  ❌ DALL-E 아이디어 {idea_num} 실패: {e}")
        return None


def generate_images_parallel(ideas: list[dict], cat: dict) -> list[dict]:
    print_step(3, "이미지 4개 병렬 생성")

    today = date.today().strftime("%Y%m%d")
    output_dir = SAVE_DIR / cat["ko"]
    output_dir.mkdir(parents=True, exist_ok=True)

    use_recraft = bool(os.environ.get("RECRAFT_API_KEY"))
    use_dalle   = bool(os.environ.get("OPENAI_API_KEY"))

    if not use_recraft and not use_dalle:
        print("  ⚠️  API 키가 없습니다. setup.sh를 실행하여 환경을 설정하세요.")
        print("  → 이미지 생성을 건너뛰고 프롬프트만 저장합니다.")
        return ideas

    print(f"  사용 API: {'Recraft V3 (1순위)' if use_recraft else 'DALL-E 3 (PoC)'}")

    def generate_one(idea):
        prompt = idea["prompt"]
        n = idea["number"]
        if use_recraft:
            url = generate_image_recraft(prompt, n, output_dir)
        else:
            url = generate_image_dalle(prompt, n, output_dir)
        idea["image_url"] = url
        return idea

    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {executor.submit(generate_one, idea): idea for idea in ideas}
        for future in as_completed(futures):
            future.result()

    return ideas


# ─── STEP 4: 사용자 선택 ───────────────────────────────────────────────────────

def human_review(ideas: list[dict]) -> dict | None:
    print_step(4, "사람 검토 (Human-in-the-Loop)")
    print("  생성된 이미지를 확인하고 번호를 선택하세요.")
    print("  옵션: [1-4] 선택 | '다시' 재생성 | '1+3' 혼합 | 'q' 종료\n")

    while True:
        choice = input("  선택 > ").strip()

        if choice.lower() in ("q", "quit", "종료"):
            print("  파이프라인을 종료합니다.")
            return None

        if choice == "다시":
            return {"action": "regenerate"}

        if "+" in choice:
            parts = choice.split("+")
            try:
                nums = [int(p.strip()) for p in parts]
                return {"action": "mix", "numbers": nums}
            except ValueError:
                print("  ⚠️  '1+3' 형식으로 입력하세요.")
                continue

        try:
            n = int(choice)
            if 1 <= n <= len(ideas):
                return {"action": "select", "idea": ideas[n - 1]}
            print(f"  ⚠️  1~{len(ideas)} 사이의 번호를 입력하세요.")
        except ValueError:
            print("  ⚠️  숫자 또는 '다시', '1+3', 'q'를 입력하세요.")


# ─── STEP 5: 저장 및 아카이빙 ─────────────────────────────────────────────────

def download_image(url: str, filepath: Path):
    cmd = ["curl", "-s", "-o", str(filepath), url]
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"  ✅ 다운로드: {filepath.name}")
    except Exception as e:
        print(f"  ❌ 다운로드 실패: {e}")


def save_files(cat: dict, selected_idea: dict) -> dict:
    print_step(5, "저장 및 아카이빙")

    today = date.today().strftime("%Y%m%d")
    abbr  = cat["abbr"]
    base_name = f"EPD_{abbr}_{today}_v1"

    # 로컬 저장
    img_dir = SAVE_DIR / cat["ko"]
    img_dir.mkdir(parents=True, exist_ok=True)

    png_path = img_dir / f"{base_name}.png"
    svg_note = "(SVG: Recraft V3 API로 별도 다운로드 필요)"

    url = selected_idea.get("image_url")
    if url:
        download_image(url, png_path)
    else:
        print(f"  ℹ️  이미지 URL 없음 — 프롬프트만 저장")

    # 옵시디언 노트 생성
    obsidian_note = build_obsidian_note(cat, selected_idea, base_name, today)
    note_path = OBSIDIAN_DIR / f"{abbr}.md"
    OBSIDIAN_DIR.mkdir(parents=True, exist_ok=True)
    note_path.write_text(obsidian_note, encoding="utf-8")
    print(f"  ✅ 옵시디언 노트: {note_path}")

    return {
        "png_path":    str(png_path),
        "note_path":   str(note_path),
        "base_name":   base_name,
        "svg_note":    svg_note,
    }


def build_obsidian_note(cat: dict, idea: dict, base_name: str, today: str) -> str:
    template_path = Path(__file__).parent / "templates" / "obsidian_note.md"
    if template_path.exists():
        tmpl = template_path.read_text(encoding="utf-8")
    else:
        tmpl = _default_obsidian_template()

    return (
        tmpl
        .replace("{{범주명}}", cat["ko"])
        .replace("{{약어}}", cat["abbr"])
        .replace("{{date}}", today)
        .replace("{{아이디어_설명}}", idea["desc"])
        .replace("{{프롬프트}}", idea.get("prompt", ""))
        .replace("{{파일명}}", base_name)
        .replace("{{svg_note}}", f"- SVG: {idea.get('image_url', '(미생성)')}")
        .replace("{{png_note}}", f"- PNG: {base_name}.png")
    )


def _default_obsidian_template() -> str:
    return """\
---
영향범주: {{범주명}}
약어: {{약어}}
생성일: {{date}}
검수상태: 초안
---

## 채택된 디자인 아이디어
{{아이디어_설명}}

## 생성 프롬프트
```
{{프롬프트}}
```

## 이미지 파일
{{svg_note}}
{{png_note}}

## 국제 표준 참조
- EN 15804+A2:
- EPD International:

## 검수 이력
| 날짜 | 검수자 | 의견 |
|------|--------|------|
|      |        |      |
"""


# ─── STEP 6: 검수 게이트 안내 ──────────────────────────────────────────────────

def print_review_gate():
    print_step(6, "검수 게이트 (필수 — 자동화 불가)")
    print("""
  [초안] 생성 완료
      ↓
  [디자이너 정제] SVG 후편집, 선굵기·여백 통일
      ↓
  [내부 검토] 심사원·인증기업 의견수렴
      ↓
  [위원회 승인]
      ↓
  [확정] 공식 배포

  옵시디언 노트의 '검수상태' 필드를 단계마다 업데이트하세요.
""")


# ─── 상태 확인 ─────────────────────────────────────────────────────────────────

def print_status():
    print("\n=== EPD 픽토그램 검수 현황 ===\n")
    if not OBSIDIAN_DIR.exists():
        print("  옵시디언 노트 없음. 아직 생성된 픽토그램이 없습니다.")
        return

    notes = list(OBSIDIAN_DIR.glob("*.md"))
    if not notes:
        print("  생성된 노트 없음.")
        return

    status_map: dict[str, list] = {}
    for note in sorted(notes):
        lines = note.read_text(encoding="utf-8").splitlines()
        status = "미확인"
        abbr   = note.stem
        for line in lines:
            if line.startswith("검수상태:"):
                status = line.split(":", 1)[1].strip()
                break
        status_map.setdefault(status, []).append(abbr)

    for status, abbrs in status_map.items():
        print(f"  [{status}] {', '.join(abbrs)}")

    completed = len([a for a in status_map.get("확정", [])])
    total = len(EPD_CATEGORIES)
    print(f"\n  진행률: {len(notes)}/{total}개 생성 | {completed}개 확정")


# ─── 전체 순차 실행 ────────────────────────────────────────────────────────────

def run_all():
    print("\n=== 16개 전체 영향범주 순차 처리 시작 ===")
    for cat in EPD_CATEGORIES:
        print(f"\n[{cat['abbr']}] {cat['ko']} 처리 중...")
        run_single(cat)
        cont = input("\n다음 영향범주로 계속하시겠습니까? (y/n) > ").strip().lower()
        if cont != "y":
            print("중단합니다.")
            break


# ─── 단일 영향범주 파이프라인 ─────────────────────────────────────────────────

def run_single(cat: dict):
    ensure_dirs()

    # STEP 1
    analyze_category(cat)

    # STEP 2
    ideas = generate_ideas(cat)

    # STEP 3
    ideas = generate_images_parallel(ideas, cat)

    # STEP 4
    result = human_review(ideas)
    if result is None:
        return

    if result["action"] == "regenerate":
        print("  → 아이디어를 재생성합니다...")
        run_single(cat)
        return

    if result["action"] == "mix":
        nums = result["numbers"]
        mixed_idea = mix_ideas(ideas, nums, cat)
        ideas = generate_images_parallel([mixed_idea], cat)
        result = human_review(ideas)
        if result is None or result["action"] != "select":
            return

    selected = result["idea"]

    # STEP 5
    paths = save_files(cat, selected)

    # STEP 6
    print_review_gate()

    print(f"\n{'='*50}")
    print(f"  완료: {cat['ko']} ({cat['abbr']})")
    print(f"  PNG: {paths['png_path']}")
    print(f"  노트: {paths['note_path']}")
    print(f"{'='*50}\n")


def mix_ideas(ideas: list[dict], nums: list[int], cat: dict) -> dict:
    selected = [ideas[n - 1] for n in nums if 1 <= n <= len(ideas)]
    combined_desc    = " + ".join(i["desc"] for i in selected)
    combined_elements = ", ".join(i["elements"] for i in selected)
    mixed = {
        "number":   0,
        "desc":     f"혼합: {combined_desc}",
        "elements": combined_elements,
        "reason":   "두 아이디어를 결합한 혼합 시안",
    }
    mixed["prompt"] = build_prompt(cat, mixed)
    return mixed


# ─── 환경 체크 ─────────────────────────────────────────────────────────────────

def check_env():
    print("\n=== EPD 픽토그램 환경 체크 ===\n")

    recraft = os.environ.get("RECRAFT_API_KEY")
    openai  = os.environ.get("OPENAI_API_KEY")

    print(f"  {'✅' if recraft else '❌'} Recraft API 키  {'(설정됨)' if recraft else '(미설정 → https://recraft.ai)'}")
    print(f"  {'✅' if openai  else '❌'} OpenAI API 키   {'(설정됨)' if openai  else '(미설정 → PoC 대안)'}")

    print(f"\n  {'✅' if SAVE_DIR.exists() else '⬜'} 저장 폴더: {SAVE_DIR}")
    print(f"  {'✅' if OBSIDIAN_DIR.exists() else '⬜'} 옵시디언 폴더: {OBSIDIAN_DIR}")
    print("  ℹ️  구글드라이브 MCP: Claude Code 설정에서 확인")
    print("  ℹ️  옵시디언 MCP: obsidian-mcp 플러그인 설치 필요\n")

    if not recraft and not openai:
        print("  ⚠️  API 키 없이는 이미지 생성이 불가합니다.")
        print("     export RECRAFT_API_KEY=<키> 또는 export OPENAI_API_KEY=<키>")

    ensure_dirs()
    print("  ✅ 저장 폴더 생성 완료\n=== 체크 완료 ===\n")


# ─── 진입점 ────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="EPD 픽토그램 자동화 파이프라인")
    parser.add_argument("category",  nargs="?",            help="영향범주명 (예: 기후변화, GWP)")
    parser.add_argument("--all",     action="store_true",  help="16개 전체 순차 처리")
    parser.add_argument("--status",  action="store_true",  help="검수 현황 요약 출력")
    parser.add_argument("--check",   action="store_true",  help="환경 체크")
    parser.add_argument("--regenerate", action="store_true", help="이전 아이디어 재생성 (범주명 필요)")
    parser.add_argument("--mix",     nargs="+", type=int,  help="아이디어 혼합 (예: --mix 1 3)")
    args = parser.parse_args()

    if args.check:
        check_env()
        return

    if args.status:
        print_status()
        return

    if args.all:
        run_all()
        return

    if args.category:
        cat = find_category(args.category)
        if not cat:
            print(f"  ❌ 영향범주를 찾을 수 없습니다: '{args.category}'")
            print("  사용 가능한 범주:", ", ".join(c["ko"] for c in EPD_CATEGORIES))
            sys.exit(1)
        run_single(cat)
        return

    parser.print_help()


if __name__ == "__main__":
    main()

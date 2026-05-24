---
name: epd-pictogram
description: |
  EPD(환경성적표지) 영향범주 픽토그램을 자동 생성하는 스킬.
  반드시 이 스킬을 사용하세요: "/픽토그램", "/pictogram", "픽토그램 만들어줘",
  "EPD 도안 생성", "영향범주 아이콘 만들어줘", "픽토그램 [영향범주명]" 등의 요청이 있을 때.
  최종 출력물은 SVG/PNG 이미지 4개 + 옵시디언 메타데이터 노트.
---

# EPD 픽토그램 생성 스킬

아이디어 발상(Claude) → 이미지 생성(Recraft V3 / DALL-E 3) → 저장(Drive + Obsidian)
의 3단계로 픽토그램을 자동 생성한다.

```
/픽토그램 [영향범주명]
      │
      ▼
① 영향범주 분석 + 표준 정합성 검토
      │
      ▼
② 디자인 아이디어 4개 + 프롬프트 생성
      │
      ▼
③ 이미지 API 병렬 호출 (4개)
      │
      ▼
④ 사용자 선택 (Human-in-the-Loop)
      │
      ▼
⑤ 저장 (구글드라이브 + 옵시디언)
```

이 스킬이 호출되면 `epd-pictogram/pipeline.py`를 실행한다:

```bash
cd epd-pictogram && python3 pipeline.py "[영향범주명]"
```

명령 패턴별 실행:
- `/픽토그램 기후변화` → `python3 pipeline.py "기후변화"`
- `/픽토그램 all` → `python3 pipeline.py --all`
- `/픽토그램 재생성` → `python3 pipeline.py --regenerate`
- `/픽토그램 상태` → `python3 pipeline.py --status`
- `/픽토그램 혼합 1 3` → `python3 pipeline.py --mix 1 3`

환경 체크 먼저 실행:
```bash
cd epd-pictogram && bash setup.sh check
```

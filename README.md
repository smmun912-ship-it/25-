# Claude × Codex 교차검증 워크스페이스

Claude Code가 **작성**하고, OpenAI Codex가 **검토**하는 교차검증 개발 워크플로우입니다.

## 왜 교차검증인가

한 모델이 작성한 코드를 같은 모델이 검토하면 같은 맹점을 공유합니다.
서로 다른 모델(Claude ↔ Codex)이 작성자/검토자 역할을 나누면:

- 한쪽이 놓친 버그·보안 문제를 다른 쪽이 잡을 확률이 올라가고
- 설계가 갈리는 지점이 드러나 사용자가 더 나은 선택을 할 수 있습니다

## 빠른 시작

```bash
# 1. Codex CLI 설치
npm install -g @openai/codex

# 2. API 키 설정 (platform.openai.com/api-keys 에서 발급)
#    Windows: 시스템 환경변수에 OPENAI_API_KEY 등록
#    macOS/Linux:
export OPENAI_API_KEY="sk-..."

# 3. Claude Code 실행 후 코드 작업 요청
#    → Claude가 작성 후 자동으로 Codex 검토를 거칩니다
```

## 사용법

Claude Code 대화에서:

```
"피보나치 함수 만들어줘"          → 작성 + Codex 검토까지 자동 진행
"이 코드 교차검증 해줘"           → 기존 코드를 Codex에 리뷰 요청
"이 설계 두 모델한테 각각 시켜봐"  → 독립 구현 후 비교
```

터미널에서 직접:

```bash
./scripts/crosscheck.sh src/example.py   # Codex 리뷰 실행 + reviews/에 기록
```

## 워크플로우

```
사용자 요청
   │
   ▼
[1] Claude: 코드 초안 작성 (src/)
   │
   ▼
[2] Codex: 독립 검토 (codex review)
   │
   ▼
[3] Claude: 지적사항 분류 보고 (🔴심각 / 🟡권장 / 🟢참고)
   │
   ▼
[4] 사용자: 반영할 항목 결정
   │
   ▼
[5] Claude: 승인된 항목만 수정 → 수정분 재검토 (→2)
```

자세한 규칙은 [CLAUDE.md](./CLAUDE.md) 참고.

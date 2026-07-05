#!/usr/bin/env bash
# Claude가 작성한 코드를 Codex로 교차검증하고 결과를 reviews/에 기록한다.
# 사용법: ./scripts/crosscheck.sh <파일경로>
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "사용법: $0 <파일경로>" >&2
  exit 1
fi

TARGET="$1"
if [ ! -f "$TARGET" ]; then
  echo "오류: 파일을 찾을 수 없습니다: $TARGET" >&2
  exit 1
fi

if ! command -v codex >/dev/null 2>&1; then
  echo "오류: codex CLI가 설치되어 있지 않습니다. (npm install -g @openai/codex)" >&2
  exit 1
fi

if [ -z "${OPENAI_API_KEY:-}" ]; then
  echo "경고: OPENAI_API_KEY가 설정되어 있지 않습니다. ChatGPT 로그인 세션이 없으면 실패합니다." >&2
fi

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$REPO_ROOT/reviews"

DATE="$(date +%F)"
BASENAME="$(basename "$TARGET")"
OUT="$REPO_ROOT/reviews/${DATE}_${BASENAME}.md"

echo "▶ Codex 검토 중: $TARGET"
REVIEW="$(codex exec "다음 파일을 코드 리뷰해줘. 버그, 보안 취약점, 성능 문제, 개선점을 심각도(심각/권장/참고)별로 나눠 지적해줘. 파일 내용:

$(cat "$TARGET")")"

{
  echo "# Codex 교차검증: $BASENAME"
  echo ""
  echo "- 날짜: $DATE"
  echo "- 대상: \`$TARGET\`"
  echo "- 검토자: Codex CLI"
  echo ""
  echo "## 검토 결과"
  echo ""
  echo "$REVIEW"
  echo ""
  echo "## 사용자 결정"
  echo ""
  echo "- [ ] 반영할 항목을 여기에 기록"
} > "$OUT"

echo "✔ 검토 완료 → $OUT"

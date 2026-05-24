#!/usr/bin/env bash
# EPD 픽토그램 파이프라인 — 환경 설정 스크립트

set -euo pipefail

SAVE_DIR="$HOME/KEITI/EPD_픽토그램"
OBSIDIAN_DIR="$HOME/obsidian_vault/1_Projects/EPD_픽토그램_개편"

usage() {
  cat <<EOF
사용법: bash setup.sh [명령]

  check       환경 체크 (API 키, 폴더, 의존성)
  install     의존성 설치 (python3, curl)
  set-recraft Recraft V3 API 키 설정
  set-openai  OpenAI API 키 설정
  dirs        저장 폴더 생성
  help        이 도움말 출력
EOF
}

check_env() {
  echo ""
  echo "=== EPD 픽토그램 스킬 환경 체크 ==="
  echo ""

  # API 키
  [ -n "${RECRAFT_API_KEY:-}" ] \
    && echo "  ✅ Recraft API 키 (설정됨)" \
    || echo "  ❌ Recraft API 키 미설정 → https://recraft.ai 에서 발급"

  [ -n "${OPENAI_API_KEY:-}" ] \
    && echo "  ✅ OpenAI API 키 (설정됨)" \
    || echo "  ❌ OpenAI API 키 미설정 → PoC 대안"

  echo ""

  # 저장 폴더
  [ -d "$SAVE_DIR" ] \
    && echo "  ✅ 저장 폴더 존재: $SAVE_DIR" \
    || echo "  ⬜ 저장 폴더 없음: $SAVE_DIR  (setup.sh dirs 실행)"

  [ -d "$OBSIDIAN_DIR" ] \
    && echo "  ✅ 옵시디언 폴더 존재: $OBSIDIAN_DIR" \
    || echo "  ⬜ 옵시디언 폴더 없음: $OBSIDIAN_DIR"

  echo ""

  # 의존성
  command -v python3 &>/dev/null \
    && echo "  ✅ python3: $(python3 --version)" \
    || echo "  ❌ python3 미설치"

  command -v curl &>/dev/null \
    && echo "  ✅ curl 사용 가능" \
    || echo "  ❌ curl 미설치"

  echo ""
  echo "  ℹ️  구글드라이브 MCP: Claude Code 설정에서 확인"
  echo "  ℹ️  옵시디언 MCP: obsidian-mcp 플러그인 설치 필요"
  echo ""
  echo "=== 체크 완료 ==="
  echo ""
}

create_dirs() {
  mkdir -p "$SAVE_DIR"
  mkdir -p "$OBSIDIAN_DIR"
  echo "  ✅ 저장 폴더 생성: $SAVE_DIR"
  echo "  ✅ 옵시디언 폴더 생성: $OBSIDIAN_DIR"
}

set_recraft_key() {
  read -rp "Recraft API 키를 입력하세요: " key
  SHELL_RC="$HOME/.bashrc"
  [ -f "$HOME/.zshrc" ] && SHELL_RC="$HOME/.zshrc"
  echo "export RECRAFT_API_KEY=\"$key\"" >> "$SHELL_RC"
  export RECRAFT_API_KEY="$key"
  echo "  ✅ RECRAFT_API_KEY 설정 완료 ($SHELL_RC 에 추가됨)"
  echo "  → 새 터미널을 열거나 'source $SHELL_RC' 실행 필요"
}

set_openai_key() {
  read -rp "OpenAI API 키를 입력하세요: " key
  SHELL_RC="$HOME/.bashrc"
  [ -f "$HOME/.zshrc" ] && SHELL_RC="$HOME/.zshrc"
  echo "export OPENAI_API_KEY=\"$key\"" >> "$SHELL_RC"
  export OPENAI_API_KEY="$key"
  echo "  ✅ OPENAI_API_KEY 설정 완료 ($SHELL_RC 에 추가됨)"
}

case "${1:-help}" in
  check)       check_env ;;
  dirs)        create_dirs ;;
  install)
    echo "의존성 확인 중..."
    command -v python3 &>/dev/null || { echo "python3 설치 필요"; exit 1; }
    command -v curl    &>/dev/null || { echo "curl 설치 필요";    exit 1; }
    echo "  ✅ 모든 의존성 확인됨"
    ;;
  set-recraft) set_recraft_key ;;
  set-openai)  set_openai_key  ;;
  help|*)      usage ;;
esac

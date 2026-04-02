#!/bin/bash
# Stop hook: 세션 종료 시 mybrain 에피소드 + inbox 처리 + re-emit
# 모든 프로젝트에서 발동 — 프로젝트 출처 추적

BRAIN_ROOT="$(dirname "$(realpath "$0")")/../brain"
MYBRAIN_DIR="$(dirname "$(realpath "$0")")/.."
PROJECT=$(basename "$PWD")

cd "$MYBRAIN_DIR"
python3 -m engine.cli inbox "$BRAIN_ROOT" 2>/dev/null
python3 -m engine.cli emit "$BRAIN_ROOT" 2>/dev/null

# 전역 CLAUDE.md에 규칙 직접 주입 (세션 중 교정 반영)
python3 -m engine.cli emit "$BRAIN_ROOT" --target claude --output ~/.claude/CLAUDE.md 2>/dev/null

# 세션에서 뭘 했는지 수집 (최근 커밋 + 수정 파일)
WORK_SUMMARY=""
ORIGINAL_DIR="$OLDPWD"
if [ -n "$ORIGINAL_DIR" ] && [ -d "$ORIGINAL_DIR/.git" ] 2>/dev/null; then
  cd "$ORIGINAL_DIR"
  # 최근 1시간 내 커밋 메시지 수집
  RECENT_COMMITS=$(git -c core.quotepath=false log --since="1 hour ago" --oneline --no-merges 2>/dev/null | head -3)
  # 현재 수정 중인 파일 (core.quotepath=false로 한글 깨짐 방지)
  MODIFIED=$(git -c core.quotepath=false diff --name-only 2>/dev/null | head -5)
  STAGED=$(git -c core.quotepath=false diff --cached --name-only 2>/dev/null | head -5)

  if [ -n "$RECENT_COMMITS" ]; then
    WORK_SUMMARY="commits: $RECENT_COMMITS"
  fi
  if [ -n "$MODIFIED" ]; then
    WORK_SUMMARY="${WORK_SUMMARY:+$WORK_SUMMARY | }modified: $MODIFIED"
  fi
  if [ -n "$STAGED" ]; then
    WORK_SUMMARY="${WORK_SUMMARY:+$WORK_SUMMARY | }staged: $STAGED"
  fi
  cd "$MYBRAIN_DIR"
fi

# 세션 종료 에피소드 기록 (작업 요약 포함)
DETAIL="project=$PROJECT"
if [ -n "$WORK_SUMMARY" ]; then
  DETAIL="project=$PROJECT -- $WORK_SUMMARY"
fi

# base64 인코딩으로 특수문자/한글 안전 전달
DETAIL_B64=$(echo "$DETAIL" | base64)
python3 -c "
import base64
from engine.episode import log_episode
detail = base64.b64decode('$DETAIL_B64').decode('utf-8').strip()
log_episode('$BRAIN_ROOT', 'SESSION:STOP', detail)
" 2>/dev/null

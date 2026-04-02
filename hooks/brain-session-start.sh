#!/bin/bash
# SessionStart hook: 세션 시작 시 GENESIS.md 재생성 + 세션 시작 기록
# 모든 프로젝트에서 발동 — 프로젝트 출처 추적

BRAIN_ROOT="$(dirname "$(realpath "$0")")/../brain"
MYBRAIN_DIR="$(dirname "$(realpath "$0")")/.."
PROJECT=$(basename "$PWD")

cd "$MYBRAIN_DIR"
python3 -m engine.cli emit "$BRAIN_ROOT" --project "$PROJECT" 2>/dev/null

# 전역 CLAUDE.md에 규칙 직접 주입
python3 -m engine.cli emit "$BRAIN_ROOT" --target claude --project "$PROJECT" --output ~/.claude/CLAUDE.md 2>/dev/null

# inbox에 대기 중인 교정 처리
python3 -m engine.cli inbox "$BRAIN_ROOT" 2>/dev/null

# 세션 시작 에피소드 기록 (프로젝트 추적)
python3 -c "
from engine.episode import log_episode
log_episode('$BRAIN_ROOT', 'SESSION:START', 'project=$PROJECT pwd=$PWD')
" 2>/dev/null

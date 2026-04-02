#!/bin/bash
# Stop hook: 세션 종료 시 에피소드 기록 + inbox 처리
# Claude Code 세션이 끝나면 자동으로 뇌에 기록

BRAIN_ROOT="$(dirname "$(realpath "$0")")/../brain"
PROJECT=$(basename "$PWD")

cd $(dirname "$(realpath "$0")")/..

# Process any pending corrections
python3 -m engine.cli inbox "$BRAIN_ROOT" 2>/dev/null

# Re-emit to reflect changes
python3 -m engine.cli emit "$BRAIN_ROOT" --project "$PROJECT" 2>/dev/null

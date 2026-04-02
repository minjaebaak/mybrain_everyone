#!/bin/bash
# SessionStart hook: 현재 프로젝트에 맞는 GENESIS.md 갱신
# Claude Code가 세션 시작 시 자동으로 뇌를 로드

BRAIN_ROOT="$(dirname "$(realpath "$0")")/../brain"
PROJECT=$(basename "$PWD")

cd $(dirname "$(realpath "$0")")/..
python3 -m engine.cli emit "$BRAIN_ROOT" --project "$PROJECT" 2>/dev/null

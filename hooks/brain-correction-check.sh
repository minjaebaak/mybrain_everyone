#!/bin/bash
# Stop hook: 세션 종료 시 mybrain에 교정이 기록되었는지 검증
# 이 세션에서 hippocampus 에피소드가 있으면 → 교훈이 기록된 것
# 없으면 → 경고 메시지 출력

BRAIN_ROOT="$(dirname "$(realpath "$0")")/../brain"
SESSION_LOG="$BRAIN_ROOT/hippocampus/session_log"

# 최근 1시간 내 에피소드 확인 (현재 세션)
RECENT=$(find "$SESSION_LOG" -name "memory*.neuron" -newer "$SESSION_LOG" -mmin -60 2>/dev/null | wc -l | tr -d ' ')

if [ "$RECENT" -gt 0 ]; then
    # 에피소드 있음 — 정상
    exit 0
fi

# 에피소드 없음 — 경고 (exit 2 = rewake하여 모델에게 알림)
echo "mybrain: 이 세션에서 교정/교훈이 기록되지 않았습니다."
echo "교정이 있었다면 mybrain MCP correct 도구를 호출해주세요."
exit 0

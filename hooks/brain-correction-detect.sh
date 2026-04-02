#!/bin/bash
# UserPromptSubmit hook: 사용자 메시지에 교정 키워드가 있으면 자동 기록
# Claude의 의지와 무관하게 OS가 직접 brain에 기록
# 이 hook은 모든 프로젝트의 모든 세션에서 발동

BRAIN_ROOT="$(dirname "$(realpath "$0")")/../brain"
MYBRAIN_DIR="$(dirname "$(realpath "$0")")/.."
INPUT="$ARGUMENTS"
PROJECT=$(basename "$PWD")

# 사용자 입력 원문 추출 (첫 80자, 특수문자 제거)
USER_TEXT=$(echo "$INPUT" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    t = d.get('content','')[:80].replace(\"'\",\"\").replace('\"','').replace('\n',' ')
    print(t)
except: print('')
" 2>/dev/null)

# 교정 키워드 감지 (한국어)
if echo "$INPUT" | grep -qiE '아니야|다시 해|왜 또|그거 말고|이게 뭐야|하지 마|안 돼|틀렸|잘못|착각|오판'; then
  cd "$MYBRAIN_DIR"
  python3 -m engine.cli fire brain brainstem/警교정감지 2>/dev/null
  # 프로젝트 출처 + 사용자 원문 포함
  python3 -c "
from engine.episode import log_episode
log_episode('$BRAIN_ROOT', 'CORRECTION:$PROJECT', '$PROJECT: $USER_TEXT')
" 2>/dev/null

  # 🔴 inbox에 자동 기록 — Claude가 correct() 호출 안 해도 뉴런 반영 보장
  mkdir -p "$BRAIN_ROOT/_inbox"
  SAFE_TEXT=$(echo "$USER_TEXT" | tr -d '"' | tr -d "'" | cut -c1-60)
  echo "{\"type\":\"correction\",\"path\":\"brainstem/警교정감지\",\"text\":\"$PROJECT: $SAFE_TEXT\",\"counter_add\":1}" >> "$BRAIN_ROOT/_inbox/corrections.jsonl"

  echo "mybrain: 교정 자동 기록 완료 (project: $PROJECT, inbox + episode). correct() MCP로 상세 뉴런도 생성하세요."
fi

# 칭찬 키워드 감지 → dopamine 직접 전송
if echo "$INPUT" | grep -qiE '좋아|맞아|잘했|완벽|훌륭|대박'; then
  cd "$MYBRAIN_DIR"
  # 가장 최근 fire된 뉴런에 dopamine (brainstem 최고 카운터 뉴런)
  TOP_NEURON=$(python3 -c "
from engine.scan import scan_brain
b = scan_brain('brain')
best, best_region = None, ''
for r in b.regions:
    for n in r.neurons:
        if best is None or n.counter > best.counter:
            best = n
            best_region = r.name
if best:
    p = best.path
    if not p.startswith(best_region):
        p = best_region + '/' + p
    print(p)
else:
    print('')
" 2>/dev/null)
  if [ -n "$TOP_NEURON" ]; then
    python3 -m engine.cli signal brain dopamine "$TOP_NEURON" 2>/dev/null
  fi
  python3 -c "
from engine.episode import log_episode
log_episode('$BRAIN_ROOT', 'PRAISE:$PROJECT', '$PROJECT: $USER_TEXT')
" 2>/dev/null
  echo "mybrain: 칭찬 + dopamine 전송 완료 (project: $PROJECT, neuron: $TOP_NEURON)"
fi

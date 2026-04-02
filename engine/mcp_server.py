"""
mybrain MCP Server — Claude Code에서 직접 호출할 수 있는 뇌 도구

NeuronFS mcp_server.go 포팅 (7개 도구 → Python fastmcp)

도구:
  read_region  — 영역의 최신 _rules.md 반환 (읽기 = 발화)
  read_brain   — 전체 뇌 상태 JSON
  grow         — 뉴런 생성
  fire         — 뉴런 발화 (카운터 증가)
  signal       — 도파민/bomb/memory 신호
  correct      — 교정 기록 (_inbox)
  query        — 뇌 검색

실행:
  python3 -m engine.mcp_server
"""

from __future__ import annotations

import json
import os
import sys

from fastmcp import FastMCP

# 뇌 경로 — 환경변수 또는 기본값
BRAIN_ROOT = os.environ.get(
    "MYBRAIN_ROOT",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brain"),
)

mcp = FastMCP("mybrain")


# ─── Tool 1: read_region ───
@mcp.tool()
def read_region(region: str) -> str:
    """영역의 최신 _rules.md를 실시간 생성하여 반환.
    읽기 = 발화: 상위 3개 뉴런이 자동으로 활성화된다.

    Args:
        region: brainstem, limbic, hippocampus, sensors, cortex, ego, prefrontal 중 하나
    """
    from .scan import scan_brain, REGION_PRIORITY
    from .emit import emit_region_rules
    from .fire import fire_neuron

    if region not in REGION_PRIORITY:
        return f"[ERROR] Invalid region: {region}"

    brain = scan_brain(BRAIN_ROOT)
    content = ""
    for r in brain.regions:
        if r.name == region:
            content = emit_region_rules(r)

            # Read = Fire: 상위 3개 뉴런 자동 발화 (NeuronFS 핵심 메커니즘)
            active = sorted(
                [n for n in r.neurons if not n.is_dormant],
                key=lambda n: n.counter + n.dopamine,
                reverse=True,
            )
            for n in active[:3]:
                fire_neuron(BRAIN_ROOT, f"{region}/{n.path}")
            break

    return content or f"[ERROR] Region not found: {region}"


# ─── Tool 2: read_brain ───
@mcp.tool()
def read_brain() -> str:
    """전체 뇌 상태를 반환. 영역별 뉴런 수, 활성도, bomb 상태 등."""
    from .scan import scan_brain, REGION_ICONS, REGION_KO
    from .subsumption import run_subsumption

    brain = scan_brain(BRAIN_ROOT)
    result = run_subsumption(brain)

    data = {
        "total_neurons": result.total_neurons,
        "fired_neurons": result.fired_neurons,
        "total_counter": result.total_counter,
        "bomb_source": result.bomb_source or None,
        "status": "CIRCUIT BREAKER ACTIVE" if result.bomb_source else "NOMINAL",
        "regions": [],
    }

    for r in brain.regions:
        active = sum(1 for n in r.neurons if not n.is_dormant)
        activation = sum(n.counter for n in r.neurons if not n.is_dormant)
        data["regions"].append({
            "name": r.name,
            "priority": r.priority,
            "icon": REGION_ICONS.get(r.name, ""),
            "ko": REGION_KO.get(r.name, ""),
            "neurons": active,
            "activation": activation,
            "has_bomb": r.has_bomb,
            "axons": len(r.axons),
        })

    return json.dumps(data, ensure_ascii=False, indent=2)


# ─── Tool 3: grow ───
@mcp.tool()
def grow(path: str) -> str:
    """새 뉴런을 생성한다. 60% 이상 유사한 뉴런이 있으면 기존 뉴런을 발화한다.

    Args:
        path: 뉴런 경로 (예: cortex/debugging/새_규칙)
    """
    from .grow import grow_neuron
    from .episode import log_episode

    result = grow_neuron(BRAIN_ROOT, path)
    if result:
        log_episode(BRAIN_ROOT, "GROW", path)
        return f"grown: {path}"
    return f"merged or skipped: {path}"


# ─── Tool 4: fire ───
@mcp.tool()
def fire(path: str) -> str:
    """기존 뉴런의 카운터를 1 증가시킨다. 없으면 자동 생성.

    Args:
        path: 뉴런 경로 (예: cortex/debugging/timezone_isoformat_forbidden)
    """
    from .fire import fire_neuron
    from .episode import log_episode

    new_counter = fire_neuron(BRAIN_ROOT, path)
    log_episode(BRAIN_ROOT, "FIRE", f"{path} -> {new_counter}")
    return f"fired: {path} -> {new_counter}"


# ─── Tool 5: signal ───
@mcp.tool()
def signal(path: str, signal_type: str) -> str:
    """뉴런에 신호를 보낸다.

    Args:
        path: 뉴런 경로
        signal_type: dopamine(칭찬), bomb(차단), memory(기억)
    """
    from .signal import signal_neuron
    from .episode import log_episode

    if signal_neuron(BRAIN_ROOT, path, signal_type):
        log_episode(BRAIN_ROOT, f"SIGNAL:{signal_type}", path)
        return f"signaled {signal_type}: {path}"
    return f"signal failed: {path}"


# ─── Tool 6: correct ───
@mcp.tool()
def correct(path: str, text: str) -> str:
    """교정 기록을 _inbox에 추가한다. 다음 inbox 처리 시 뉴런이 생성/강화된다.

    Args:
        path: 뉴런 경로 (예: cortex/debugging/새_교훈)
        text: 교정 사유
    """
    from pathlib import Path

    inbox_file = Path(BRAIN_ROOT) / "_inbox" / "corrections.jsonl"
    inbox_file.parent.mkdir(parents=True, exist_ok=True)

    entry = json.dumps(
        {"type": "correction", "path": path, "text": text, "counter_add": 1},
        ensure_ascii=False,
    )
    with inbox_file.open("a", encoding="utf-8") as f:
        f.write(entry + "\n")

    # 즉시 처리
    from .inbox import process_inbox
    process_inbox(BRAIN_ROOT)

    return f"corrected: {path} — {text}"


# ─── Tool 7: rollback ───
@mcp.tool()
def rollback(path: str) -> str:
    """뉴런의 카운터를 1 감소시킨다 (최소 1). 잘못된 지식을 되돌릴 때 사용.

    Args:
        path: 뉴런 경로
    """
    from .rollback import rollback_neuron
    from .episode import log_episode

    new_counter = rollback_neuron(BRAIN_ROOT, path)
    if new_counter > 0:
        log_episode(BRAIN_ROOT, "ROLLBACK", f"{path} -> {new_counter}")
        return f"rolled back: {path} -> {new_counter}"
    return f"rollback failed: {path}"


# ─── Tool 8: query ───
@mcp.tool()
def query(pattern: str) -> str:
    """뇌에서 관련 뉴런을 검색한다.

    Args:
        pattern: 검색 키워드 (예: timezone, deployment, debugging)
    """
    from .query import query_brain, format_query_results

    results = query_brain(BRAIN_ROOT, pattern)
    return format_query_results(results)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

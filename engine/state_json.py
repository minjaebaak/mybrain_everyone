"""
brain_state.json — 전체 뇌 상태 JSON 스냅샷

NeuronFS generateBrainJSON() 포팅. 대시보드/외부 도구용.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from .scan import scan_brain, REGION_ICONS, REGION_KO
from .subsumption import run_subsumption
from .episode import get_recent_episodes


def generate_brain_json(brain_root: str) -> dict:
    """Generate brain state as JSON-serializable dict."""
    brain = scan_brain(brain_root)
    result = run_subsumption(brain)

    state = {
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "brainPath": str(Path(brain_root).resolve()),
        "totalNeurons": result.total_neurons,
        "firedNeurons": result.fired_neurons,
        "totalCounter": result.total_counter,
        "bombSource": result.bomb_source or None,
        "status": "CIRCUIT_BREAKER" if result.bomb_source else "NOMINAL",
        "regions": [],
        "edges": [],
    }

    for r in brain.regions:
        jr = {
            "name": r.name,
            "priority": r.priority,
            "icon": REGION_ICONS.get(r.name, ""),
            "ko": REGION_KO.get(r.name, ""),
            "axons": r.axons,
            "hasBomb": r.has_bomb,
            "neurons": [],
        }
        for n in r.neurons:
            jr["neurons"].append({
                "path": n.path,
                "counter": n.counter,
                "contra": n.contra,
                "dopamine": n.dopamine,
                "intensity": n.intensity,
                "polarity": round(n.polarity, 3),
                "depth": n.depth,
                "hasBomb": n.has_bomb,
                "hasMemory": n.has_memory,
                "isDormant": n.is_dormant,
                "hasGoal": n.has_goal,
                "goalText": n.goal_text or None,
                "geofence": n.geofence or None,
            })
        state["regions"].append(jr)

        for axon in r.axons:
            state["edges"].append({"from": r.name, "to": axon})

    # Recent activity for fMRI visualization
    recent = get_recent_episodes(brain_root, minutes=5)
    state["recentActivity"] = recent
    state["activeRegions"] = list({ep["region"] for ep in recent if ep["region"] != "unknown"})
    state["blockedRegions"] = [r.split(" [")[0] for r in result.blocked_regions]

    return state


def write_brain_json(brain_root: str) -> None:
    """Write brain_state.json next to brain/."""
    state = generate_brain_json(brain_root)
    out = Path(brain_root).resolve().parent / "brain_state.json"
    out.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[STATE] brain_state.json -> {out}")

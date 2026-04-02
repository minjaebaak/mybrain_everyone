"""
Goal & Geofence — 뉴런별 목표와 컨텍스트 제약

NeuronFS: .goal 파일 = 뉴런의 목표/목적, .geofence 파일 = 컨텍스트 제약
"""

from __future__ import annotations

from pathlib import Path


def set_goal(brain_root: str, neuron_path: str, goal_text: str) -> bool:
    """Set a goal for a neuron. Creates .goal file."""
    full = Path(brain_root) / neuron_path
    if not full.is_dir():
        print(f"[GOAL] Neuron not found: {neuron_path}")
        return False
    (full / "objective.goal").write_text(goal_text, encoding="utf-8")
    print(f"[GOAL] {neuron_path} <- {goal_text[:60]}")
    return True


def set_geofence(brain_root: str, neuron_path: str, geofence_text: str) -> bool:
    """Set a geofence constraint for a neuron."""
    full = Path(brain_root) / neuron_path
    if not full.is_dir():
        print(f"[GEOFENCE] Neuron not found: {neuron_path}")
        return False
    (full / "context.geofence").write_text(geofence_text, encoding="utf-8")
    print(f"[GEOFENCE] {neuron_path} <- {geofence_text[:60]}")
    return True


def get_goal(brain_root: str, neuron_path: str) -> str:
    """Read goal text for a neuron."""
    full = Path(brain_root) / neuron_path
    for f in full.glob("*.goal"):
        return f.read_text(encoding="utf-8", errors="ignore").strip()
    return ""


def get_geofence(brain_root: str, neuron_path: str) -> str:
    """Read geofence constraint for a neuron."""
    full = Path(brain_root) / neuron_path
    for f in full.glob("*.geofence"):
        return f.read_text(encoding="utf-8", errors="ignore").strip()
    return ""

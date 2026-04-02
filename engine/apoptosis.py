"""
Apoptosis — 뉴런 소멸

README.ko.md: "dormant 90일 + 카운터 1 → 삭제 후보 목록. 사용자 승인 후 삭제."

소멸은 항상 사용자 승인이 필요하다. 자동 삭제는 없다.
"""

from __future__ import annotations

import shutil
import time
from pathlib import Path

from .scan import scan_brain
from .episode import log_episode


def find_apoptosis_candidates(brain_root: str) -> list[tuple[str, str, int, float]]:
    """
    Find neurons eligible for apoptosis.
    Returns list of (region_name, neuron_path, counter, dormant_days).
    """
    brain = scan_brain(brain_root)
    now = time.time()
    candidates: list[tuple[str, str, int, float]] = []

    for r in brain.regions:
        if r.name == "brainstem":
            continue  # brainstem is immune

        for n in r.neurons:
            if not n.is_dormant or n.counter > 1:
                continue

            dormant_files = list(Path(n.full_path).glob("*.dormant"))
            if not dormant_files:
                continue

            age_days = (now - dormant_files[0].stat().st_mtime) / 86400
            if age_days >= 90:
                candidates.append((r.name, n.path, n.counter, age_days))

    return candidates


def run_apoptosis(brain_root: str, execute: bool = False) -> int:
    """
    Find and optionally delete apoptosis candidates.
    Returns count of candidates found/deleted.
    """
    candidates = find_apoptosis_candidates(brain_root)
    root = Path(brain_root)

    if not candidates:
        print("[APOPTOSIS] No candidates — all neurons healthy.")
        return 0

    print(f"[APOPTOSIS] {len(candidates)} candidates:")
    for region, path, counter, days in candidates:
        print(f"  {region}/{path} (counter:{counter}, dormant:{days:.0f}d)")

    if not execute:
        print("[APOPTOSIS] Dry run — use --execute to delete.")
        return len(candidates)

    deleted = 0
    for region, path, counter, days in candidates:
        full_path = root / region / path
        if full_path.is_dir():
            shutil.rmtree(full_path)
            log_episode(brain_root, "APOPTOSIS", f"{region}/{path} (counter:{counter}, dormant:{days:.0f}d)")
            print(f"  DELETED: {region}/{path}")
            deleted += 1

    print(f"[APOPTOSIS] {deleted} neurons deleted.")

    # Auto re-emit
    from .auto_emit import auto_reinject
    auto_reinject(brain_root)
    return deleted

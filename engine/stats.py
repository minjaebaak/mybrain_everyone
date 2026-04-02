"""
Stats — 뇌 통계 + Vacuum 고아 뉴런 정리

NeuronFS runStats() + runVacuum() 포팅.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from .scan import scan_brain, REGION_PRIORITY, COUNTER_RE


def run_stats(brain_root: str) -> None:
    """Print brain diagnostics: top violations, dormant count, fragmentation."""
    brain = scan_brain(brain_root)
    all_neurons = []
    dormant_count = 0

    for r in brain.regions:
        for n in r.neurons:
            all_neurons.append((r.name, n))
            if n.is_dormant:
                dormant_count += 1

    # Sort by counter desc
    all_neurons.sort(key=lambda x: x[1].counter, reverse=True)

    print("=== mybrain Diagnostic Stats ===")
    print()
    print("[Top 5 Highest Counter]")
    for i, (region, n) in enumerate(all_neurons[:5], 1):
        print(f"  {i}. {region}/{n.path} (counter:{n.counter}, intensity:{n.intensity})")

    print(f"\n[Dormant Neurons]: {dormant_count}")

    # Hippocampus fragmentation
    hippo_count = sum(1 for rn, n in all_neurons if rn == "hippocampus")
    print(f"[Hippocampus Fragmentation]: {hippo_count} memory items")

    # Bomb status
    bombs = [(rn, n) for rn, n in all_neurons if n.has_bomb]
    if bombs:
        print(f"[Active Bombs]: {len(bombs)}")
        for rn, n in bombs:
            print(f"  BOMB: {rn}/{n.path}")
    else:
        print("[Active Bombs]: none")

    # Region balance
    print("\n[Region Balance]")
    for r in brain.regions:
        active = sum(1 for n in r.neurons if not n.is_dormant)
        total_act = sum(n.counter for n in r.neurons if not n.is_dormant)
        bar = "#" * min(active, 30)
        print(f"  P{r.priority} {r.name:13s} {bar} ({active} neurons, {total_act} activation)")


def run_vacuum(brain_root: str, execute: bool = False) -> int:
    """Find and optionally remove orphan folders (no .neuron files, no children)."""
    root = Path(brain_root)
    orphans: list[str] = []

    for region_name in REGION_PRIORITY:
        region_path = root / region_name
        if not region_path.is_dir():
            continue

        for dirpath, dirnames, filenames in os.walk(str(region_path), topdown=False):
            dirpath_p = Path(dirpath)
            if dirpath_p == region_path:
                continue
            if dirpath_p.name.startswith("_"):
                continue

            has_neuron = any(COUNTER_RE.match(f) for f in filenames)
            has_children = bool(dirnames)
            has_axon = any(f.endswith(".axon") for f in filenames)
            has_md = any(f.endswith(".md") for f in filenames)

            if not has_neuron and not has_children and not has_axon and not has_md:
                rel = str(dirpath_p.relative_to(root))
                orphans.append(rel)

    if not orphans:
        print("[VACUUM] No orphan folders found.")
        return 0

    print(f"[VACUUM] {len(orphans)} orphan folders:")
    for o in orphans:
        print(f"  {o}")

    if execute:
        for o in orphans:
            full = root / o
            if full.is_dir():
                shutil.rmtree(full)
                print(f"  REMOVED: {o}")
        print(f"[VACUUM] {len(orphans)} folders removed.")
    else:
        print("[VACUUM] Dry run — use --execute to remove.")

    return len(orphans)

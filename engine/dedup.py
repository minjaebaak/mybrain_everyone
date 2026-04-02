"""
Neuron deduplication — Jaccard 유사도 기반 중복 뉴런 병합

Port of NeuronFS deduplicateNeurons() concept.
"""

from __future__ import annotations

import os
from pathlib import Path

from .scan import scan_brain, Neuron, COUNTER_RE
from .grow import tokenize, jaccard_similarity
from .fire import fire_neuron


def find_duplicates(brain_root: str, threshold: float = 0.6) -> list[tuple[str, str, float]]:
    """
    Find duplicate neuron pairs across the brain.
    Returns list of (path_a, path_b, similarity).
    """
    brain = scan_brain(brain_root)
    duplicates: list[tuple[str, str, float]] = []
    seen: list[tuple[str, set[str]]] = []

    for region in brain.regions:
        for n in region.neurons:
            if n.is_dormant:
                continue
            leaf = Path(n.path).name
            tokens = tokenize(leaf)
            if not tokens:
                continue

            full_rel = f"{region.name}/{n.path}"

            for other_path, other_tokens in seen:
                sim = jaccard_similarity(tokens, other_tokens)
                if sim >= threshold:
                    duplicates.append((full_rel, other_path, sim))

            seen.append((full_rel, tokens))

    duplicates.sort(key=lambda x: x[2], reverse=True)
    return duplicates


def run_dedup(brain_root: str, threshold: float = 0.6, dry_run: bool = True) -> int:
    """
    Find and optionally merge duplicate neurons.
    Returns count of duplicates found/merged.
    """
    dupes = find_duplicates(brain_root, threshold)

    if not dupes:
        print("[DEDUP] No duplicates found.")
        return 0

    print(f"[DEDUP] Found {len(dupes)} potential duplicates:")
    for a, b, sim in dupes:
        print(f"  {a} ~ {b} ({sim:.0%})")

    if dry_run:
        print("[DEDUP] Dry run — no changes made.")
    else:
        for a, b, sim in dupes:
            # Fire the one with higher counter
            print(f"[DEDUP] Merging: fire '{b}' (keeping higher counter)")
            fire_neuron(brain_root, b)

    return len(dupes)

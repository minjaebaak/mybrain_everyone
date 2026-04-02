"""
growNeuron — 새 뉴런 생성 + Jaccard 시냅스 통합

Port of NeuronFS growNeuron() from main.go:981-1061.

Jaccard 유사도 60%+ → 기존 뉴런 fire (중복 방지).
"""

from __future__ import annotations

import os
import re
from pathlib import Path

from .scan import REGION_PRIORITY, COUNTER_RE


def stem(word: str) -> str:
    """Minimal suffix stripping for merge matching. Port of NeuronFS stem()."""
    suffixes = ["ation", "ting", "ning", "ding", "ring", "sing", "ling", "ping", "ging",
                "ing", "ied", "ies", "ness", "ment", "able", "ible", "ful", "less", "ous", "ive", "ed"]
    for s in suffixes:
        if len(word) > len(s) + 2 and word.endswith(s):
            return word[:-len(s)]
    if len(word) >= 4 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def tokenize(name: str) -> set[str]:
    """Split neuron name into stemmed tokens for Jaccard similarity."""
    parts = set(re.split(r"[_\-/\\.\s]+", name.lower())) - {""}
    return {stem(p) for p in parts}


def jaccard_similarity(a: set[str], b: set[str]) -> float:
    """Jaccard similarity between two token sets."""
    if not a or not b:
        return 0.0
    intersection = a & b
    union = a | b
    return len(intersection) / len(union)


def grow_neuron(brain_root: str, neuron_path: str) -> bool:
    """
    Create a new neuron. Returns True if created, False if merged.

    1. Validate region
    2. Check if neuron already exists
    3. Synaptic consolidation: Jaccard 60%+ → fire existing instead
    4. Create folder + 1.neuron
    """
    root = Path(brain_root)
    full_path = root / neuron_path

    # Validate region
    parts = neuron_path.split("/")
    if not parts:
        print(f"[FATAL] Empty neuron path")
        return False
    region = parts[0]
    if region not in REGION_PRIORITY:
        print(f"[FATAL] Invalid region: {region}")
        return False

    # Check if neuron already exists
    if full_path.is_dir():
        print(f"[SKIP] Neuron already exists: {neuron_path}")
        return False

    # Synaptic consolidation: check for similar neurons
    leaf_name = Path(neuron_path).name
    new_tokens = tokenize(leaf_name)

    if new_tokens:
        region_path = root / region
        best_match = ""
        best_similarity = 0.0

        for dirpath, dirnames, filenames in os.walk(str(region_path)):
            dirpath_p = Path(dirpath)
            if dirpath_p == region_path:
                continue
            # Check if this is a neuron (has .neuron files)
            if not any(COUNTER_RE.match(f) for f in filenames):
                continue
            existing_leaf = dirpath_p.name
            existing_tokens = tokenize(existing_leaf)
            sim = jaccard_similarity(new_tokens, existing_tokens)
            if sim > best_similarity:
                best_similarity = sim
                best_match = str(dirpath_p.relative_to(root))

        if best_similarity >= 0.6 and best_match:
            print(f"[MERGE] '{neuron_path}' ~ '{best_match}' ({best_similarity:.0%} similar) -> firing existing")
            from .fire import fire_neuron
            fire_neuron(brain_root, best_match)
            return False

    # Create folder + 1.neuron
    full_path.mkdir(parents=True, exist_ok=True)
    (full_path / "1.neuron").touch()
    print(f"[GROW] {neuron_path} -> 1.neuron")

    # Auto re-emit (NeuronFS markBrainDirty + autoReinject)
    from .auto_emit import auto_reinject
    auto_reinject(brain_root)
    return True

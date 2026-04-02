"""
fireNeuron — 기존 뉴런 카운터 증가

Port of NeuronFS fireNeuron() from main.go:1065-1109.

N.neuron → (N+1).neuron 으로 파일명 변경.
뉴런이 없으면 자동 grow.
"""

from __future__ import annotations

from pathlib import Path
from .scan import COUNTER_RE


def fire_neuron(brain_root: str, neuron_path: str) -> int:
    """
    Increment the counter of an existing neuron.
    Returns the new counter value.
    """
    root = Path(brain_root)
    full_path = root / neuron_path

    if not full_path.is_dir():
        print(f"[WARN] Neuron not found: {neuron_path} — auto-growing...")
        from .grow import grow_neuron
        grow_neuron(brain_root, neuron_path)
        return 1

    # Find current counter
    current_counter = 0
    current_file = None

    for entry in full_path.iterdir():
        m = COUNTER_RE.match(entry.name)
        if m:
            cnt = int(m.group(1))
            if cnt > current_counter:
                current_counter = cnt
                current_file = entry

    new_counter = current_counter + 1

    # Delete old counter file
    if current_file is not None:
        try:
            current_file.unlink()
        except OSError as e:
            print(f"[WARN] fire: old counter cleanup: {e}")

    # Create new counter file
    new_file = full_path / f"{new_counter}.neuron"
    new_file.touch()

    print(f"[FIRE] {neuron_path} -> {current_counter} -> {new_counter}")

    # Auto re-emit (NeuronFS markBrainDirty + autoReinject)
    from .auto_emit import auto_reinject
    auto_reinject(brain_root)
    return new_counter

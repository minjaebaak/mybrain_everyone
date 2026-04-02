"""
rollbackNeuron — 카운터 감소 (최소 1)

Port of NeuronFS rollbackNeuron() from main.go:1114-1164.

잘못된 지식을 되돌릴 때 사용.
"""

from __future__ import annotations

from pathlib import Path
from .scan import COUNTER_RE


def rollback_neuron(brain_root: str, neuron_path: str) -> int:
    """
    Decrement the counter of an existing neuron. Minimum is 1.
    Returns the new counter value, or -1 on error.
    """
    root = Path(brain_root)
    full_path = root / neuron_path

    if not full_path.is_dir():
        print(f"[ROLLBACK] Neuron not found: {neuron_path}")
        return -1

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

    if current_counter <= 1:
        print(f"[ROLLBACK] {neuron_path} counter already at minimum ({current_counter})")
        return current_counter

    new_counter = current_counter - 1

    # Delete old counter file
    if current_file is not None:
        try:
            current_file.unlink()
        except OSError as e:
            print(f"[WARN] rollback: old counter cleanup: {e}")

    # Create new counter file
    new_file = full_path / f"{new_counter}.neuron"
    new_file.touch()

    print(f"[ROLLBACK] {neuron_path} -> {current_counter} -> {new_counter}")

    # Auto re-emit
    from .auto_emit import auto_reinject
    auto_reinject(brain_root)
    return new_counter

"""
signalNeuron — dopamine/bomb/memory 신호 추가

Port of NeuronFS signalNeuron() from main.go:1168-1224.
"""

from __future__ import annotations

import re
from pathlib import Path


DOPAMINE_RE = re.compile(r"^dopamine(\d+)\.neuron$")
MEMORY_RE = re.compile(r"^memory(\d+)\.neuron$")


def signal_neuron(brain_root: str, neuron_path: str, sig_type: str) -> bool:
    """
    Add a signal to a neuron.

    sig_type: "dopamine" | "bomb" | "memory"
    Returns True on success.
    """
    root = Path(brain_root)
    full_path = root / neuron_path

    if not full_path.is_dir():
        print(f"[FATAL] Neuron not found: {neuron_path}")
        return False

    if sig_type == "dopamine":
        next_dopa = 1
        for entry in full_path.iterdir():
            m = DOPAMINE_RE.match(entry.name)
            if m:
                n = int(m.group(1))
                if n >= next_dopa:
                    next_dopa = n + 1
        (full_path / f"dopamine{next_dopa}.neuron").touch()
        print(f"[SIGNAL] dopamine{next_dopa} -> {neuron_path}")

    elif sig_type == "bomb":
        (full_path / "bomb.neuron").touch()
        print(f"[SIGNAL] BOMB -> {neuron_path}")

    elif sig_type == "memory":
        next_mem = 1
        for entry in full_path.iterdir():
            m = MEMORY_RE.match(entry.name)
            if m:
                n = int(m.group(1))
                if n >= next_mem:
                    next_mem = n + 1
        (full_path / f"memory{next_mem}.neuron").touch()
        print(f"[SIGNAL] memory{next_mem} -> {neuron_path}")

    else:
        print(f"[FATAL] Unknown signal type: {sig_type} (use dopamine|bomb|memory)")
        return False

    # Auto re-emit (NeuronFS markBrainDirty + autoReinject)
    from .auto_emit import auto_reinject
    auto_reinject(brain_root)
    return True

"""
runDecay — N일 미접촉 뉴런을 dormant로 전환

Port of NeuronFS runDecay() from main.go:1228-1295.
"""

from __future__ import annotations

import os
import time
from pathlib import Path

from .scan import REGION_PRIORITY, COUNTER_RE, DOPAMINE_RE


def run_decay(brain_root: str, days: int = 30) -> int:
    """
    Mark neurons untouched for N days as dormant.
    Returns the number of neurons decayed.
    """
    cutoff = time.time() - (days * 86400)
    decayed = 0
    root = Path(brain_root)

    for region_name in REGION_PRIORITY:
        region_path = root / region_name
        if not region_path.is_dir():
            continue

        # brainstem is immune to decay
        if region_name == "brainstem":
            continue

        for dirpath, dirnames, filenames in os.walk(str(region_path)):
            dirpath_p = Path(dirpath)
            if dirpath_p == region_path:
                continue

            # Skip already dormant
            if any(f.endswith(".dormant") for f in filenames):
                continue

            # Skip if no .neuron files (not a real neuron)
            if not any(COUNTER_RE.match(f) or DOPAMINE_RE.match(f) for f in filenames):
                continue

            # Check most recent modification
            most_recent = 0.0
            for f in filenames:
                try:
                    fmtime = (dirpath_p / f).stat().st_mtime
                    if fmtime > most_recent:
                        most_recent = fmtime
                except OSError:
                    pass

            if most_recent > 0 and most_recent < cutoff:
                rel = dirpath_p.relative_to(root)
                dormant_file = dirpath_p / "decay.dormant"
                dormant_file.write_text(
                    f"Decayed: {time.strftime('%Y-%m-%d')}\nDays inactive: {days}\n",
                    encoding="utf-8",
                )
                print(f"[DECAY] {rel}")
                decayed += 1

    print(f"[DECAY] Complete: {decayed} neurons decayed (>{days} days)")
    return decayed

"""
NeuronFS Brain Scanner — scanBrain() 포팅

Axiom: Folder=Neuron | File=Trace | Path=Sentence

폴더 트리를 순회하여 Brain 구조체를 생성한다.
- N.neuron → counter (교정 횟수)
- dopamineN.neuron → dopamine (보상)
- N.contra → contra (억제)
- bomb.neuron → 회로 차단기
- *.dormant → 수면 상태
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from datetime import datetime

# ─── Region priority (hardcoded — no folder prefix numbers) ───

REGION_PRIORITY: dict[str, int] = {
    "brainstem": 0,
    "limbic": 1,
    "hippocampus": 2,
    "sensors": 3,
    "cortex": 4,
    "ego": 5,
    "prefrontal": 6,
}

REGION_ICONS: dict[str, str] = {
    "brainstem": "\U0001f6e1\ufe0f",   # 🛡️
    "limbic": "\U0001f493",             # 💓
    "hippocampus": "\U0001f4dd",        # 📝
    "sensors": "\U0001f441\ufe0f",      # 👁️
    "cortex": "\U0001f9e0",             # 🧠
    "ego": "\U0001f3ad",               # 🎭
    "prefrontal": "\U0001f3af",        # 🎯
}

REGION_KO: dict[str, str] = {
    "brainstem": "양심/본능",
    "limbic": "감정 필터",
    "hippocampus": "기록/기억",
    "sensors": "환경 제약",
    "cortex": "지식/기술",
    "ego": "성향/톤",
    "prefrontal": "목표/계획",
}

# ─── Regex for trace files ───
COUNTER_RE = re.compile(r"^(\d+)\.neuron$")
DOPAMINE_RE = re.compile(r"^dopamine(\d+)\.neuron$")
CONTRA_RE = re.compile(r"^(\d+)\.contra$")

# Emission thresholds
EMIT_THRESHOLD = 5      # min counter to appear in region listings
SPOTLIGHT_DAYS = 7       # days a new neuron gets spotlight regardless of counter


@dataclass
class Neuron:
    """A folder in the brain tree."""
    name: str               # folder name
    path: str               # relative path from region root (e.g. "debugging/timezone")
    full_path: str          # absolute path
    counter: int = 0        # from N.neuron filename
    contra: int = 0         # from N.contra filename
    dopamine: int = 0       # from dopamineN.neuron filename
    intensity: int = 0      # Counter - Contra + Dopamine
    polarity: float = 0.5   # net / total (-1.0 ~ +1.0)
    has_bomb: bool = False
    has_memory: bool = False
    has_goal: bool = False
    goal_text: str = ""
    geofence: str = ""
    is_dormant: bool = False
    depth: int = 0
    mod_time: float = 0.0   # timestamp of most recent .neuron file


@dataclass
class Region:
    """A top-level brain region (P0-P6)."""
    name: str
    priority: int
    path: str
    neurons: list[Neuron] = field(default_factory=list)
    axons: list[str] = field(default_factory=list)
    has_bomb: bool = False


@dataclass
class Brain:
    """The complete brain structure."""
    root: str
    regions: list[Region] = field(default_factory=list)


def scan_brain(root: str) -> Brain:
    """
    Scan a brain directory tree and build the Brain structure.
    Port of NeuronFS scanBrain() from main.go:362-573.
    """
    brain = Brain(root=root)
    root_path = Path(root)

    if not root_path.is_dir():
        return brain

    for entry in sorted(root_path.iterdir()):
        if not entry.is_dir():
            continue

        name = entry.name
        if name not in REGION_PRIORITY:
            continue

        priority = REGION_PRIORITY[name]
        region_path = str(entry)
        region = Region(name=name, priority=priority, path=region_path)

        # Scan for .axon files at region root
        for axon_file in entry.glob("*.axon"):
            content = axon_file.read_text(encoding="utf-8", errors="ignore").strip()
            target = content.removeprefix("TARGET: ").strip()
            if target:
                region.axons.append(target)

        # Map of relative_path → Neuron
        neuron_map: dict[str, Neuron] = {}

        # Scan flat neurons at region root (e.g. brainstem: rule_name.1.neuron)
        flat_re = re.compile(r"^(.+)\.(\d+)\.neuron$")
        flat_simple_re = re.compile(r"^(.+)\.neuron$")

        for nf in entry.glob("*.neuron"):
            fname = nf.name
            neuron_name = None
            counter = 0

            m = flat_re.match(fname)
            if m:
                neuron_name = m.group(1)
                counter = int(m.group(2))
            else:
                m2 = flat_simple_re.match(fname)
                if m2:
                    neuron_name = m2.group(1)
                    if neuron_name == "bomb" or neuron_name.startswith("dopamine") or neuron_name.startswith("memory"):
                        continue
                else:
                    continue

            if neuron_name in neuron_map:
                if counter > neuron_map[neuron_name].counter:
                    neuron_map[neuron_name].counter = counter
            else:
                n = Neuron(
                    name=neuron_name,
                    path=neuron_name,
                    full_path=str(entry / neuron_name),
                    depth=0,
                    counter=counter,
                    mod_time=nf.stat().st_mtime,
                )
                if fname == "bomb.neuron":
                    n.has_bomb = True
                    region.has_bomb = True
                neuron_map[neuron_name] = n

        # Walk neuron folders
        for dirpath, dirnames, filenames in os.walk(region_path):
            dirpath_p = Path(dirpath)
            if dirpath_p == entry:
                continue

            basename = dirpath_p.name
            if basename.startswith("_") or basename.startswith("."):
                if basename != "_sandbox":
                    # Skip hidden/special dirs
                    dirnames.clear()
                    continue

            rel_path = str(dirpath_p.relative_to(entry))
            depth = rel_path.count(os.sep)

            if rel_path not in neuron_map:
                n = Neuron(
                    name=basename,
                    path=rel_path,
                    full_path=str(dirpath_p),
                    depth=depth,
                    mod_time=dirpath_p.stat().st_mtime,
                )
                neuron_map[rel_path] = n
            else:
                n = neuron_map[rel_path]
                n.full_path = str(dirpath_p)
                n.depth = depth
                dir_mtime = dirpath_p.stat().st_mtime
                if dir_mtime > n.mod_time:
                    n.mod_time = dir_mtime

            # Parse trace files in this neuron folder
            for fname in filenames:
                fpath = dirpath_p / fname
                try:
                    fmtime = fpath.stat().st_mtime
                    if fmtime > n.mod_time:
                        n.mod_time = fmtime
                except OSError:
                    pass

                # Counter: N.neuron
                m = COUNTER_RE.match(fname)
                if m:
                    cnt = int(m.group(1))
                    if cnt > n.counter:
                        n.counter = cnt

                # Dopamine: dopamineN.neuron
                m = DOPAMINE_RE.match(fname)
                if m:
                    cnt = int(m.group(1))
                    n.dopamine += cnt

                # Contra: N.contra (not in brainstem)
                if fname.endswith(".contra") and name != "brainstem":
                    m = CONTRA_RE.match(fname)
                    if m:
                        cnt = int(m.group(1))
                        if cnt > n.contra:
                            n.contra = cnt

                # Bomb
                if fname == "bomb.neuron":
                    n.has_bomb = True
                    region.has_bomb = True

                # Memory
                if fname.startswith("memory"):
                    n.has_memory = True

                # Dormant
                if fname.endswith(".dormant"):
                    n.is_dormant = True

            # Goal files
            goal_files = list(dirpath_p.glob("*.goal"))
            if goal_files:
                n.has_goal = True
                try:
                    n.goal_text = goal_files[0].read_text(encoding="utf-8", errors="ignore").strip()
                except OSError:
                    pass

            # Geofence files
            geofence_files = list(dirpath_p.glob("*.geofence"))
            if geofence_files:
                try:
                    n.geofence = geofence_files[0].read_text(encoding="utf-8", errors="ignore").strip()
                except OSError:
                    pass

        # Finalize: compute intensity/polarity, sort, and add to region
        for path_key in sorted(neuron_map.keys()):
            n = neuron_map[path_key]
            n.intensity = n.counter - n.contra + n.dopamine
            total_signals = n.counter + n.contra + n.dopamine
            if total_signals > 0:
                n.polarity = (n.counter + n.dopamine - n.contra) / total_signals
            else:
                n.polarity = 0.5
            region.neurons.append(n)

        brain.regions.append(region)

    # Sort regions by priority
    brain.regions.sort(key=lambda r: r.priority)

    return brain

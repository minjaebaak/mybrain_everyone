"""
Auto-emit — 뇌 변경 시 자동으로 GENESIS.md 갱신

NeuronFS의 markBrainDirty() + autoReinject() 포팅.

모든 mutation(grow/fire/signal/inbox)이 완료된 후 자동으로 3-tier emit을 실행한다.
해시 비교로 실제 변경이 있을 때만 파일을 다시 쓴다.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

# 마지막 emit 시점의 뇌 상태 해시
_last_mount_hash: str = ""


def compute_mount_hash(brain_root: str) -> str:
    """
    뇌의 현재 상태를 해시로 계산.
    모든 .neuron/.contra/.dormant 파일의 경로를 정렬하여 해시.
    """
    root = Path(brain_root)
    traces: list[str] = []
    for p in sorted(root.rglob("*.neuron")):
        traces.append(str(p.relative_to(root)))
    for p in sorted(root.rglob("*.contra")):
        traces.append(str(p.relative_to(root)))
    for p in sorted(root.rglob("*.dormant")):
        traces.append(str(p.relative_to(root)))
    content = "\n".join(traces)
    return hashlib.md5(content.encode()).hexdigest()[:12]


def auto_reinject(brain_root: str, project: str = "", claude_output: str = "") -> bool:
    """
    뇌 상태가 변경되었으면 3-tier emit + CLAUDE.md 주입.
    Returns True if emitted, False if skipped (no change).
    """
    global _last_mount_hash

    new_hash = compute_mount_hash(brain_root)
    if new_hash == _last_mount_hash:
        return False

    _last_mount_hash = new_hash

    from .emit import write_all_tiers, write_for_target
    write_all_tiers(brain_root, project=project)
    if claude_output:
        write_for_target(brain_root, "claude", project=project, output_path=claude_output)
    return True

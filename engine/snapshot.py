"""
gitSnapshot — 뇌 상태를 git으로 자동 커밋

Port of NeuronFS gitSnapshot() from main.go:1603-1700.
"""

from __future__ import annotations

import subprocess
from pathlib import Path


def git_snapshot(brain_root: str) -> bool:
    """
    Auto-commit brain state changes to git.
    Returns True if committed, False if no changes.
    """
    root = Path(brain_root).parent  # mybrain_minjaebaak root (git repo)

    git_dir = root / ".git"
    if not git_dir.is_dir():
        print("[GIT] Not a git repo, skipping snapshot")
        return False

    # Check for changes
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain", "brain/"],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=10,
        )
        if not result.stdout.strip():
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False

    # Count changes
    changes = [l for l in result.stdout.strip().split("\n") if l.strip()]
    change_count = len(changes)

    # Stage brain/ changes
    try:
        subprocess.run(
            ["git", "add", "brain/", "GENESIS.md"],
            cwd=str(root),
            capture_output=True,
            timeout=10,
        )

        # Commit
        msg = f"brain: {change_count} neuron changes"
        subprocess.run(
            ["git", "commit", "-m", msg],
            cwd=str(root),
            capture_output=True,
            timeout=10,
        )
        print(f"[GIT] Snapshot: {change_count} changes committed")
        return True
    except (subprocess.TimeoutExpired, FileNotFoundError) as e:
        print(f"[GIT] Snapshot failed: {e}")
        return False

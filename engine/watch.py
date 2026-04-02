"""
Watch mode — brain 파일 변경 감시 + 자동 re-emit

polling 방식: compute_mount_hash()로 주기적 비교.
변경 감지 시 3-tier emit + CLAUDE.md 주입.
"""

from __future__ import annotations

import signal
import time

from .auto_emit import auto_reinject, compute_mount_hash


def watch_brain(
    brain_root: str,
    interval: int = 2,
    project: str = "",
    claude_output: str = "",
) -> None:
    """brain/ 디렉토리 감시. 변경 시 자동 emit."""

    running = True

    def handle_signal(sig, frame):
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    # 초기 emit
    auto_reinject(brain_root, project=project, claude_output=claude_output)
    last_hash = compute_mount_hash(brain_root)

    print(f"[WATCH] Monitoring {brain_root} (interval: {interval}s)")
    if claude_output:
        print(f"[WATCH] CLAUDE.md target: {claude_output}")
    print(f"[WATCH] Initial hash: {last_hash}")
    print("[WATCH] Press Ctrl+C to stop")

    while running:
        time.sleep(interval)
        new_hash = compute_mount_hash(brain_root)
        if new_hash != last_hash:
            print(f"[WATCH] Change detected: {last_hash} -> {new_hash}")
            emitted = auto_reinject(brain_root, project=project, claude_output=claude_output)
            if emitted:
                print(f"[WATCH] Re-emitted at {time.strftime('%H:%M:%S')}")
            last_hash = new_hash

    print("\n[WATCH] Stopped")

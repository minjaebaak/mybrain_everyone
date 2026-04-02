"""
processInbox — corrections.jsonl을 읽어 뉴런 생성/강화

Port of NeuronFS processInbox() from main.go:1421+.

corrections.jsonl 형식:
  {"type":"correction","path":"cortex/category/rule_name","text":"교정 사유","counter_add":1}
"""

from __future__ import annotations

import json
from pathlib import Path

from .grow import grow_neuron
from .fire import fire_neuron
from .episode import log_episode


def process_inbox(brain_root: str) -> int:
    """
    Process _inbox/corrections.jsonl and apply corrections.
    Returns the number of corrections processed.
    """
    root = Path(brain_root)
    inbox_file = root / "_inbox" / "corrections.jsonl"

    if not inbox_file.exists():
        return 0

    content = inbox_file.read_text(encoding="utf-8", errors="ignore").strip()
    if not content:
        return 0

    processed = 0
    remaining_lines: list[str] = []

    for line in content.split("\n"):
        line = line.strip()
        if not line:
            continue

        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            remaining_lines.append(line)
            continue

        entry_type = entry.get("type", "")
        path = entry.get("path", "")
        text = entry.get("text", "")
        counter_add = entry.get("counter_add", 1)

        if not path:
            continue

        if entry_type == "correction":
            # Check if neuron exists
            neuron_dir = root / path
            if neuron_dir.is_dir():
                # Fire existing neuron
                for _ in range(counter_add):
                    fire_neuron(brain_root, path)
            else:
                # Grow new neuron (starts at 1)
                grow_neuron(brain_root, path)
                # Fire remaining times if counter_add > 1
                for _ in range(counter_add - 1):
                    fire_neuron(brain_root, path)

            log_episode(brain_root, "INBOX", f"{entry_type}: {path} — {text}")
            processed += 1

    # Clear processed entries (keep unprocessable lines)
    if remaining_lines:
        inbox_file.write_text("\n".join(remaining_lines) + "\n", encoding="utf-8")
    else:
        inbox_file.write_text("", encoding="utf-8")

    if processed:
        print(f"[INBOX] Processed {processed} corrections")
    return processed

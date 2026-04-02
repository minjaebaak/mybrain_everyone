"""
Episode logging — 세션 이벤트를 hippocampus에 기록

Port of NeuronFS logEpisode() + collectEpisodes() from main.go & evolve.go.
"""

from __future__ import annotations

import re
import time
from datetime import datetime, timedelta
from pathlib import Path


MEMORY_RE = re.compile(r"^memory(\d+)\.neuron$")


def log_episode(brain_root: str, event: str, detail: str) -> None:
    """Log an event to hippocampus/session_log as memoryN.neuron."""
    root = Path(brain_root)
    log_dir = root / "hippocampus" / "session_log"
    log_dir.mkdir(parents=True, exist_ok=True)

    # Find next memory number
    next_num = 1
    for entry in log_dir.iterdir():
        m = MEMORY_RE.match(entry.name)
        if m:
            n = int(m.group(1))
            if n >= next_num:
                next_num = n + 1

    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    content = f"[{timestamp}] {event}: {detail}"

    mem_file = log_dir / f"memory{next_num}.neuron"
    mem_file.write_text(content, encoding="utf-8")


def collect_episodes(brain_root: str, limit: int = 100) -> list[str]:
    """Collect recent episode logs from hippocampus."""
    root = Path(brain_root)
    log_dir = root / "hippocampus" / "session_log"
    if not log_dir.is_dir():
        return []

    entries: list[tuple[int, str]] = []
    for entry in log_dir.iterdir():
        m = MEMORY_RE.match(entry.name)
        if m:
            num = int(m.group(1))
            try:
                content = entry.read_text(encoding="utf-8", errors="ignore").strip()
                if content:
                    entries.append((num, content))
            except OSError:
                pass

    entries.sort(key=lambda x: x[0])
    return [content for _, content in entries[-limit:]]


KNOWN_REGIONS = {"brainstem", "limbic", "hippocampus", "sensors", "cortex", "ego", "prefrontal"}


def _make_description(event: str, detail: str, path: str, project: str) -> str:
    """이벤트를 자연어 설명으로 변환."""
    name = path.split("/")[-1].replace("_", " ") if path else ""
    clean_event = event.replace(":API", "")

    if clean_event == "SESSION:START":
        return f"{project or '알 수 없는'} 프로젝트 세션 시작"
    elif clean_event == "SESSION:STOP":
        # 작업 요약이 있으면 포함
        work = ""
        if " -- " in detail:
            raw_work = detail.split(" -- ", 1)[1]
            # commits: abc1234 feat: something | modified: file.py → 자연어화
            parts = []
            for segment in raw_work.split(" | "):
                segment = segment.strip()
                if segment.startswith("commits:"):
                    commits = segment[8:].strip()
                    # 여러 줄 커밋을 첫 번째만 추출
                    first_commit = commits.split("\n")[0].strip()
                    if first_commit:
                        # "abc1234 feat: something" → "feat: something"
                        msg = first_commit.split(" ", 1)[1] if " " in first_commit else first_commit
                        parts.append(msg)
                elif segment.startswith("modified:"):
                    files = segment[9:].strip().replace("\n", ", ")
                    parts.append(f"수정: {files}")
                elif segment.startswith("staged:"):
                    files = segment[7:].strip().replace("\n", ", ")
                    parts.append(f"스테이징: {files}")
            if parts:
                work = " — " + "; ".join(parts)
        return f"{project or '알 수 없는'} 세션 종료{work}"
    elif clean_event == "FIRE":
        counter = detail.split(" -> ")[-1].strip() if " -> " in detail else ""
        return f"{name} 뉴런 발화 (카운터: {counter})" if counter else f"{name} 뉴런 발화"
    elif clean_event == "GROW":
        return f"{name} 뉴런 생성"
    elif clean_event.startswith("SIGNAL:"):
        sig_type = clean_event.split(":", 1)[1]
        return f"{name} {sig_type} 신호"
    elif clean_event.startswith("CORRECTION"):
        return f"교정 감지: {detail}"
    elif clean_event.startswith("PRAISE"):
        return f"칭찬 감지: {detail}"
    elif clean_event == "THREADS_FEEDBACK":
        return detail
    elif clean_event.startswith("INBOX"):
        return f"인박스 처리: {detail}"
    elif clean_event == "APOPTOSIS":
        return f"{name} 뉴런 제거"
    elif clean_event == "ROLLBACK":
        return f"{name} 롤백"
    else:
        return detail


def get_recent_episodes(brain_root: str, minutes: int = 5) -> list[dict]:
    """최근 N분 내 에피소드를 구조화된 dict 리스트로 반환."""
    root = Path(brain_root)
    log_dir = root / "hippocampus" / "session_log"
    if not log_dir.is_dir():
        return []

    now = datetime.now()
    cutoff = now - timedelta(minutes=minutes)
    results: list[dict] = []

    for entry in log_dir.iterdir():
        m = MEMORY_RE.match(entry.name)
        if not m:
            continue
        try:
            content = entry.read_text(encoding="utf-8", errors="ignore").strip()
            if not content:
                continue
        except OSError:
            continue

        # Parse: "[2026-04-01 10:28:18] FIRE:API: brainstem/rule -> 100"
        bracket_end = content.find("] ")
        if bracket_end < 0 or not content.startswith("["):
            continue
        ts_str = content[1:bracket_end]
        try:
            ts = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
        if ts < cutoff:
            continue

        rest = content[bracket_end + 2:]  # "FIRE:API: brainstem/rule -> 100"
        colon_pos = rest.find(": ")
        if colon_pos < 0:
            continue
        event = rest[:colon_pos]     # "FIRE:API"
        detail = rest[colon_pos + 2:]  # "brainstem/rule -> 100"

        # Extract region from detail path
        path_part = detail.split(" -> ")[0].split(" -- ")[0].strip()
        first_segment = path_part.split("/")[0].strip()
        region = first_segment if first_segment in KNOWN_REGIONS else "unknown"

        # Infer source from event string
        if ":API" in event:
            source = "API"
        elif event.startswith("INBOX"):
            source = "Inbox"
        elif event.startswith("CORRECTION:"):
            source = event.split(":", 1)[1] or "Hook"
        elif event.startswith("PRAISE:"):
            source = event.split(":", 1)[1] or "Hook"
        elif event.startswith("SESSION:"):
            source = "System"
        elif event.startswith("APOPTOSIS") or event.startswith("ROLLBACK"):
            source = "System"
        else:
            source = "CLI/MCP"

        # Extract project name from detail
        project = ""
        if "project=" in detail:
            for part in detail.split():
                if part.startswith("project="):
                    project = part.split("=", 1)[1]
                    break

        # Generate natural language description
        description = _make_description(event, detail, path_part, project)

        ago = int((now - ts).total_seconds())
        results.append({
            "region": region,
            "event": event,
            "path": path_part,
            "ago": ago,
            "source": source,
            "detail": detail.strip(),
            "timestamp": ts_str,
            "project": project,
            "description": description,
        })

    results.sort(key=lambda x: x["ago"])
    return results

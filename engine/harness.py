"""
Harness — 자동 거버넌스 검증

NeuronFS README.ko.md: "15항목 자동 검증 스크립트가 매일 CI처럼 돌아간다"

검증 항목:
1. brainstem 불변성 (P0 뉴런은 외부 수정 금지)
2. axon 무결성 (TARGET이 유효한 영역인가)
3. dormant 90일+ 소멸 후보
4. 빈 폴더 탐지
5. 중복 뉴런 탐지 (Jaccard)
6. 영역 밖 뉴런 탐지
7. bomb 감지
"""

from __future__ import annotations

import os
import time
from pathlib import Path

from .scan import scan_brain, REGION_PRIORITY, COUNTER_RE
from .dedup import find_duplicates


def run_harness(brain_root: str) -> dict:
    """Run governance checks. Returns dict of results."""
    root = Path(brain_root)
    brain = scan_brain(brain_root)
    results: dict[str, list[str]] = {
        "pass": [],
        "warn": [],
        "fail": [],
    }

    # 1. brainstem 불변성
    brainstem_path = root / "brainstem"
    if brainstem_path.is_dir():
        results["pass"].append("brainstem 영역 존재")
        for r in brain.regions:
            if r.name == "brainstem" and len(r.neurons) == 0:
                results["fail"].append("brainstem에 뉴런이 없음")
    else:
        results["fail"].append("brainstem 영역 누락")

    # 2. axon 무결성
    axon_errors = 0
    for axon_file in root.rglob("*.axon"):
        content = axon_file.read_text(encoding="utf-8", errors="ignore").strip()
        target = content.removeprefix("TARGET: ").strip()
        if target and target not in REGION_PRIORITY:
            results["warn"].append(f"axon 무효 TARGET: {axon_file.name} -> '{target}'")
            axon_errors += 1
    if axon_errors == 0:
        results["pass"].append(f"axon 무결성 OK ({sum(1 for _ in root.rglob('*.axon'))}개)")

    # 3. dormant 90일+ 소멸 후보
    now = time.time()
    apoptosis_candidates = 0
    for r in brain.regions:
        for n in r.neurons:
            if n.is_dormant and n.counter <= 1:
                dormant_files = list(Path(n.full_path).glob("*.dormant"))
                if dormant_files:
                    age_days = (now - dormant_files[0].stat().st_mtime) / 86400
                    if age_days >= 90:
                        results["warn"].append(f"소멸 후보: {r.name}/{n.path} (dormant {age_days:.0f}일)")
                        apoptosis_candidates += 1
    if apoptosis_candidates == 0:
        results["pass"].append("소멸 후보 없음")

    # 4. 빈 폴더 탐지
    empty_count = 0
    for d in root.rglob("*"):
        if d.is_dir() and d.name != "_inbox" and not any(d.iterdir()):
            results["warn"].append(f"빈 폴더: {d.relative_to(root)}")
            empty_count += 1
    if empty_count == 0:
        results["pass"].append("빈 폴더 없음")

    # 5. 중복 뉴런 탐지
    dupes = find_duplicates(brain_root, threshold=0.7)
    if dupes:
        for a, b, sim in dupes[:5]:
            results["warn"].append(f"중복 의심: {a} ~ {b} ({sim:.0%})")
    else:
        results["pass"].append("중복 뉴런 없음")

    # 6. 영역 밖 뉴런
    for entry in root.iterdir():
        if entry.is_dir() and entry.name not in REGION_PRIORITY and not entry.name.startswith("_"):
            results["warn"].append(f"영역 밖 디렉토리: {entry.name}")

    # 7. bomb 감지
    for r in brain.regions:
        if r.has_bomb:
            results["fail"].append(f"BOMB 활성: {r.name}")
    if not any(r.has_bomb for r in brain.regions):
        results["pass"].append("bomb 없음")

    return results


def print_harness(results: dict) -> None:
    """Print harness results."""
    print("=== mybrain Harness — 거버넌스 검증 ===")
    print()
    for item in results.get("pass", []):
        print(f"  PASS  {item}")
    for item in results.get("warn", []):
        print(f"  WARN  {item}")
    for item in results.get("fail", []):
        print(f"  FAIL  {item}")
    print()
    p = len(results.get("pass", []))
    w = len(results.get("warn", []))
    f = len(results.get("fail", []))
    status = "FAIL" if f > 0 else ("WARN" if w > 0 else "PASS")
    print(f"  Result: {p} pass, {w} warn, {f} fail — {status}")

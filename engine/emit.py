"""
3-Tier Emit System — 뇌 상태를 AI가 읽을 수 있는 문서로 방출

Port of NeuronFS emit.go.

Tier 1: GENESIS.md — 부트스트랩 (~500 tokens), 세션 시작 시 자동 로드
Tier 2: _index.md  — 뇌 전체 개요
Tier 3: _rules.md  — 영역별 상세
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from .scan import (
    Brain, Region, Neuron,
    REGION_ICONS, REGION_KO,
    EMIT_THRESHOLD, SPOTLIGHT_DAYS,
    scan_brain,
)
from .subsumption import SubsumptionResult, run_subsumption


def path_to_sentence(path: str) -> str:
    """Convert neuron path to readable sentence."""
    parts = path.replace("\\", "/").split("/")
    return " > ".join(p.replace("_", " ") for p in parts)


def sorted_active_neurons(neurons: list[Neuron], limit: int) -> list[Neuron]:
    """Sort non-dormant neurons by counter+dopamine descending, return top N."""
    active = [n for n in neurons if not n.is_dormant]
    active.sort(key=lambda n: n.counter + n.dopamine, reverse=True)
    return active[:limit]


def intensity_prefix(counter: int) -> str:
    """Return hanja micro-opcode prefix based on counter.
    禁(금지) 必(필수) 推(추천) — NeuronFS convention."""
    if counter >= 10:
        return "禁"
    elif counter >= 5:
        return "必"
    elif counter >= 3:
        return "推"
    return ""


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TIER 1: GENESIS.md Bootstrap
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def emit_bootstrap(result: SubsumptionResult, brain_root: str, project: str = "") -> str:
    """Generate Tier 1 GENESIS.md content."""
    lines: list[str] = []
    now = datetime.now()
    # Resolve to absolute path for cross-project readability
    brain_root = str(Path(brain_root).resolve())

    lines.append("<!-- MYBRAIN:START -->")
    lines.append(f"<!-- Generated: {now.strftime('%Y-%m-%dT%H:%M:%S')} -->")
    lines.append("<!-- Axiom: Folder=Neuron | File=Trace | Path=Sentence -->")
    lines.append(f"<!-- Active: {result.fired_neurons}/{result.total_neurons} neurons | Total activation: {result.total_counter} -->")
    lines.append("")

    if result.bomb_source:
        lines.append(f"## CIRCUIT BREAKER: {result.bomb_source}")
        lines.append("**ALL OPERATIONS HALTED. REPAIR REQUIRED.**")
        lines.append("")
        lines.append("<!-- MYBRAIN:END -->")
        return "\n".join(lines)

    lines.append("## mybrain Active Rules")
    lines.append("")

    # ━━━ SUBSUMPTION CASCADE ━━━
    lines.append("### Subsumption Cascade")
    lines.append("```")
    lines.append("brainstem <-> limbic <-> hippocampus <-> sensors <-> cortex <-> ego <-> prefrontal")
    lines.append("  (P0)         (P1)       (P2)          (P3)       (P4)     (P5)      (P6)")
    lines.append("```")
    lines.append("낮은 P가 높은 P를 항상 우선. bomb은 전체 정지.")
    lines.append("")

    # ━━━ BRAINSTEM 전체 (양심/본능 — 전부 중요) ━━━
    lines.append("### 핵심지침 (brainstem)")
    for region in result.active_regions:
        if region.name == "brainstem":
            all_bs = sorted_active_neurons(region.neurons, 999)
            for idx, n in enumerate(all_bs, 1):
                lines.append(f"{idx}. **{path_to_sentence(n.path)}** ({n.counter})")
            break
    lines.append("")

    # ━━━ GROWTH PROTOCOL (강제) ━━━
    lines.append("### 禁 자가 성장 프로토콜 (강제 — 위반 시 규칙 불이행)")
    lines.append("")
    lines.append("**사용자 교정 감지 → 즉시 MCP `correct` 호출. 예외 없음.**")
    lines.append("")
    lines.append("| 감지 패턴 | 행동 | MCP 호출 |")
    lines.append("|----------|------|---------|")
    lines.append("| \"아니\", \"다시\", \"왜 또\", \"그거 말고\" | 교정 | `correct(path=\"cortex/[카테고리]/[규칙명]\", text=\"교정 사유\")` — 🔴 반드시 호출 |")
    lines.append("| \"좋아\", \"맞아\", \"잘했어\", \"완벽\" | 칭찬 | `signal(path, \"dopamine\")` |")
    lines.append("| 같은 실수 3회 | 차단 | `signal(path, \"bomb\")` |")
    lines.append("")
    lines.append("교정을 감지하고 기록하지 않으면 brainstem 규칙 위반.")
    lines.append("")

    # ━━━ PER-REGION MOUNTED NEURONS ━━━
    spotlight_cutoff = now.timestamp() - (SPOTLIGHT_DAYS * 86400)

    for region in result.active_regions:
        if region.name == "brainstem":
            continue  # Already shown in TOP 5

        icon = REGION_ICONS.get(region.name, "")
        ko = REGION_KO.get(region.name, "")

        # Collect active neurons above threshold
        mounted: list[Neuron] = []
        for n in region.neurons:
            if n.is_dormant:
                continue
            # cortex: require counter+dopamine >= 10
            if region.name == "cortex" and (n.counter + n.dopamine) < 10:
                continue
            if n.counter >= EMIT_THRESHOLD or n.mod_time > spotlight_cutoff:
                mounted.append(n)

        if not mounted:
            continue

        # Sort by counter desc
        mounted.sort(key=lambda n: n.counter + n.dopamine, reverse=True)

        total_act = sum(n.counter for n in region.neurons if not n.is_dormant)
        lines.append(f"### {icon} {region.name} — {ko} (뉴런 {len(region.neurons)} | 활성도 {total_act})")

        # Group by first path segment
        groups: dict[str, list[Neuron]] = {}
        group_order: list[str] = []
        for n in mounted:
            parts = n.path.split("/")
            if not parts:
                continue
            group_key = parts[0]
            if group_key not in groups:
                group_order.append(group_key)
                groups[group_key] = []
            groups[group_key].append(n)

        # Render groups
        for group_key in group_order:
            neurons = groups[group_key]
            group_name = group_key.replace("_", " ")

            max_intensity = max((n.counter + n.dopamine) for n in neurons)
            strength = intensity_prefix(max_intensity)

            # Collect leaf names
            leaf_names: list[str] = []
            for n in neurons:
                parts = n.path.split("/")
                leaf = parts[-1].replace("_", " ")
                signals = ""
                if n.dopamine > 0:
                    signals += " +"
                if n.has_bomb:
                    signals += " BOMB"
                # Filter projects by current project context
                if project and "projects" in n.path:
                    # Only show current project's neurons
                    if project.lower() not in n.path.lower():
                        continue
                leaf_names.append(leaf + signals)

            if not leaf_names:
                continue
            elif len(leaf_names) <= 5:
                lines.append(f"{strength}{group_name}: {', '.join(leaf_names)}.")
            else:
                lines.append(f"{strength}{group_name}: {', '.join(leaf_names[:5])}.")
                for i in range(5, len(leaf_names), 5):
                    lines.append(f"{group_name}(cont): {', '.join(leaf_names[i:i+5])}.")

        lines.append("")

    # ━━━ ANCHOR: Lost in the Middle 회피 — 절대 규칙 반복 ━━━
    top_anchors: list[str] = []
    for region in result.active_regions:
        if region.name == "brainstem":
            top_n = sorted_active_neurons(region.neurons, 3)
            top_anchors = [path_to_sentence(n.path) for n in top_n]
            break
    if top_anchors:
        lines.append("### 리마인더 (절대 규칙)")
        for anchor in top_anchors:
            lines.append(f"- {anchor}")
        lines.append("")

    # ━━━ MODE SWITCH: 작업 감지 → 해당 영역 _rules.md 먼저 읽기 ━━━
    lines.append("### 작업 모드 전환 (필수)")
    lines.append("")
    lines.append("**작업 시작 전 해당 영역의 `_rules.md`를 반드시 먼저 읽는다.**")
    lines.append("")
    lines.append("| 작업 감지 | 읽을 파일 |")
    lines.append("|-----------|----------|")
    lines.append(f"| 디버깅/버그 | `{brain_root}/cortex/_rules.md` |")
    lines.append(f"| 배포/인프라 | `{brain_root}/cortex/_rules.md` |")
    lines.append(f"| 프로젝트 맥락 | `{brain_root}/sensors/_rules.md` |")
    lines.append(f"| 목표/계획 | `{brain_root}/prefrontal/_rules.md` |")
    lines.append("")

    # ━━━ BRAIN PATH ━━━
    lines.append(f"뇌 경로: `{brain_root}`")
    lines.append("")
    lines.append("<!-- MYBRAIN:END -->")
    return "\n".join(lines)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TIER 2: _index.md — Brain overview
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def emit_index(brain: Brain, result: SubsumptionResult) -> str:
    """Generate Tier 2 _index.md content."""
    lines: list[str] = []
    now = datetime.now()

    lines.append("# mybrain Brain Index")
    lines.append("")
    lines.append(f"Generated: {now.strftime('%Y-%m-%dT%H:%M:%S')} | Neurons: {result.fired_neurons}/{result.total_neurons} | Activation: {result.total_counter}")
    lines.append("")

    if result.bomb_source:
        lines.append(f"## BOMB: {result.bomb_source} — ALL HALTED")
        lines.append("")

    # TOP 10 global
    all_neurons: list[tuple[str, Neuron]] = []
    for r in result.active_regions:
        for n in r.neurons:
            if not n.is_dormant:
                all_neurons.append((r.name, n))
    all_neurons.sort(key=lambda x: x[1].counter + x[1].dopamine, reverse=True)

    lines.append("## TOP 10 뉴런")
    for idx, (region_name, n) in enumerate(all_neurons[:10], 1):
        icon = REGION_ICONS.get(region_name, "")
        lines.append(f"{idx}. {icon} **{path_to_sentence(n.path)}** ({n.counter})")
    lines.append("")

    # Per-region summary
    lines.append("## 영역별 현황")
    lines.append("")
    lines.append("| 영역 | 뉴런 | 활성화 | 상세 |")
    lines.append("|------|------|--------|------|")
    for region in brain.regions:
        icon = REGION_ICONS.get(region.name, "")
        ko = REGION_KO.get(region.name, "")
        count = sum(1 for n in region.neurons if not n.is_dormant)
        activation = sum(n.counter for n in region.neurons if not n.is_dormant)
        lines.append(f"| {icon} {region.name} — {ko} | {count} | {activation} | `{region.name}/_rules.md` |")
    lines.append("")

    return "\n".join(lines)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TIER 3: {region}/_rules.md — Per-region detail
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def emit_region_rules(region: Region) -> str:
    """Generate Tier 3 _rules.md for a single region."""
    lines: list[str] = []

    icon = REGION_ICONS.get(region.name, "")
    ko = REGION_KO.get(region.name, "")

    lines.append(f"# {icon} {region.name.upper()} — {ko}")
    lines.append("")

    active = sum(1 for n in region.neurons if not n.is_dormant)
    dormant = sum(1 for n in region.neurons if n.is_dormant)
    total_act = sum(n.counter for n in region.neurons if not n.is_dormant)
    lines.append(f"Active: {active} | Dormant: {dormant} | Activation: {total_act}")
    lines.append("")

    if region.axons:
        lines.append("## Axons")
        for axon in region.axons:
            lines.append(f"- -> {axon}")
        lines.append("")

    # Neuron tree
    lines.append("## Neurons")
    active_neurons = [n for n in region.neurons if not n.is_dormant]
    active_neurons.sort(key=lambda n: n.counter + n.dopamine, reverse=True)

    for n in active_neurons:
        signals = ""
        if n.dopamine > 0:
            signals += f" dopamine:{n.dopamine}"
        if n.has_bomb:
            signals += " BOMB"
        if n.has_memory:
            signals += " memory"
        indent = "  " * n.depth
        lines.append(f"{indent}- **{path_to_sentence(n.path)}** (counter:{n.counter}{signals})")

    lines.append("")

    if dormant > 0:
        lines.append("## Dormant")
        for n in region.neurons:
            if n.is_dormant:
                lines.append(f"- ~~{path_to_sentence(n.path)}~~ (counter:{n.counter})")
        lines.append("")

    return "\n".join(lines)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# WRITE ALL TIERS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def write_all_tiers(brain_root: str, genesis_path: str = "", project: str = "") -> None:
    """Scan brain and write all three tiers."""
    brain = scan_brain(brain_root)
    result = run_subsumption(brain)

    root = Path(brain_root)

    # Tier 1: GENESIS.md (one level up from brain/)
    if genesis_path:
        genesis = Path(genesis_path)
    else:
        genesis = root.parent / "GENESIS.md"

    bootstrap = emit_bootstrap(result, brain_root, project)
    genesis.write_text(bootstrap, encoding="utf-8")
    print(f"[EMIT] Tier 1 -> {genesis}")

    # Tier 2: brain/_index.md
    index_content = emit_index(brain, result)
    (root / "_index.md").write_text(index_content, encoding="utf-8")
    print(f"[EMIT] Tier 2 -> {root / '_index.md'}")

    # Tier 3: brain/{region}/_rules.md
    for region in brain.regions:
        rules_content = emit_region_rules(region)
        rules_path = root / region.name / "_rules.md"
        rules_path.write_text(rules_content, encoding="utf-8")
        print(f"[EMIT] Tier 3 -> {rules_path}")

    print(f"[EMIT] Complete: {result.fired_neurons}/{result.total_neurons} neurons | activation: {result.total_counter}")


def write_for_target(brain_root: str, target: str, project: str = "", output_path: str = "") -> None:
    """Emit to specific AI tool format. Port of NeuronFS writeAllTiersForTargets().

    target: cursor | claude | copilot | generic | all
    """
    brain = scan_brain(brain_root)
    result = run_subsumption(brain)
    root = Path(brain_root).resolve()
    project_root = root.parent

    content = emit_bootstrap(result, brain_root, project)

    targets = ["cursor", "claude", "copilot"] if target == "all" else [target]

    for t in targets:
        if t == "cursor":
            out = project_root / ".cursorrules"
            out.write_text(content, encoding="utf-8")
            print(f"[EMIT] {t} -> {out}")
        elif t == "claude":
            if output_path:
                out = Path(output_path).expanduser().resolve()
                out.parent.mkdir(parents=True, exist_ok=True)
            else:
                out = project_root / "CLAUDE.md"
            marker_start = "<!-- MYBRAIN:START -->"
            marker_end = "<!-- MYBRAIN:END -->"
            if out.exists():
                existing = out.read_text(encoding="utf-8")
                si = existing.find(marker_start)
                ei = existing.find(marker_end)
                if si >= 0 and ei >= 0:
                    existing = existing[:si] + content + existing[ei + len(marker_end):]
                else:
                    existing = content + "\n\n" + existing
                out.write_text(existing, encoding="utf-8")
            else:
                out.write_text(content, encoding="utf-8")
            print(f"[EMIT] {t} -> {out}")
        elif t == "copilot":
            copilot_dir = project_root / ".github"
            copilot_dir.mkdir(parents=True, exist_ok=True)
            out = copilot_dir / "copilot-instructions.md"
            out.write_text(content, encoding="utf-8")
            print(f"[EMIT] {t} -> {out}")
        elif t == "generic":
            out = project_root / "GENESIS.md"
            out.write_text(content, encoding="utf-8")
            print(f"[EMIT] {t} -> {out}")

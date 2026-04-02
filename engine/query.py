"""
Query engine — 뇌에서 뉴런 검색

경로 패턴 매칭 + 카운터 기반 정렬.
"""

from __future__ import annotations

from .scan import Brain, Neuron, scan_brain, REGION_ICONS
from .grow import stem


def query_brain(brain_root: str, pattern: str, region: str = "", limit: int = 10) -> list[tuple[str, Neuron]]:
    """
    Search neurons by pattern matching on path.
    Returns list of (region_name, neuron) sorted by intensity desc.
    """
    brain = scan_brain(brain_root)
    pattern_lower = pattern.lower().replace(" ", "_")
    tokens = {stem(t) for t in pattern_lower.split("_")} - {""}

    results: list[tuple[str, Neuron, float]] = []

    for r in brain.regions:
        if region and r.name != region:
            continue

        for n in r.neurons:
            if n.is_dormant:
                continue

            path_lower = n.path.lower()
            # Score: number of matching tokens + exact substring bonus
            score = 0.0
            path_tokens = {stem(t) for t in path_lower.replace("/", "_").split("_")} - {""}

            # Token overlap
            overlap = tokens & path_tokens
            if overlap:
                score += len(overlap) / len(tokens)

            # Exact substring match bonus
            if pattern_lower in path_lower:
                score += 2.0

            # Partial substring match
            for token in tokens:
                if token in path_lower:
                    score += 0.5

            if score > 0:
                # Weight by intensity
                weighted = score * (1 + n.intensity * 0.01)
                results.append((r.name, n, weighted))

    results.sort(key=lambda x: x[2], reverse=True)
    return [(r, n) for r, n, _ in results[:limit]]


def format_query_results(results: list[tuple[str, Neuron]]) -> str:
    """Format query results for display."""
    if not results:
        return "No results found."

    lines: list[str] = []
    for region_name, n in results:
        icon = REGION_ICONS.get(region_name, "")
        signals = ""
        if n.dopamine > 0:
            signals += f" dopamine:{n.dopamine}"
        if n.has_bomb:
            signals += " BOMB"
        lines.append(f"  {icon} [{region_name}] {n.path} (counter:{n.counter}{signals})")

    return "\n".join(lines)

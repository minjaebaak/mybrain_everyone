"""
Subsumption Architecture — Priority cascade + bomb detection

Port of NeuronFS runSubsumption() from main.go:578-613.

P0(brainstem) → P1(limbic) → P2(hippocampus) → P3(sensors) → P4(cortex) → P5(ego) → P6(prefrontal)

낮은 P가 높은 P를 항상 우선.
bomb이 발견되면 해당 영역 이후 전체 차단.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from .scan import Brain, Region


@dataclass
class SubsumptionResult:
    """Result of subsumption cascade."""
    active_regions: list[Region] = field(default_factory=list)
    blocked_regions: list[str] = field(default_factory=list)
    bomb_source: str = ""
    adrenaline_active: bool = False  # 긴급 모드 — ego/prefrontal 억제
    fired_neurons: int = 0
    total_neurons: int = 0
    total_counter: int = 0


def run_subsumption(brain: Brain) -> SubsumptionResult:
    """
    Execute subsumption cascade on the brain.
    Port of NeuronFS runSubsumption().
    """
    result = SubsumptionResult()
    blocked = False

    for region in brain.regions:
        active_neurons = 0
        for n in region.neurons:
            if not n.is_dormant:
                active_neurons += 1
                result.total_counter += n.counter
        result.total_neurons += active_neurons

        if blocked:
            result.blocked_regions.append(region.name)
            continue

        if region.has_bomb:
            result.bomb_source = region.name
            result.blocked_regions.append(f"{region.name} [BOMB]")
            blocked = True
            continue

        # Adrenaline: limbic에 adrenaline 뉴런이 있으면 ego/prefrontal 억제
        if region.name == "limbic":
            for n in region.neurons:
                if "adrenaline" in n.name and not n.is_dormant:
                    result.adrenaline_active = True

        # Adrenaline 활성 시 ego/prefrontal 차단 (긴급 모드)
        if result.adrenaline_active and region.name in ("ego", "prefrontal"):
            result.blocked_regions.append(f"{region.name} [ADRENALINE]")
            continue

        result.active_regions.append(region)
        result.fired_neurons += active_neurons

    return result

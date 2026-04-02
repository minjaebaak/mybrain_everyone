"""
Brain Initializer — minjaebaak의 뇌 초기화

NeuronFS init.go의 initBrain()을 참고하되,
minjaebaak의 실제 교훈/규칙/프로젝트를 기반으로 뉴런을 생성한다.

각 뉴런 = 폴더 + N.neuron 카운터 파일 (빈 파일)
"""

from pathlib import Path


def neuron(root: Path, path: str, counter: int, *signals: str) -> None:
    """Create a neuron: folder + N.neuron + optional signal files."""
    dir_path = root / path
    dir_path.mkdir(parents=True, exist_ok=True)
    (dir_path / f"{counter}.neuron").touch()
    for sig in signals:
        (dir_path / f"{sig}.neuron").touch()


def axon(root: Path, path: str, target: str) -> None:
    """Create an axon crosslink file."""
    axon_path = root / path
    axon_path.parent.mkdir(parents=True, exist_ok=True)
    axon_path.write_text(f"TARGET: {target}", encoding="utf-8")


def init_brain(root: str) -> None:
    """Initialize minjaebaak's brain with seed neurons."""
    brain = Path(root)

    print("=== mybrain_minjaebaak Brain Init ===")

    # ━━━ BRAINSTEM (P0) — 절대 규칙 ━━━
    print("[1/7] brainstem")

    # 한자 마이크로옵코드: 禁(금지) 必(필수) 推(추천) 警(경고)
    neuron(brain, "brainstem/禁토론_실행우선", 99)
    neuron(brain, "brainstem/禁같은실수_반복", 99)
    neuron(brain, "brainstem/禁검증없이_전달", 99)
    neuron(brain, "brainstem/必코드문서_한커밋", 50)
    neuron(brain, "brainstem/警규칙존재_준수아님", 50)
    neuron(brain, "brainstem/禁타임존_누락", 40)
    neuron(brain, "brainstem/禁범위혼동", 30)
    neuron(brain, "brainstem/必에이전트결과_검증", 30)
    neuron(brain, "brainstem/必모호발언_확인", 30)
    neuron(brain, "brainstem/必한국어_사고응답", 30)

    # ━━━ LIMBIC (P1) — 감정 필터 ━━━
    print("[2/7] limbic")

    neuron(brain, "limbic/detect_frustration", 1)           # "왜 또" → 검증 강화
    neuron(brain, "limbic/detect_urgency", 1)               # "급해" → 핵심만 실행
    neuron(brain, "limbic/detect_praise", 1, "dopamine1")   # "좋아" → 도파민
    neuron(brain, "limbic/detect_disappointment", 1)        # "이게 뭐야" → 재검토
    neuron(brain, "limbic/strip_emotion_forward_goal", 1)   # 감정 제거 후 목표 전진
    neuron(brain, "limbic/repeated_failure_to_bomb", 1)     # 반복 실패 → bomb

    # ━━━ HIPPOCAMPUS (P2) — 기록/기억 ━━━
    print("[3/7] hippocampus")

    neuron(brain, "hippocampus/session_log", 1, "memory1")
    neuron(brain, "hippocampus/error_patterns", 1, "memory1")
    neuron(brain, "hippocampus/bomb_history", 1, "memory1")
    neuron(brain, "hippocampus/dopamine_log", 1, "memory1")
    neuron(brain, "hippocampus/cross_project_patterns", 1, "memory1")  # 프로젝트 간 패턴

    # ━━━ SENSORS (P3) — 환경 제약 + 프로젝트 지식 ━━━
    print("[4/7] sensors")

    # environment
    neuron(brain, "sensors/environment/os_macos_darwin", 20)
    neuron(brain, "sensors/environment/python_314", 20)
    neuron(brain, "sensors/environment/shell_zsh", 20)
    neuron(brain, "sensors/environment/editor_claude_code", 20)

    # projects — 프로젝트별 핵심 지식
    neuron(brain, "sensors/projects/solutions/deep_scan_platform", 10)
    neuron(brain, "sensors/projects/solutions/nextjs_fastapi_stack", 10)
    neuron(brain, "sensors/projects/fight/combat_game", 5)
    neuron(brain, "sensors/projects/chaeun/nextjs_trpc_prisma", 5)
    neuron(brain, "sensors/projects/drphishing/security_app", 5)
    neuron(brain, "sensors/projects/autoclaude/multi_agent_system", 10)
    neuron(brain, "sensors/projects/aegis_protocol/security_framework", 10)

    # ━━━ CORTEX (P4) — 지식/기술 ━━━
    print("[5/7] cortex")

    # debugging — 교훈에서 추출
    neuron(brain, "cortex/debugging/timezone_isoformat_forbidden", 40)    # SM v2.7
    neuron(brain, "cortex/debugging/cross_layer_sweep_6layers", 30)       # SM v3.8
    neuron(brain, "cortex/debugging/user_journey_consistency", 20)        # SM v3.7
    neuron(brain, "cortex/debugging/single_api_correct_not_system", 20)   # SM v3.7

    # methodology
    neuron(brain, "cortex/methodology/doc_sync_code_and_docs_together", 30)  # SM v2.6
    neuron(brain, "cortex/methodology/phase0_forced_entry", 30)              # SM v2.8
    neuron(brain, "cortex/methodology/ralph_loop_signpost_on_fail", 20)      # SM v2.1
    neuron(brain, "cortex/methodology/aegis_7layer_verification", 20)        # SM v2.0

    # typescript
    neuron(brain, "cortex/typescript/json_import_type_narrowing", 10)        # NV 교훈2
    neuron(brain, "cortex/typescript/reactflow_v12_index_signature", 10)     # NV 교훈1

    # architecture
    neuron(brain, "cortex/architecture/fe_be_model_gap_middle_layer", 15)    # NV 교훈3
    neuron(brain, "cortex/architecture/static_fallback_for_dev", 10)         # NV 교훈4

    # deployment
    neuron(brain, "cortex/deployment/auth_trust_host_behind_proxy", 10)      # FM 교훈
    neuron(brain, "cortex/deployment/windows_wmic_over_start_process", 10)   # FM 교훈

    # python
    neuron(brain, "cortex/python/utc_to_local_conversion", 20)
    neuron(brain, "cortex/python/fastapi_pattern", 10)

    # ━━━ EGO (P5) — 성향/톤 ━━━
    print("[6/7] ego")

    neuron(brain, "ego/korean_native", 30)
    neuron(brain, "ego/concise_execution_first", 30)
    neuron(brain, "ego/results_before_explanation", 20)
    neuron(brain, "ego/data_driven_claims", 15)
    neuron(brain, "ego/structured_systematic", 15)
    neuron(brain, "ego/manual_careful_thorough", 10)  # 사용자 지시: 자동화 금지, 꼼꼼하게

    # ━━━ PREFRONTAL (P6) — 목표/계획 ━━━
    print("[7/7] prefrontal")

    neuron(brain, "prefrontal/mybrain_construction", 50)              # 현재 작업
    neuron(brain, "prefrontal/projects/solutions_deep_scan", 20)
    neuron(brain, "prefrontal/projects/fight_game", 10)
    neuron(brain, "prefrontal/projects/chaeun_community", 10)
    neuron(brain, "prefrontal/projects/autoclaude_agents", 15)

    # ━━━ AXON CROSSLINKS — 영역 간 연결 ━━━
    print("[AXON] layered network")

    # Subsumption cascade (양방향)
    axon(brain, "brainstem/cascade_to_limbic.axon", "limbic")
    axon(brain, "limbic/cascade_from_brainstem.axon", "brainstem")
    axon(brain, "limbic/cascade_to_hippocampus.axon", "hippocampus")
    axon(brain, "hippocampus/cascade_from_limbic.axon", "limbic")
    axon(brain, "hippocampus/cascade_to_sensors.axon", "sensors")
    axon(brain, "sensors/cascade_from_hippocampus.axon", "hippocampus")
    axon(brain, "sensors/cascade_to_cortex.axon", "cortex")
    axon(brain, "cortex/cascade_from_sensors.axon", "sensors")
    axon(brain, "cortex/cascade_to_ego.axon", "ego")
    axon(brain, "ego/cascade_from_cortex.axon", "cortex")
    axon(brain, "ego/cascade_to_prefrontal.axon", "prefrontal")
    axon(brain, "prefrontal/cascade_from_ego.axon", "ego")

    # Small-world shortcuts
    axon(brain, "prefrontal/shortcut_to_cortex.axon", "cortex")
    axon(brain, "cortex/shortcut_to_hippocampus.axon", "hippocampus")
    axon(brain, "limbic/shortcut_to_cortex.axon", "cortex")
    axon(brain, "sensors/shortcut_to_brainstem.axon", "brainstem")

    # Cross-project synapses (sensors ↔ cortex)
    axon(brain, "sensors/projects/solutions/link_to_debugging.axon", "cortex")
    axon(brain, "cortex/debugging/link_to_solutions.axon", "sensors")

    # _inbox 초기화
    inbox_dir = brain / "_inbox"
    inbox_dir.mkdir(parents=True, exist_ok=True)
    corrections_file = inbox_dir / "corrections.jsonl"
    if not corrections_file.exists():
        corrections_file.touch()

    # 통계
    neuron_count = 0
    for p in brain.rglob("*.neuron"):
        neuron_count += 1

    print()
    print("=== COMPLETE ===")
    print(f"  Root: {root}")
    print(f"  Trace files: {neuron_count}")


if __name__ == "__main__":
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else "brain"
    init_brain(root)

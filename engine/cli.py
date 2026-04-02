"""
mybrain CLI — NeuronFS-based cognitive engine

Usage:
  python3 -m engine.cli scan <brain_path>
  python3 -m engine.cli emit <brain_path> [--project NAME] [--target TARGET] [--output PATH]
  python3 -m engine.cli watch <brain_path> [--interval N] [--project NAME] [--output PATH]
  python3 -m engine.cli grow <brain_path> <neuron_path>
  python3 -m engine.cli fire <brain_path> <neuron_path>
  python3 -m engine.cli signal <brain_path> <type> <neuron_path>
  python3 -m engine.cli decay <brain_path> [days]
  python3 -m engine.cli query <brain_path> <pattern>
  python3 -m engine.cli dedup <brain_path> [--execute]
  python3 -m engine.cli inbox <brain_path>
  python3 -m engine.cli status <brain_path>
  python3 -m engine.cli init <brain_path>
"""

from __future__ import annotations

import sys


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)

    command = args[0]

    if command == "init":
        brain_path = args[1] if len(args) > 1 else "brain"
        from .init_brain import init_brain
        init_brain(brain_path)

    elif command == "scan":
        brain_path = args[1] if len(args) > 1 else "brain"
        from .scan import scan_brain, REGION_ICONS, REGION_KO
        from .subsumption import run_subsumption
        brain = scan_brain(brain_path)
        result = run_subsumption(brain)

        print("=== mybrain Diagnostics ===")
        print(f"  Brain: {brain.root}")
        print(f"  Axiom: Folder=Neuron | File=Trace | Path=Sentence")
        print()

        for region in brain.regions:
            icon = REGION_ICONS.get(region.name, "")
            ko = REGION_KO.get(region.name, "")
            bomb = " BOMB" if region.has_bomb else ""
            total_counter = sum(n.counter for n in region.neurons if not n.is_dormant)
            print(f"  {icon} {region.name:13s} {ko} | neurons: {len(region.neurons):3d} | activation: {total_counter:5d} | axons: {len(region.axons)}{bomb}")

        print()
        if result.bomb_source:
            print(f"  BOMB: {result.bomb_source}")
        print(f"  Active: {', '.join(r.name for r in result.active_regions)}")
        if result.blocked_regions:
            print(f"  Blocked: {', '.join(result.blocked_regions)}")
        print(f"  Total: {result.fired_neurons}/{result.total_neurons} neurons | Activation: {result.total_counter}")
        print(f"  Status: {'CIRCUIT BREAKER ACTIVE' if result.bomb_source else 'NOMINAL'}")

    elif command == "emit":
        brain_path = args[1] if len(args) > 1 else "brain"
        project = ""
        target = ""
        output_path = ""
        for i, a in enumerate(args):
            if a == "--project" and i + 1 < len(args):
                project = args[i + 1]
            if a == "--target" and i + 1 < len(args):
                target = args[i + 1]
            if a == "--output" and i + 1 < len(args):
                output_path = args[i + 1]
        if target:
            from .emit import write_for_target
            write_for_target(brain_path, target, project=project, output_path=output_path)
        else:
            from .emit import write_all_tiers
            write_all_tiers(brain_path, project=project)

    elif command == "grow":
        if len(args) < 3:
            print("Usage: brain grow <brain_path> <neuron_path>")
            sys.exit(1)
        brain_path, neuron_path = args[1], args[2]
        from .grow import grow_neuron
        from .episode import log_episode
        result = grow_neuron(brain_path, neuron_path)
        if result:
            log_episode(brain_path, "GROW", neuron_path)

    elif command == "fire":
        if len(args) < 3:
            print("Usage: brain fire <brain_path> <neuron_path>")
            sys.exit(1)
        brain_path, neuron_path = args[1], args[2]
        from .fire import fire_neuron
        from .episode import log_episode
        new_counter = fire_neuron(brain_path, neuron_path)
        log_episode(brain_path, "FIRE", f"{neuron_path} -> {new_counter}")

    elif command == "signal":
        if len(args) < 4:
            print("Usage: brain signal <brain_path> <type> <neuron_path>")
            sys.exit(1)
        brain_path, sig_type, neuron_path = args[1], args[2], args[3]
        from .signal import signal_neuron
        from .episode import log_episode
        if signal_neuron(brain_path, neuron_path, sig_type):
            log_episode(brain_path, f"SIGNAL:{sig_type}", neuron_path)

    elif command == "rollback":
        if len(args) < 3:
            print("Usage: brain rollback <brain_path> <neuron_path>")
            sys.exit(1)
        brain_path, neuron_path = args[1], args[2]
        from .rollback import rollback_neuron
        from .episode import log_episode
        new_counter = rollback_neuron(brain_path, neuron_path)
        if new_counter > 0:
            log_episode(brain_path, "ROLLBACK", f"{neuron_path} -> {new_counter}")

    elif command == "decay":
        brain_path = args[1] if len(args) > 1 else "brain"
        days = int(args[2]) if len(args) > 2 else 30
        from .decay import run_decay
        run_decay(brain_path, days)

    elif command == "snapshot":
        brain_path = args[1] if len(args) > 1 else "brain"
        from .snapshot import git_snapshot
        git_snapshot(brain_path)

    elif command == "query":
        if len(args) < 3:
            print("Usage: brain query <brain_path> <pattern>")
            sys.exit(1)
        brain_path = args[1]
        pattern = " ".join(args[2:])
        from .query import query_brain, format_query_results
        results = query_brain(brain_path, pattern)
        print(f"=== Query: '{pattern}' ===")
        print(format_query_results(results))

    elif command == "dedup":
        brain_path = args[1] if len(args) > 1 else "brain"
        execute = "--execute" in args
        from .dedup import run_dedup
        run_dedup(brain_path, dry_run=not execute)

    elif command == "inbox":
        brain_path = args[1] if len(args) > 1 else "brain"
        from .inbox import process_inbox
        process_inbox(brain_path)

    elif command == "harness":
        brain_path = args[1] if len(args) > 1 else "brain"
        from .harness import run_harness, print_harness
        results = run_harness(brain_path)
        print_harness(results)

    elif command == "apoptosis":
        brain_path = args[1] if len(args) > 1 else "brain"
        execute = "--execute" in args
        from .apoptosis import run_apoptosis
        run_apoptosis(brain_path, execute=execute)

    elif command == "stats":
        brain_path = args[1] if len(args) > 1 else "brain"
        from .stats import run_stats
        run_stats(brain_path)

    elif command == "vacuum":
        brain_path = args[1] if len(args) > 1 else "brain"
        execute = "--execute" in args
        from .stats import run_vacuum
        run_vacuum(brain_path, execute=execute)

    elif command == "goal":
        if len(args) < 4:
            print("Usage: brain goal <brain_path> <neuron_path> <goal_text>")
            sys.exit(1)
        brain_path, neuron_path = args[1], args[2]
        goal_text = " ".join(args[3:])
        from .goal import set_goal
        set_goal(brain_path, neuron_path, goal_text)

    elif command == "geofence":
        if len(args) < 4:
            print("Usage: brain geofence <brain_path> <neuron_path> <constraint>")
            sys.exit(1)
        brain_path, neuron_path = args[1], args[2]
        geofence_text = " ".join(args[3:])
        from .goal import set_geofence
        set_geofence(brain_path, neuron_path, geofence_text)

    elif command == "json":
        brain_path = args[1] if len(args) > 1 else "brain"
        from .state_json import write_brain_json
        write_brain_json(brain_path)

    elif command == "dashboard":
        brain_path = args[1] if len(args) > 1 else "brain"
        port = 9090
        for i, a in enumerate(args):
            if a == "--port" and i + 1 < len(args):
                port = int(args[i + 1])
        from .dashboard import start_dashboard
        start_dashboard(brain_path, port)

    elif command == "status":
        brain_path = args[1] if len(args) > 1 else "brain"
        from .scan import scan_brain
        from .subsumption import run_subsumption
        from .episode import collect_episodes
        brain = scan_brain(brain_path)
        result = run_subsumption(brain)
        episodes = collect_episodes(brain_path, limit=5)

        print("=== mybrain Status ===")
        print(f"  Neurons: {result.total_neurons}")
        print(f"  Fired: {result.fired_neurons}")
        print(f"  Activation: {result.total_counter}")
        print(f"  Bomb: {result.bomb_source or 'none'}")
        print(f"  Adrenaline: {'ACTIVE' if result.adrenaline_active else 'off'}")
        print(f"  Regions: {len(brain.regions)}")
        if result.blocked_regions:
            print(f"  Blocked: {', '.join(result.blocked_regions)}")
        if episodes:
            print(f"  Recent episodes ({len(episodes)}):")
            for ep in episodes[-5:]:
                print(f"    {ep}")

    elif command == "watch":
        brain_path = args[1] if len(args) > 1 else "brain"
        interval = 2
        project = ""
        claude_output = ""
        for i, a in enumerate(args):
            if a == "--interval" and i + 1 < len(args):
                interval = int(args[i + 1])
            if a == "--project" and i + 1 < len(args):
                project = args[i + 1]
            if a == "--output" and i + 1 < len(args):
                claude_output = args[i + 1]
        from .watch import watch_brain
        watch_brain(brain_path, interval=interval, project=project, claude_output=claude_output)

    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()

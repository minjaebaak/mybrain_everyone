# mybrain — NeuronFS Cognitive Engine for AI Agents

> **Folder = Neuron | File = Trace | Path = Sentence**

A filesystem-based brain that forces AI agents to learn from corrections and follow rules.

## The Problem

- You write rules for your AI agent. It ignores them.
- You add more rules. It ignores those too.
- You set up harnesses and hooks. Now you're maintaining the harness instead of coding.

## How mybrain Solves It

```
1. Corrections become neurons (folders)
   - You say "no, not like that" -> neuron counter increases
   - Counter >= 3  -> rule promoted to RECOMMENDED
   - Counter >= 5  -> REQUIRED
   - Counter >= 10 -> FORBIDDEN (highest priority)

2. Neurons compile into your AI's config
   - emit --target claude  -> CLAUDE.md (Claude Code)
   - emit --target cursor  -> .cursorrules (Cursor)
   - emit --target copilot -> .github/copilot-instructions.md

3. Hooks detect corrections automatically
   - "No", "wrong", "not like that" -> neuron fires
   - Same mistake 3 times -> circuit breaker (bomb)
   - "Good", "perfect" -> dopamine reward
```

## Quick Start

```bash
git clone https://github.com/minjaebaak/mybrain_everyone.git
cd mybrain_everyone

# Initialize brain (already done, but you can reset)
python3 -m engine.cli init brain

# Check status
python3 -m engine.cli status brain

# Add a new rule
python3 -m engine.cli grow brain cortex/debugging/always_check_types

# Fire a rule (increase counter)
python3 -m engine.cli fire brain cortex/debugging/always_check_types

# Emit rules to your AI tool
python3 -m engine.cli emit brain --target claude --output ~/.claude/CLAUDE.md

# Watch for changes (auto re-emit)
python3 -m engine.cli watch brain --output ~/.claude/CLAUDE.md

# Launch 3D dashboard
python3 -m engine.cli dashboard brain --port 9090
```

## Claude Code Integration

Add to `~/.claude/settings.json`:

```json
{
  "hooks": {
    "SessionStart": [{
      "hooks": [{
        "type": "command",
        "command": "/path/to/mybrain_everyone/hooks/brain-session-start.sh",
        "async": false
      }]
    }],
    "UserPromptSubmit": [{
      "matcher": "*",
      "hooks": [{
        "type": "command",
        "command": "/path/to/mybrain_everyone/hooks/brain-correction-detect.sh"
      }]
    }],
    "Stop": [{
      "hooks": [{
        "type": "command",
        "command": "/path/to/mybrain_everyone/hooks/brain-stop.sh"
      }]
    }]
  }
}
```

## Architecture

### 3-Tier Emit

```
brain/                          <- Neuron folder tree
  brainstem/ (P0)               <- Highest priority rules
  limbic/ (P1)                  <- Emotion filters
  hippocampus/ (P2)             <- Memory/logging
  sensors/ (P3)                 <- Environment constraints
  cortex/ (P4)                  <- Knowledge/skills
  ego/ (P5)                     <- Tone/personality
  prefrontal/ (P6)              <- Goals/plans

    | emit

Tier 1: GENESIS.md              <- Bootstrap (~500 tokens)
Tier 2: brain/_index.md         <- Full overview
Tier 3: brain/{region}/_rules.md <- Per-region detail
```

### Subsumption Cascade

Lower priority (P0) always overrides higher (P6). Bomb halts everything.

### Neuron Files

| File | Meaning |
|------|---------|
| `N.neuron` | Counter (correction count) |
| `dopamineN.neuron` | Reward counter |
| `N.contra` | Inhibition |
| `bomb.neuron` | Circuit breaker |
| `*.dormant` | Sleeping neuron |

## CLI Reference

```
python3 -m engine.cli status <brain>
python3 -m engine.cli emit <brain> [--target claude|cursor|copilot] [--output PATH]
python3 -m engine.cli grow <brain> <path>
python3 -m engine.cli fire <brain> <path>
python3 -m engine.cli signal <brain> dopamine|bomb <path>
python3 -m engine.cli watch <brain> [--interval N] [--output PATH]
python3 -m engine.cli dashboard <brain> [--port 9090]
python3 -m engine.cli query <brain> <pattern>
python3 -m engine.cli decay <brain> [days]
```

## License

MIT

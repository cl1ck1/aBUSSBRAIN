# 🧠 aBUSSBRAIN — Second Brain System for AI Agents

A multi-layer knowledge system that gives AI agents persistent, structured, and connected memory. Built for [OpenClaw](https://github.com/openclaw/openclaw) agents, works with any AI that reads markdown.

## Architecture (5 Layers)

```
┌─────────────────────────────────────────────────┐
│  L0: AGENT MEMORY (fast, ephemeral)            │
│  memory/*.md — daily notes, rollup, context     │
├─────────────────────────────────────────────────┤
│  L1: OBSIDIAN VAULT (structured, wikilinked)    │
│  obsidian-vault/ — projects, areas, concepts    │
├─────────────────────────────────────────────────┤
│  L2: NOCODB (relational, queryable, dashboard)  │
│  7 core tables, API-first, Mission Control UI   │
├─────────────────────────────────────────────────┤
│  L3: NOTION (visual, shareable)                 │
│  Sync from Obsidian, never write directly       │
├─────────────────────────────────────────────────┤
│  GIT: GITHUB (versioned, backed up, deployed)   │
│  Full workspace backup, auto-deploy triggers    │
└─────────────────────────────────────────────────┘
```

**Flow direction:** L0 → L1 → L2 → L3 (always downstream). Git captures everything.

## Intelligent Automations

| Script | What it does |
|--------|-------------|
| `auto_wikilink.py` | Detects plain-text mentions of note titles → adds `[[wikilinks]]` bidirectionally |
| `dedup_engine.py` | Finds exact/near duplicates, orphan notes, stale daily files |
| `smart_context_compiler.py` | Extracts decisions, lessons, pending items from daily notes automatically |
| `cross_layer_check.py` | Verifies consistency between Obsidian ↔ NocoDB ↔ Memory layers |
| `second_brain_sync.py` | Full pipeline: brain sync → Notion sync → Git backup (`--full` or `--quick`) |

## Quick Start

### 1. Install as an OpenClaw Skill

```bash
# Copy to your workspace skills directory
cp -r aBUSSBRAIN/ ~/.openclaw/workspace/skills/aBUSSBRAIN/
```

### 2. Configure Environment

```bash
# Required in .env
NOCODB_URL=http://localhost:8080
NOCODB_API_TOKEN=your-token-here
NOTION_API_KEY=your-notion-token
GITHUB_TOKEN=your-github-token
```

### 3. Run Automations

```bash
# Auto-add wikilinks to Obsidian vault
python3 scripts/auto_wikilink.py            # Apply
python3 scripts/auto_wikilink.py --dry-run  # Preview only

# Find duplicates and orphans
python3 scripts/dedup_engine.py --scan      # Report only
python3 scripts/dedup_engine.py --fix       # Auto-fix

# Compile context from memory files
python3 scripts/smart_context_compiler.py --today   # Today only
python3 scripts/smart_context_compiler.py --week    # Last 7 days

# Full sync pipeline
python3 scripts/second_brain_sync.py --full   # All flows
python3 scripts/second_brain_sync.py --quick  # Skip Notion + NocoDB

# Cross-layer consistency check
python3 scripts/cross_layer_check.py
```

## Where Things Live

| Type | Path | Layer |
|------|------|-------|
| Daily notes | `memory/YYYY-MM-DD.md` | L0 |
| Decisions | `memory/context/decisions.md` | L0 |
| Lessons | `memory/context/lessons.md` | L0 |
| Pending items | `memory/pending.md` | L0 |
| Project deep-dive | `memory/projects/*.md` | L0 |
| Obsidian project notes | `obsidian-vault/Projects/*.md` | L1 |
| Obsidian concepts | `obsidian-vault/Concepts/*.md` | L1 |
| Obsidian areas | `obsidian-vault/Areas/*.md` | L1 |
| Project records | NocoDB `Projects` table | L2 |
| Feature records | NocoDB `Features` table | L2 |
| Goal records | NocoDB `Goals` table | L2 |
| Visual read view | Notion page | L3 |
| Everything | GitHub repo | Git |

## Protocols

### CAPTURE (new info arrives)
1. Write to `memory/YYYY-MM-DD.md` (L0) — raw capture
2. Update relevant project/concept note in Obsidian (L1)
3. Update NocoDB record if applicable (L2)
4. Git captures on next backup cycle

### RETRIEVE (need context)
1. `memory_search` — indexes all `memory/*.md`
2. Read Obsidian vault files directly
3. Query NocoDB via API
4. Check git history (`git log --all --oneline --grep="X"`)

### CONNECT (link related items)
1. Add `[[wikilink]]` in Obsidian (bidirectional)
2. Ensure both records share a project/category in NocoDB
3. Run `auto_wikilink.py` to detect missed connections

## Directory Structure

```
aBUSSBRAIN/
├── SKILL.md                              ← Agent instructions (loaded on trigger)
├── README.md                             ← This file
├── references/
│   ├── nocodb-schema.md                  ← Table schemas, field definitions, API patterns
│   ├── vault-structure.md                ← Complete Obsidian vault map + note templates
│   └── sync-flows.md                     ← Pipeline docs, cron schedules, failure handling
├── scripts/
│   ├── auto_wikilink.py                  ← Automatic wikilink detection and insertion
│   ├── dedup_engine.py                   ← Duplicate/orphan/stale detection
│   ├── smart_context_compiler.py         ← Structured context extraction from daily notes
│   ├── cross_layer_check.py              ← Cross-layer consistency verification
│   └── second_brain_sync.py              ← Full sync pipeline orchestrator
└── assets/                               ← Templates and resources
```

## Cron Schedule (Recommended)

| Job | Schedule | What |
|-----|----------|------|
| Brain compilation | Hourly (business hours) | L0→L1 sync |
| Notion sync | Every 6h | L1→L3 sync |
| Git backup | 4x/day | Full workspace backup |
| Intelligence | Daily 02:00 UTC | Wikilink + dedup + compile |

## Use Cases

- **AI Agent Memory:** Give any OpenClaw agent persistent knowledge across sessions
- **Personal Knowledge Management:** Obsidian-first with automated Notion sync
- **Project Dashboard:** NocoDB as relational layer with Mission Control UI
- **Team Knowledge Base:** Notion as shareable visual layer, Obsidian as source of truth

## Built By

**ClickClaw Operations** — [Manuelson](https://github.com/cl1ck1) + [BUSS](https://github.com/cl1ck1/openclaw-backup)

## License

MIT — use it, fork it, improve it.

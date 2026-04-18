---
name: aBUSSBRAIN
description: >
  A multi-layer Second Brain system for AI agents — capture, connect, retrieve, and sync knowledge across Obsidian, NocoDB, Notion, and GitHub with intelligent automations. 5-layer architecture (Agent Memory → Obsidian → NocoDB → Notion → Git) with auto-wikilink detection, deduplication engine, smart context compilation, cross-layer consistency checks, and full sync pipeline. Use when: managing a second brain / knowledge graph for an AI agent, syncing notes between Obsidian and Notion, querying structured project data from NocoDB, creating daily notes, adding wikilinks automatically, finding duplicate/orphan notes, compiling context from memory files, running brain sync, or any question about "where does X live" or "how do I find Y". Also triggers on: "segundo cérebro", "brain sync", "vault", "salva isso", "lembra de", "conecta X com Y", "second brain", "knowledge system", "obsidian sync", "nocodb api".
---

# Second Brain — ClickClaw

Multi-layer knowledge system for BUSS (OpenClaw agent) and Manuelson. Every piece of context has ONE canonical home. No duplicates. No orphans.

## Architecture (4 Layers + Git)

```
┌─────────────────────────────────────────────────┐
│  L0: AGENT MEMORY (fast, ephemeral)            │
│  memory/*.md — daily notes, rollup, context     │
│  → indexed by openclaw memory_search            │
├─────────────────────────────────────────────────┤
│  L1: OBSIDIAN VAULT (structured, wikilinked)    │
│  obsidian-vault/ — projects, areas, concepts    │
│  → human-readable, bidirectional links          │
├─────────────────────────────────────────────────┤
│  L2: NOCODB (relational, queryable, dashboard)  │
│  localhost:8080 — 7 core tables, API-first      │
│  → Mission Control UI source of truth           │
├─────────────────────────────────────────────────┤
│  L3: NOTION (visual, shareable)                 │
│  "🧠 Segundo Cérebro" page — read view          │
│  → sync from Obsidian, never write directly     │
├─────────────────────────────────────────────────┤
│  GIT: GITHUB (versioned, backed up, deployed)   │
│  cl1ck1/openclaw-backup — full workspace        │
│  → auto-deploy triggers Vercel Mission Control  │
│  → git history = timeline of all changes        │
└─────────────────────────────────────────────────┘
```

**Flow direction:** L0 → L1 → L2 → L3 (always downstream). Git captures everything.

## Where Things Live (Canonical Locations)

| Type | Path | Layer | Searchable via |
|------|------|-------|----------------|
| Daily notes | `memory/YYYY-MM-DD.md` | L0 | memory_search |
| Decisions | `memory/context/decisions.md` | L0 | memory_search |
| Lessons | `memory/context/lessons.md` | L0 | memory_search |
| Pending items | `memory/pending.md` | L0 | memory_search |
| People | `memory/context/people.md` | L0 | memory_search |
| Project deep-dive | `memory/projects/*.md` | L0 | memory_search |
| Agent diary | `memory/diary.md` | L0 | memory_search |
| Obsidian project notes | `obsidian-vault/Projects/*.md` | L1 | wikilinks, read |
| Obsidian concepts | `obsidian-vault/Concepts/*.md` | L1 | wikilinks, read |
| Obsidian areas | `obsidian-vault/Areas/*.md` | L1 | wikilinks, read |
| Obsidian daily | `obsidian-vault/Daily Notes/*.md` | L1 | wikilinks, read |
| Obsidian people | `obsidian-vault/People/*.md` | L1 | wikilinks, read |
| Obsidian system | `obsidian-vault/System/*.md` | L1 | wikilinks, read |
| Project records | NocoDB `Projects` table | L2 | API, Mission Control |
| Feature records | NocoDB `Features` table | L2 | API |
| Goal records | NocoDB `Goals` table | L2 | API |
| Task records | NocoDB `Tasks` table | L2 | API |
| Ads intel | NocoDB `AdsIntel` table | L2 | API |
| Changelog | NocoDB `Changelog` table | L2 | API |
| Viral videos | NocoDB `ViralVideos` table | L2 | API |
| Everything | `cl1ck1/openclaw-backup` | Git | git log, git diff |
| Visual read view | Notion page | L3 | Notion UI |

## NocoDB Table IDs

```
Projects:    mk2elf2d6gv6nwx
Features:    mjd0pzfk5p93xtj
Goals:       mloe0isws903rom
AdsIntel:    mtjdjrowgerzf9c
ViralVideos: mhgu2mpwtted874
Changelog:   mxogp4qq1apiz9w
Tasks:       mn553uwvb12cszw
Base ID:     pu5p6vhbkhr23ge
```

API call pattern:
```bash
# Read
curl -s "${NOCODB_URL}/api/v2/tables/${TABLE_ID}/records?limit=100" -H "xc-token: ${NOCODB_API_TOKEN}"

# Write
curl -s -X POST "${NOCODB_URL}/api/v2/tables/${TABLE_ID}/records" \
  -H "xc-token: ${NOCODB_API_TOKEN}" -H "Content-Type: application/json" \
  -d '{"Field":"value"}'

# Update
curl -s -X PATCH "${NOCODB_URL}/api/v2/tables/${TABLE_ID}/records" \
  -H "xc-token: ${NOCODB_API_TOKEN}" -H "Content-Type: application/json" \
  -d '{"Id":123,"Field":"new value"}'
```

## Protocols

### 1. CAPTURE (when user says "salva isso" or new info arrives)

**Rule: Write to the LOWEST layer first, then sync up.**

1. Write to `memory/YYYY-MM-DD.md` (L0) — raw capture
2. If it's a project update → also write to `memory/projects/{name}.md`
3. If it's a decision → append to `memory/context/decisions.md`
4. If it's a lesson → append to `memory/context/lessons.md`
5. If it's a pending item → append to `memory/pending.md`
6. Create/update Obsidian note (L1) with wikilinks
7. Update NocoDB record if applicable (L2)
8. Git commit on next backup cycle (auto)

### 2. RETRIEVE (when user asks "lembra de X" or you need context)

**Search order — fastest to slowest:**

1. `memory_search` — indexes all `memory/*.md` (L0)
2. Read Obsidian vault files directly (L1) — use `read` tool
3. Query NocoDB via API (L2) — use `exec` + curl
4. Check git history (Git) — `git log --all --oneline --grep="X"`
5. **NEVER** consult MemPalace KG — it's disabled (causes GLM-5.1 loops)

### 3. CONNECT (when user says "conecta X com Y")

1. In Obsidian: add `[[wikilink]]` from note X to note Y (bidirectional)
2. In NocoDB: ensure both records exist and share a project/category
3. Log the connection in `memory/YYYY-MM-DD.md`

### 4. BRAIN SYNC (runs via cron — brain-compilation)

Automated via `sync:brain-compilation` cron. Manual trigger:
```bash
# 1. Compile daily memory → Obsidian
python3 scripts/brain_sync.py

# 2. Sync Obsidian → Notion
python3 scripts/sync_vault_to_notion.py

# 3. Git backup
bash scripts/backup_to_github.sh
```

### 5. DAILY NOTE CREATION

Create at start of each day or on first interaction:
- `memory/YYYY-MM-DD.md` (L0 — raw log)
- `obsidian-vault/Daily Notes/YYYY-MM-DD.md` (L1 — structured)

### 6. OBSIDIAN VAULT CONVENTIONS

- **Projects/** — one note per project, status at top, wikilink to related concepts
- **Concepts/** — domain knowledge (Copywriting, Meta Ads, etc.)
- **Areas/** — ongoing responsibilities (Compliance, Team Map)
- **People/** — one note per person with context
- **System/** — meta (Index, Sync protocol)
- **Daily Notes/** — one per day, cross-referenced with projects
- **Resources/** — transcripts, references

Wikilink format: `[[Note Name]]` (bidirectional, no path needed if same vault).

### 7. GITHUB AS MEMORY

Our backup repo (`cl1ck1/openclaw-backup`) serves triple duty:
- **Backup** — disaster recovery, full workspace
- **Version history** — `git log` = timeline of every change
- **Deploy trigger** — push → Vercel auto-deploys Mission Control

Search git history:
```bash
# Find when something changed
git log --all --oneline --grep="keyword"

# Find what changed in a file
git log --oneline -- path/to/file

# Diff between dates
git log --since="2026-04-15" --until="2026-04-18" --oneline
```

## Anti-Patterns (DO NOT)

- ❌ Write directly to Notion (L3) — always sync from Obsidian
- ❌ Consult MemPalace KG — DISABLED, causes model loops
- ❌ Duplicate data across layers without canonical source
- ❌ Store credentials in Obsidian or memory files
- ❌ Create new tables in NocoDB without updating this skill
- ❌ Skip L0 capture and go straight to L1/L2 (causes context loss)

## File Reference

For detailed schemas, API specs, and vault structure, see:
- `references/nocodb-schema.md` — table schemas and field definitions
- `references/vault-structure.md` — complete Obsidian vault map
- `references/sync-flows.md` — detailed sync pipeline docs
- `scripts/brain_sync.py` — L0→L1 compilation script
- `scripts/sync_vault_to_notion.py` — L1→L3 sync script
- `scripts/backup_to_github.sh` — Git backup + deploy trigger

## Intelligence Automations

Three scripts run automatically (cron `second-brain:intelligence` — daily at 02:00 UTC):

### 1. Auto Wikilink Detector
Scans all vault notes, detects plain-text mentions of note titles, adds `[[wikilinks]]`.
- First occurrence only per note pair (avoids over-linking)
- Skips self-references and existing wikilinks
- Dry run: `auto_wikilink.py --dry-run`
- Apply: `auto_wikilink.py`

### 2. Dedup Engine
Finds exact and near-duplicate notes, stale daily files, orphaned notes.
- Jaccard similarity > 0.6 = near-duplicate flagged
- Stale = daily note > 7 days not rolled up
- Orphan = no wikilinks in or out
- Scan only: `dedup_engine.py --scan`
- Fix: `dedup_engine.py --fix` (merge high-similarity pairs)

### 3. Smart Context Compiler
Reads L0 daily files, extracts structured sections (decisions, lessons, pending),
deduplicates, writes structured Obsidian daily note, tracks project mentions.
- Today: `smart_context_compiler.py --today`
- Weekly: `smart_context_compiler.py --week`
- Full: `smart_context_compiler.py --all`

### Cron Schedule
| Job | Schedule | What |
|-----|----------|------|
| second-brain:intelligence | 02:00 UTC daily | Wikilink + dedup + compile |
| sync:brain-compilation | Hourly BRT biz | L0→L1 sync |
| sync:vault-to-notion | Every 6h | L1→L3 sync |
| backup:workspace-github-* | 4x/day | Git backup + deploy |
| checkpoint-rollup-v2 | Every 3h | L0 compaction |

## Quick Reference Card

| Action | Command |
|--------|---------|
| Search memory | `memory_search("query")` |
| Read Obsidian note | `read("obsidian-vault/Projects/X.md")` |
| Create daily note | `write("memory/YYYY-MM-DD.md", ...)` |
| Query NocoDB | `curl -s "$URL/api/v2/tables/$ID/records"` |
| Brain sync | `python3 scripts/brain_sync.py` |
| Notion sync | `python3 scripts/sync_vault_to_notion.py` |
| Git backup | `bash scripts/backup_to_github.sh` |
| Search git history | `git log --all --oneline --grep="X"` |

# Sync Flows Reference

## Flow 1: L0 → L1 (memory → Obsidian)
**Script:** `scripts/brain_sync.py`
**Trigger:** `sync:brain-compilation` cron (hourly during BRT business hours)
**What it does:**
1. Reads `memory/YYYY-MM-DD.md` for today
2. Parses sections (decisions, lessons, pending)
3. Creates/updates Obsidian daily note with structured content
4. Updates project notes if project-relevant info found
5. Adds wikilinks where connections detected

**Manual trigger:**
```bash
python3 /home/openclaw/.openclaw/workspace/scripts/brain_sync.py
```

## Flow 2: L1 → L3 (Obsidian → Notion)
**Script:** `scripts/sync_vault_to_notion.py`
**Trigger:** `sync:vault-to-notion` cron (every 6h)
**What it does:**
1. Scans Obsidian vault for changed files (incremental cache)
2. Creates/updates Notion pages matching vault structure
3. Handles rate limiting and retries
4. Known issue: 30s timeout on large pages, retry logic handles it

**Manual trigger:**
```bash
python3 /home/openclaw/.openclaw/workspace/scripts/sync_vault_to_notion.py
```

## Flow 3: Full Workspace → GitHub
**Script:** `scripts/backup_to_github.sh`
**Trigger:** `backup:workspace-github-daily` (06h UTC) + `backup:workspace-github-incremental` (4x/day)
**What it does:**
1. Stages all changes in workspace
2. Commits with timestamp message
3. Pushes to `cl1ck1/openclaw-backup`
4. Push triggers Vercel auto-deploy of Mission Control

**Manual trigger:**
```bash
bash /home/openclaw/.openclaw/workspace/scripts/backup_to_github.sh
```

## Flow 4: L0 → L2 (memory → NocoDB)
**Manual only** — no automated script
**When:** Agent updates Mission Control after significant events
**What:**
1. Update project progress/status in Projects table
2. Add new features to Features table
3. Add/update goals in Goals table
4. Log events in Changelog table
5. Create tasks in Tasks table

## Flow 5: Paperclip (Orchestration)
**URL:** http://localhost:3101
**Health:** http://localhost:3101/api/health
**Watchdog:** crontab every 5min restarts if down
**Purpose:** Multi-agent orchestrator that uses all layers
**Rule:** ALWAYS keep Paperclip online. Restart if down.

## Cron Schedule
| Job | Schedule | Flow |
|-----|----------|------|
| sync:brain-compilation | Hourly (BRT biz hours) | L0→L1 |
| sync:vault-to-notion | Every 6h | L1→L3 |
| backup:workspace-github-daily | 06:00 UTC | Git |
| backup:workspace-github-incremental | 4x/day | Git |
| checkpoint-rollup-v2 | Every 3h | L0 compaction |
| stats-collector-v2 | Every 1h | L2 update |
| health-check-v2 | Every 3h | Service check |

## Sync Failure Handling
- Notion sync timeout → script retries with backoff, known issue
- Git push failure → check token, check .gitignore
- NocoDB write failure → check API token, check table ID
- Paperclip down → watchdog restarts, log to paperclip_watchdog.log

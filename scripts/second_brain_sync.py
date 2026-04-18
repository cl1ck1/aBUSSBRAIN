#!/usr/bin/env python3
"""
Second Brain Sync — Full pipeline
Runs all sync flows: L0→L1, L1→L3, Git backup, NocoDB changelog
Usage: python3 scripts/second_brain_sync.py [--full|--quick]
  --full:  Run all flows (brain_sync + notion + git + nocodb changelog)
  --quick: Run only brain_sync + git (skip Notion, skip NocoDB)
"""

import os, sys, subprocess, json, re
from datetime import datetime, timezone
from pathlib import Path

WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", "/home/openclaw/.openclaw/workspace"))
VAULT = WORKSPACE / "obsidian-vault"
MEMORY = WORKSPACE / "memory"
SCRIPTS = WORKSPACE / "scripts"

NOCODB_URL = os.environ.get("NOCODB_URL", "http://localhost:8080")
NOCODB_TOKEN = os.environ.get("NOCODB_API_TOKEN", "x4t2W9BSXeIFr3go6oNPO3kckCO66-rLr53Map2V")
CHANGELOG_TABLE = "mxogp4qq1apiz9w"

def run(cmd, label=""):
    """Run command, return success bool"""
    print(f"  → {label or cmd}")
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=120, cwd=str(WORKSPACE))
        if r.returncode == 0:
            print(f"    ✅ OK")
            return True
        else:
            print(f"    ❌ {r.stderr[:200]}")
            return False
    except subprocess.TimeoutExpired:
        print(f"    ⏰ Timeout")
        return False
    except Exception as e:
        print(f"    ❌ {e}")
        return False

def sync_brain():
    """L0 → L1: memory → Obsidian vault"""
    print("\n📝 Flow 1: L0 → L1 (memory → Obsidian)")
    return run(f"python3 {SCRIPTS}/brain_sync.py", "brain_sync.py")

def sync_notion():
    """L1 → L3: Obsidian → Notion"""
    print("\n🧠 Flow 2: L1 → L3 (Obsidian → Notion)")
    return run(f"python3 {SCRIPTS}/sync_vault_to_notion.py", "sync_vault_to_notion.py")

def git_backup():
    """Full workspace → GitHub"""
    print("\n💾 Flow 3: Git backup → GitHub")
    return run(f"bash {SCRIPTS}/backup_to_github.sh", "backup_to_github.sh")

def nocodb_changelog():
    """Add sync event to NocoDB changelog"""
    print("\n📊 Flow 4: NocoDB changelog entry")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = json.dumps({
        "Title": "Second Brain Sync",
        "Type": "synced",
        "Category": "brain",
        "Description": f"Full sync completed at {now}",
        "Source": "second-brain-sync",
        "Date": now
    })
    cmd = f"""curl -s -X POST '{NOCODB_URL}/api/v2/tables/{CHANGELOG_TABLE}/records' \
      -H 'xc-token: {NOCODB_TOKEN}' -H 'Content-Type: application/json' \
      -d '{payload}'"""
    return run(cmd, "NocoDB changelog")

def create_daily_if_missing():
    """Create today's daily notes if they don't exist"""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    # L0 daily
    l0_path = MEMORY / f"{today}.md"
    if not l0_path.exists():
        l0_path.write_text(f"# {today}\n\n## O que aconteceu\n\n## Decisões\n\n## Pendências\n\n## Lições\n")
        print(f"  → Created L0 daily: {l0_path.name}")
    
    # L1 daily
    l1_path = VAULT / "Daily Notes" / f"{today}.md"
    if not l1_path.exists():
        l1_path.write_text(f"# {today}\n\n## Feito\n\n## Decisões\n\n## Links\n")
        print(f"  → Created L1 daily: {l1_path.name}")

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--full"
    
    print(f"🧠 Second Brain Sync — {mode} — {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    print("=" * 60)
    
    create_daily_if_missing()
    
    results = {}
    results["brain"] = sync_brain()
    
    if mode == "--full":
        results["notion"] = sync_notion()
        results["nocodb"] = nocodb_changelog()
    
    results["git"] = git_backup()
    
    print("\n" + "=" * 60)
    ok = sum(1 for v in results.values() if v)
    total = len(results)
    print(f"📊 Result: {ok}/{total} flows succeeded")
    for k, v in results.items():
        print(f"  {'✅' if v else '❌'} {k}")
    
    return 0 if ok == total else 1

if __name__ == "__main__":
    sys.exit(main())

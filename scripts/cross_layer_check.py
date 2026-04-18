#!/usr/bin/env python3
"""
Cross-Layer Consistency Check — Verifies that projects in NocoDB (L2)
have matching Obsidian notes (L1), and vice versa. Also checks that
memory daily files (L0) have corresponding Obsidian dailies (L1).

Usage: python3 scripts/cross_layer_check.py
"""
import os, sys, json, subprocess
from pathlib import Path
from datetime import datetime, timezone

WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", "/home/openclaw/.openclaw/workspace"))
VAULT = WORKSPACE / "obsidian-vault"
MEMORY = WORKSPACE / "memory"

NOCODB_URL = os.environ.get("NOCODB_URL", "http://localhost:8080")
NOCODB_TOKEN = os.environ.get("NOCODB_API_TOKEN", "x4t2W9BSXeIFr3go6oNPO3kckCO66-rLr53Map2V")
PROJECTS_TABLE = "mk2elf2d6gv6nwx"

def get_nocodb_projects():
    """Get project names from NocoDB"""
    try:
        import requests
        r = requests.get(
            f"{NOCODB_URL}/api/v2/tables/{PROJECTS_TABLE}/records?limit=100",
            headers={"xc-token": NOCODB_TOKEN}, timeout=10
        )
        return [p.get("Projeto", p.get("Title", "")) for p in r.json().get("list", [])]
    except:
        # Fallback to curl
        try:
            result = subprocess.run(
                ["curl", "-s", f"{NOCODB_URL}/api/v2/tables/{PROJECTS_TABLE}/records?limit=100",
                 "-H", f"xc-token: {NOCODB_TOKEN}"],
                capture_output=True, text=True, timeout=10
            )
            data = json.loads(result.stdout)
            return [p.get("Projeto", p.get("Title", "")) for p in data.get("list", [])]
        except:
            return []

def get_obsidian_projects():
    """Get project note names from Obsidian vault"""
    projects = []
    proj_dir = VAULT / "Projects"
    if proj_dir.exists():
        for md in proj_dir.glob("*.md"):
            projects.append(md.stem)
    return projects

def get_daily_notes_layers():
    """Check L0 and L1 daily notes exist for today"""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    l0 = (MEMORY / f"{today}.md").exists()
    l1 = (VAULT / "Daily Notes" / f"{today}.md").exists()
    return today, l0, l1

def main():
    print("🔗 Cross-Layer Consistency Check")
    print("=" * 50)
    
    issues = []
    
    # 1. NocoDB ↔ Obsidian Projects
    nocodb_projects = get_nocodb_projects()
    obsidian_projects = get_obsidian_projects()
    
    print(f"\n📊 NocoDB projects: {len(nocodb_projects)}")
    print(f"📝 Obsidian project notes: {len(obsidian_projects)}")
    
    # NocoDB projects without Obsidian note
    nocodb_names = set(n.strip().lower() for n in nocodb_projects if n.strip())
    obsidian_names = set(n.strip().lower() for n in obsidian_projects if n.strip())
    
    missing_in_obsidian = nocodb_names - obsidian_names
    missing_in_nocodb = obsidian_names - nocodb_names
    
    if missing_in_obsidian:
        print(f"\n  ⚠️ In NocoDB but NOT in Obsidian:")
        for name in sorted(missing_in_obsidian):
            print(f"    → {name}")
            issues.append(f"NocoDB→Obsidian gap: {name}")
    
    if missing_in_nocodb:
        print(f"\n  ⚠️ In Obsidian but NOT in NocoDB:")
        for name in sorted(missing_in_nocodb):
            print(f"    → {name}")
            issues.append(f"Obsidian→NocoDB gap: {name}")
    
    if not missing_in_obsidian and not missing_in_nocodb:
        print("  ✅ All projects synced between L1 and L2")
    
    # 2. Daily Notes consistency
    today, l0, l1 = get_daily_notes_layers()
    print(f"\n📅 Today ({today}):")
    print(f"  L0 daily: {'✅' if l0 else '❌ MISSING'}")
    print(f"  L1 daily: {'✅' if l1 else '❌ MISSING'}")
    if not l0:
        issues.append(f"L0 daily note missing for {today}")
    if not l1:
        issues.append(f"L1 daily note missing for {today}")
    
    # 3. Stale memory files not rolled up
    memory_dailies = sorted(MEMORY.glob("2026-*.md"))
    rollup = MEMORY / "context-rollup.md"
    if rollup.exists():
        rollup_content = rollup.read_text()
        stale = []
        for md in memory_dailies[:7]:  # Check last 7
            if md.stem[:10] not in rollup_content:
                stale.append(md.name)
        if stale:
            print(f"\n📋 Memory dailies not in rollup:")
            for s in stale:
                print(f"  → {s}")
            issues.append(f"{len(stale)} dailies not rolled up")
    
    # Summary
    print(f"\n{'='*50}")
    if issues:
        print(f"⚠️ {len(issues)} issues found:")
        for i in issues:
            print(f"  • {i}")
    else:
        print("✅ All layers consistent — no issues found")
    
    return len(issues)

if __name__ == "__main__":
    sys.exit(main())

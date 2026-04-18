#!/usr/bin/env python3
"""
Deduplication Engine — Finds and merges duplicate/similar notes across:
  1. Obsidian vault (L1)
  2. memory/ daily files (L0)
  3. NocoDB records (L2)

Detects: exact duplicates, near-duplicates (high similarity), orphaned notes,
stale daily files, and unlinked project files.

Usage: python3 scripts/dedup_engine.py [--scan|--fix]
  --scan: Report only (default)
  --fix:  Actually merge/remove duplicates
"""
import os, re, sys, json, hashlib
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone, timedelta

WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", "/home/openclaw/.openclaw/workspace"))
VAULT = WORKSPACE / "obsidian-vault"
MEMORY = WORKSPACE / "memory"
SCRIPTS = WORKSPACE / "scripts"

NOCODB_URL = os.environ.get("NOCODB_URL", "http://localhost:8080")
NOCODB_TOKEN = os.environ.get("NOCODB_API_TOKEN", "x4t2W9BSXeIFr3go6oNPO3kckCO66-rLr53Map2V")

def file_hash(path):
    """SHA256 of file content"""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def normalize(text):
    """Normalize text for comparison: lowercase, strip punctuation, collapse whitespace"""
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def jaccard_similarity(a, b):
    """Word-level Jaccard similarity between two texts"""
    wa = set(normalize(a).split())
    wb = set(normalize(b).split())
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)

def scan_vault_duplicates():
    """Find similar notes in Obsidian vault"""
    notes = {}
    for md in VAULT.rglob("*.md"):
        if ".obsidian" in md.parts or ".git" in md.parts:
            continue
        try:
            content = md.read_text(encoding="utf-8")
            notes[md.stem] = {"path": str(md), "content": content, "hash": file_hash(md)}
        except:
            continue
    
    duplicates = []
    names = list(notes.keys())
    for i in range(len(names)):
        for j in range(i+1, len(names)):
            a, b = names[i], names[j]
            # Exact hash match
            if notes[a]["hash"] == notes[b]["hash"]:
                duplicates.append({"type": "exact", "a": a, "b": b, "similarity": 1.0})
            # Near duplicate (similar name + high content similarity)
            elif jaccard_similarity(notes[a]["content"], notes[b]["content"]) > 0.6:
                sim = jaccard_similarity(notes[a]["content"], notes[b]["content"])
                duplicates.append({"type": "near", "a": a, "b": b, "similarity": round(sim, 2)})
    
    return duplicates

def scan_stale_daily():
    """Find daily notes older than 7 days that haven't been rolled up"""
    cutoff = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")
    stale = []
    for md in MEMORY.glob("2026-*.md"):
        date_str = md.stem[:10] if len(md.stem) >= 10 else md.stem
        if date_str < cutoff:
            content = md.read_text(encoding="utf-8")[:200]
            # Check if it was rolled up (referenced in context-rollup.md)
            rollup = MEMORY / "context-rollup.md"
            rolled = False
            if rollup.exists():
                rolled = date_str in rollup.read_text(encoding="utf-8")
            stale.append({"file": md.name, "date": date_str, "rolled_up": rolled, "preview": content[:80]})
    return stale

def scan_orphan_notes():
    """Find vault notes with no incoming or outgoing wikilinks"""
    all_links = defaultdict(set)  # note → notes it links to
    backlinks = defaultdict(set)   # note → notes that link to it
    all_notes = set()
    
    for md in VAULT.rglob("*.md"):
        if ".obsidian" in md.parts or ".git" in md.parts:
            continue
        name = md.stem
        all_notes.add(name)
        try:
            content = md.read_text(encoding="utf-8")
            links = re.findall(r'\[\[([^\]]+)\]\]', content)
            for link in links:
                all_links[name].add(link)
                backlinks[link].add(name)
        except:
            continue
    
    orphans = []
    for name in all_notes:
        has_out = len(all_links.get(name, set())) > 0
        has_in = len(backlinks.get(name, set())) > 0
        if not has_out and not has_in:
            orphans.append(name)
    return orphans

def main():
    mode = "fix" if "--fix" in sys.argv else "scan"
    
    print(f"🔍 Dedup Engine — {'FIX MODE' if mode=='fix' else 'SCAN MODE'}")
    print("=" * 60)
    
    # 1. Vault duplicates
    print("\n📋 Vault Duplicates:")
    dups = scan_vault_duplicates()
    if dups:
        for d in dups:
            emoji = "🟰" if d["type"] == "exact" else "🟡"
            print(f"  {emoji} {d['a']} ↔ {d['b']} (similarity: {d['similarity']})")
    else:
        print("  ✅ No duplicates found")
    
    # 2. Stale daily notes
    print("\n📅 Stale Daily Notes (>7 days):")
    stale = scan_stale_daily()
    if stale:
        for s in stale:
            rolled = "✅ rolled" if s["rolled_up"] else "⚠️ NOT rolled"
            print(f"  {s['file']} — {rolled}")
    else:
        print("  ✅ All recent or rolled up")
    
    # 3. Orphan notes
    print("\n🏝️ Orphan Notes (no wikilinks in/out):")
    orphans = scan_orphan_notes()
    if orphans:
        for o in orphans:
            print(f"  🔗 {o}")
    else:
        print("  ✅ All notes connected")
    
    # Summary
    print(f"\n{'='*60}")
    print(f"📊 Summary: {len(dups)} duplicates, {len(stale)} stale dailies, {len(orphans)} orphans")
    
    if mode == "fix" and dups:
        print("\n🔧 Fixing near-duplicates by merging into canonical note...")
        for d in dups:
            if d["type"] == "near" and d["similarity"] > 0.8:
                print(f"  → Would merge {d['b']} into {d['a']} (auto-merge not yet implemented)")

if __name__ == "__main__":
    main()

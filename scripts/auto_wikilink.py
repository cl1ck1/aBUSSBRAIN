#!/usr/bin/env python3
"""
Auto Wikilink Detector — Scans Obsidian vault notes and adds [[wikilinks]]
where note titles are mentioned in plain text. Bidirectional.

Usage: python3 scripts/auto_wikilink.py [--dry-run]
  --dry-run: Print what would change without writing
"""
import os, re, sys
from pathlib import Path
from collections import defaultdict

WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", "/home/openclaw/.openclaw/workspace"))
VAULT = WORKSPACE / "obsidian-vault"

# Skip these dirs/patterns
SKIP_DIRS = {".obsidian", ".git", "Archive"}
SKIP_PATTERNS = {".canvas", ".json"}

def get_all_notes():
    """Return dict of note_name → file_path for all vault notes"""
    notes = {}
    for md in VAULT.rglob("*.md"):
        # Skip system dirs
        if any(skip in md.parts for skip in SKIP_DIRS):
            continue
        name = md.stem  # filename without extension
        # Normalize: remove date prefix for daily notes
        notes[name] = md
    return notes

def extract_wikilinks(content):
    """Extract existing [[wikilinks]] from content"""
    return set(re.findall(r'\[\[([^\]]+)\]\]', content))

def find_mentions(content, note_names, existing_links, own_name):
    """Find plain text mentions of note names that aren't already wikilinked"""
    mentions = []
    for name in note_names:
        if name == own_name:
            continue  # Don't link to self
        if name in existing_links:
            continue  # Already linked
        if len(name) < 4:
            continue  # Skip very short names (too many false positives)
        
        # Match whole word boundaries, case-sensitive
        # Avoid matching inside existing [[wikilinks]] or URLs
        pattern = r'(?<!\[\[)(?<!\w)' + re.escape(name) + r'(?!\w)(?!\]\])'
        if re.search(pattern, content):
            mentions.append(name)
    return mentions

def add_wikilinks(content, mentions):
    """Replace first occurrence of each mention with [[mention]]"""
    for name in mentions:
        # Only replace the FIRST occurrence per mention (avoid over-linking)
        pattern = r'(?<!\[\[)(?<!\w)' + re.escape(name) + r'(?!\w)(?!\]\])'
        replacement = f'[[{name}]]'
        content, count = re.subn(pattern, replacement, content, count=1)
    return content

def main():
    dry_run = "--dry-run" in sys.argv
    notes = get_all_notes()
    note_names = set(notes.keys())
    
    print(f"💎 Auto Wikilink Detector — {len(notes)} notes in vault")
    if dry_run:
        print("  🔍 DRY RUN — no changes written")
    print()
    
    total_added = 0
    changes = []
    
    for name, path in sorted(notes.items()):
        try:
            content = path.read_text(encoding="utf-8")
        except:
            continue
        
        existing = extract_wikilinks(content)
        mentions = find_mentions(content, note_names, existing, name)
        
        if not mentions:
            continue
        
        changes.append((name, path, mentions))
        total_added += len(mentions)
        
        if dry_run:
            print(f"  📝 {name}: would add {len(mentions)} links → {mentions[:5]}{'...' if len(mentions)>5 else ''}")
    
    if dry_run:
        print(f"\n📊 Total: {total_added} wikilinks would be added across {len(changes)} notes")
        return
    
    # Apply changes
    for name, path, mentions in changes:
        try:
            content = path.read_text(encoding="utf-8")
            updated = add_wikilinks(content, mentions)
            path.write_text(updated, encoding="utf-8")
            print(f"  ✅ {name}: +{len(mentions)} wikilinks")
        except Exception as e:
            print(f"  ❌ {name}: {e}")
    
    print(f"\n📊 Total: {total_added} wikilinks added across {len(changes)} notes")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Smart Context Compiler — Reads all L0 memory files and compiles a structured
context snapshot for the current session. Replaces raw grep with intelligent
extraction of: decisions, lessons, pending items, project updates, people mentions.

Also writes to Obsidian vault daily note (L1) and can update NocoDB (L2).

Usage: python3 scripts/smart_context_compiler.py [--today|--week|--all]
  --today: Compile today's context only (default)
  --week:  Compile last 7 days
  --all:   Compile everything (expensive)
"""
import os, re, sys, json
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import defaultdict

WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", "/home/openclaw/.openclaw/workspace"))
MEMORY = WORKSPACE / "memory"
VAULT = WORKSPACE / "obsidian-vault"

NOCODB_URL = os.environ.get("NOCODB_URL", "http://localhost:8080")
NOCODB_TOKEN = os.environ.get("NOCODB_API_TOKEN", "x4t2W9BSXeIFr3go6oNPO3kckCO66-rLr53Map2V")
CHANGELOG_TABLE = "mxogp4qq1apiz9w"

# Section patterns for extraction
SECTION_HEADERS = {
    "decisions": r'^##\s*(?:Decisão|Decisões|Decision)',
    "lessons": r'^##\s*(?:Lição|Lições|Lesson|CRITICAL BUG)',
    "pending": r'^##\s*(?:Pendência|Pendências|Pending|Bloqueador)',
    "done": r'^##\s*(?:Feito|Feitos|Done|O que aconteceu)',
    "projects": r'^###?\s*(?:🔴|🟡|🟢|💡|⚡)\s*(.+)',
}

def get_date_range(mode):
    """Return list of dates to scan"""
    today = datetime.now(timezone.utc).date()
    if mode == "--today":
        return [today]
    elif mode == "--week":
        return [today - timedelta(days=i) for i in range(7)]
    else:
        # All memory files
        return sorted([
            datetime.strptime(f.stem[:10], "%Y-%m-%d").date()
            for f in MEMORY.glob("2026-*.md")
            if len(f.stem) >= 10 and f.stem[:4] == "2026"
        ])

def extract_sections(content):
    """Parse markdown content into structured sections"""
    sections = defaultdict(list)
    current_section = "general"
    
    for line in content.split("\n"):
        # Detect section headers
        for key, pattern in SECTION_HEADERS.items():
            if re.match(pattern, line, re.IGNORECASE):
                current_section = key
                break
        else:
            if line.strip().startswith("- ") or line.strip().startswith("* "):
                item = line.strip().lstrip("-* ").strip()
                if len(item) > 5:  # Skip very short items
                    sections[current_section].append(item)
            elif line.strip().startswith("## ") and current_section != "general":
                current_section = "general"
    
    return dict(sections)

def extract_project_mentions(text):
    """Find project names mentioned in text"""
    projects = ["OnlyGringas", "Kwai Ads", "Kwai Scrapper", "Física Online",
                "MicroSaaS", "App Catálogo", "Rifando", "Vendas Turbo",
                "Mission Control", "Paperclip", "Rifa", "MétricaaS", "MGM",
                "IA Compras", "Comunidade AI", "BuySmart"]
    found = []
    for p in projects:
        if p.lower() in text.lower():
            found.append(p)
    return found

def compile_context(dates):
    """Compile structured context from daily notes"""
    context = {
        "decisions": [],
        "lessons": [],
        "pending": [],
        "done": [],
        "projects_mentioned": defaultdict(int),
        "dates_scanned": [],
    }
    
    seen = set()  # Dedup
    
    for date in dates:
        date_str = date.strftime("%Y-%m-%d")
        # Check multiple possible file patterns
        for pattern in [f"{date_str}.md", f"{date_str}-*.md"]:
            for f in MEMORY.glob(pattern):
                try:
                    content = f.read_text(encoding="utf-8")
                except:
                    continue
                
                context["dates_scanned"].append(date_str)
                sections = extract_sections(content)
                
                for key in ["decisions", "lessons", "pending", "done"]:
                    for item in sections.get(key, []):
                        normalized = normalize(item)
                        if normalized not in seen:
                            seen.add(normalized)
                            context[key].append({"date": date_str, "item": item})
                
                # Track project mentions
                for proj in extract_project_mentions(content):
                    context["projects_mentioned"][proj] += 1
    
    return context

def normalize(text):
    """Normalize for dedup"""
    text = text.lower().strip()
    text = re.sub(r'\s+', ' ', text)
    return text[:100]  # First 100 chars is enough for dedup

def write_obsidian_daily(context):
    """Write structured daily note to Obsidian vault"""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    daily_path = VAULT / "Daily Notes" / f"{today}.md"
    
    lines = [f"# {today}\n"]
    
    if context["done"]:
        lines.append("## Feito")
        for item in context["done"][-10:]:  # Last 10
            lines.append(f"- {item['item']}")
        lines.append("")
    
    if context["decisions"]:
        lines.append("## Decisões")
        for item in context["decisions"][-10:]:
            lines.append(f"- {item['item']}")
        lines.append("")
    
    if context["pending"]:
        lines.append("## Pendências")
        for item in context["pending"][-10:]:
            lines.append(f"- {item['item']}")
        lines.append("")
    
    if context["lessons"]:
        lines.append("## Lições")
        for item in context["lessons"][-5:]:
            lines.append(f"- {item['item']}")
        lines.append("")
    
    if context["projects_mentioned"]:
        lines.append("## Projetos")
        for proj, count in sorted(context["projects_mentioned"].items(), key=lambda x: -x[1]):
            lines.append(f"- [[{proj}]] ({count}x mencionado)")
        lines.append("")
    
    # Don't overwrite if exists and has more content
    if daily_path.exists():
        existing = daily_path.read_text(encoding="utf-8")
        if len(existing) > len("\n".join(lines)):
            # Append only new items
            return
    
    daily_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"  📝 Updated Obsidian daily: {daily_path.name}")

def print_report(context):
    """Print human-readable compilation report"""
    print(f"📅 Scanned: {', '.join(context['dates_scanned'])}")
    print()
    
    if context["decisions"]:
        print(f"🎯 Decisões ({len(context['decisions'])}):")
        for d in context["decisions"][-5:]:
            print(f"  • [{d['date']}] {d['item'][:80]}")
        print()
    
    if context["lessons"]:
        print(f"📚 Lições ({len(context['lessons'])}):")
        for l in context["lessons"][-5:]:
            print(f"  • [{l['date']}] {l['item'][:80]}")
        print()
    
    if context["pending"]:
        print(f"⏳ Pendências ({len(context['pending'])}):")
        for p in context["pending"][-8:]:
            print(f"  • [{p['date']}] {p['item'][:80]}")
        print()
    
    if context["projects_mentioned"]:
        print(f"📊 Projetos mais mencionados:")
        for proj, count in sorted(context["projects_mentioned"].items(), key=lambda x: -x[1])[:7]:
            bar = "█" * min(count, 10)
            print(f"  {proj:20s} {bar} ({count}x)")

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--today"
    
    print(f"🧠 Smart Context Compiler — {mode}")
    print("=" * 60)
    
    dates = get_date_range(mode)
    context = compile_context(dates)
    
    print_report(context)
    write_obsidian_daily(context)
    
    print(f"\n📊 Compiled: {len(context['decisions'])} decisions, {len(context['lessons'])} lessons, {len(context['pending'])} pending items")

if __name__ == "__main__":
    main()

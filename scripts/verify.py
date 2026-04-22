#!/usr/bin/env python3
"""QA checks: duplicates, old branding, weak prompts. Writes reports/qa_report.md."""

import json
import re
from pathlib import Path
from collections import Counter


def load_records(src: Path) -> list:
    records = []
    with src.open("r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))
    return records


def check_duplicates(records: list) -> list:
    issues = []
    titles = [r["title"] for r in records]
    title_counts = Counter(titles)
    for title, count in title_counts.items():
        if count > 1:
            ids = [r["id"] for r in records if r["title"] == title]
            issues.append(f"Duplicate title '{title}' found in IDs: {', '.join(ids)}")

    # Check for near-duplicate prompt text (first 100 chars)
    text_prefixes = [r["prompt_text"][:100].strip() for r in records]
    prefix_counts = Counter(text_prefixes)
    for prefix, count in prefix_counts.items():
        if count > 1:
            ids = [r["id"] for r in records if r["prompt_text"][:100].strip() == prefix]
            issues.append(f"Near-duplicate prompt text found in IDs: {', '.join(ids)}")
    return issues


def check_branding(records: list) -> list:
    issues = []
    banned = ["nano banana", "nanobanana", "gemini nano", "cyberbara", "seedance 2.0"]
    for rec in records:
        text = rec["prompt_text"].lower()
        for word in banned:
            if word in text:
                issues.append(f"ID {rec['id']} ('{rec['title']}') contains banned term: '{word}'")
    return issues


def check_weak_prompts(records: list) -> list:
    issues = []
    for rec in records:
        text = rec["prompt_text"].strip()
        words = text.split()
        # Conceptual prompts can be short; flag only if very short AND no description
        desc = rec.get("description", "")
        is_conceptual = any(x in desc.lower() for x in ["conceptual", "interpretative", "literal", "filename"])
        if len(text) < 20 and not is_conceptual:
            issues.append(f"ID {rec['id']} ('{rec['title']}') is very short ({len(text)} chars)")
        if not rec.get("source"):
            issues.append(f"ID {rec['id']} ('{rec['title']}') is missing source attribution")
        if len(words) < 5 and not is_conceptual:
            issues.append(f"ID {rec['id']} ('{rec['title']}') has fewer than 5 words")
    return issues


def check_readme(readme_path: Path, records: list) -> list:
    issues = []
    text = readme_path.read_text(encoding="utf-8")
    # Remove markdown links
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    # Remove HTML tag attributes (src="...", href="...")
    text = re.sub(r'<[^>]+>', '', text)
    text = text.lower()
    banned = ["nano banana", "nanobanana", "gemini nano", "cyberbara", "seedance 2.0"]
    for word in banned:
        if word in text:
            count = text.count(word)
            issues.append(f"README.md contains banned term '{word}' ({count} occurrences)")
    return issues


def generate_report(records: list, issues: dict) -> str:
    lines = []
    lines.append("# QA Report")
    lines.append("")
    lines.append(f"**Total prompts checked:** {len(records)}")
    lines.append(f"**Date:** 2026-04-23")
    lines.append("")

    total_issues = sum(len(v) for v in issues.values())
    lines.append(f"**Total issues found:** {total_issues}")
    lines.append("")

    for category, items in issues.items():
        lines.append(f"## {category}")
        lines.append("")
        if items:
            for item in items:
                lines.append(f"- {item}")
        else:
            lines.append("No issues found.")
        lines.append("")

    lines.append("## Summary")
    lines.append("")
    if total_issues == 0:
        lines.append("All checks passed. The repository is clean and ready for publishing.")
    else:
        lines.append(f"{total_issues} issue(s) require attention before publishing.")
    lines.append("")
    return "\n".join(lines)


def main():
    src = Path(__file__).parent.parent / "data" / "final" / "prompts_enriched.jsonl"
    readme = Path(__file__).parent.parent / "README.md"
    out = Path(__file__).parent.parent / "reports" / "qa_report.md"
    out.parent.mkdir(parents=True, exist_ok=True)

    records = load_records(src)

    issues = {
        "Duplicates": check_duplicates(records),
        "Old Branding": check_branding(records),
        "Weak Prompts": check_weak_prompts(records),
        "README Checks": check_readme(readme, records),
    }

    report = generate_report(records, issues)
    out.write_text(report, encoding="utf-8")
    print(f"QA report written to {out} ({sum(len(v) for v in issues.values())} issues)")


if __name__ == "__main__":
    main()

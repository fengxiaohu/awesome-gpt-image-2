#!/usr/bin/env python3
"""Ingest raw README.md and extract structured prompt records into JSONL."""

import json
import re
from pathlib import Path


def parse_readme(filepath: str):
    text = Path(filepath).read_text(encoding="utf-8")
    lines = text.splitlines()

    records = []
    current_category = None
    current_cat_number = None
    i = 0

    while i < len(lines):
        line = lines[i]

        # Match category headers like "## 1. Photorealism & Aesthetics"
        cat_match = re.match(r"^##\s+(\d+)\.\s+(.+)$", line)
        if cat_match:
            current_cat_number = cat_match.group(1)
            current_category = cat_match.group(2).strip()
            i += 1
            continue

        # Match subsection headers like "### 1.1. Hyper-Realistic Crowd Composition"
        sec_match = re.match(r"^###\s+(\d+\.\d+)\.\s+(.+)$", line)
        if sec_match and current_category:
            section_id = sec_match.group(1)
            title = sec_match.group(2).strip()

            # Skip sponsor sections and known duplicates
            if "sponsor" in title.lower():
                i += 1
                continue
            if section_id == "2.30":
                # Duplicate of 1.8
                i += 1
                continue

            record = {
                "id": section_id,
                "title": title,
                "category": current_category,
                "category_number": int(current_cat_number) if current_cat_number else None,
                "description": None,
                "prompt_text": None,
                "prompt_type": None,
                "source": None,
                "images": [],
            }

            # Collect lines until next category or subsection
            j = i + 1
            raw_lines = [line]
            while j < len(lines):
                next_line = lines[j]
                if re.match(r"^###\s+\d+\.\d+\.\s+", next_line):
                    break
                if re.match(r"^##\s+\d+\.\s+", next_line):
                    break
                if re.match(r"^##\s+\d\d+\.\s+", next_line):
                    break
                raw_lines.append(next_line)
                j += 1

            section_text = "\n".join(raw_lines)

            # Extract description (first italic line after title)
            desc_match = re.search(r"\n\*(.+?)\*\n", section_text)
            if desc_match:
                record["description"] = desc_match.group(1).strip()

            # Extract images
            img_pattern = r'<img[^>]+src="([^"]+)"[^>]*>'
            record["images"] = re.findall(img_pattern, section_text)

            # Extract prompt text from code blocks
            prompt_match = re.search(r"\*\*Prompt:\*\*\s*\n```(text|json)?\n(.*?)```", section_text, re.DOTALL)
            if prompt_match:
                record["prompt_type"] = prompt_match.group(1) or "text"
                record["prompt_text"] = prompt_match.group(2).strip()
            else:
                # Try alternate pattern: just ``` after Prompt:
                alt_match = re.search(r"\*\*Prompt:\*\*\s*\n```\n(.*?)```", section_text, re.DOTALL)
                if alt_match:
                    record["prompt_type"] = "text"
                    record["prompt_text"] = alt_match.group(1).strip()

            # Extract source attribution
            source_match = re.search(r"\*Source:\s*(.+?)\*", section_text)
            if source_match:
                record["source"] = source_match.group(1).strip()

            # Only keep records that have prompt text
            if record["prompt_text"]:
                records.append(record)

            i = j
            continue

        i += 1

    return records


def main():
    src = Path(__file__).parent.parent / "data" / "raw" / "source_readme.md"
    if not src.exists():
        # Fallback to awesome-nanobanana-pro README
        src = Path("/Users/xiaohufeng/Documents/awesome-nanobanana-pro/README.md")

    out = Path(__file__).parent.parent / "data" / "normalized" / "prompts.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)

    records = parse_readme(str(src))

    with out.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"Ingested {len(records)} prompts -> {out}")


if __name__ == "__main__":
    main()

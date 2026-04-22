#!/usr/bin/env python3
"""Enrich transformed prompts with metadata: tags, summary, variables, usage notes."""

import json
import re
from pathlib import Path


def extract_variables(text: str) -> list:
    """Find placeholders like [topic], {city name}, {Number of Days}."""
    vars_found = set()
    # Match [Something]
    vars_found.update(re.findall(r"\[([^\]]{2,50})\]", text))
    # Match {something}
    vars_found.update(re.findall(r"\{([^}]{2,50})\}", text))
    return sorted(vars_found)


def generate_tags(record: dict) -> list:
    """Generate tags from category, title, and prompt content."""
    tags = []
    category = record.get("category", "")
    title = record.get("title", "")
    text = record.get("prompt_text", "")
    combined = f"{category} {title} {text}".lower()

    # Category-based tags
    if "photo" in category.lower() or "aesthetic" in category.lower():
        tags.extend(["photorealism", "portrait", "lighting"])
    if "creative" in category.lower():
        tags.extend(["creative", "3d", "illustration"])
    if "education" in category.lower():
        tags.extend(["education", "infographic", "diagram"])
    if "e-commerce" in category.lower():
        tags.extend(["e-commerce", "product", "studio"])
    if "workplace" in category.lower():
        tags.extend(["productivity", "ui", "design", "mockup"])
    if "editing" in category.lower() or "restoration" in category.lower():
        tags.extend(["editing", "outpainting", "restoration"])
    if "interior" in category.lower():
        tags.extend(["interior", "design", "architecture"])
    if "social media" in category.lower() or "marketing" in category.lower():
        tags.extend(["marketing", "social-media", "branding"])
    if "daily" in category.lower() or "translation" in category.lower():
        tags.extend(["translation", "utility", "daily-life"])
    if "avatar" in category.lower() or "social networking" in category.lower():
        tags.extend(["avatar", "character", "3d", "sticker"])

    # Content-based tags
    if "portrait" in combined or "headshot" in combined:
        tags.append("portrait")
    if "3d" in combined or "c4d" in combined or "blender" in combined:
        tags.append("3d")
    if "anime" in combined or "manga" in combined:
        tags.append("anime")
    if "film" in combined or "kodak" in combined or "cinematic" in combined:
        tags.append("film-look")
    if "ui" in combined or "wireframe" in combined or "mockup" in combined:
        tags.append("ui-mockup")
    if "infographic" in combined or "diagram" in combined:
        tags.append("infographic")
    if "product" in combined:
        tags.append("product")
    if "food" in combined:
        tags.append("food")
    if "pet" in combined:
        tags.append("pet")
    if "text" in combined and "render" in combined:
        tags.append("text-rendering")

    # Deduplicate and sort
    seen = set()
    unique = []
    for t in tags:
        if t not in seen:
            seen.add(t)
            unique.append(t)
    return unique[:8]


def generate_summary(record: dict) -> str:
    """Generate a one-line summary from description or prompt text."""
    desc = record.get("description")
    if desc:
        return desc.rstrip(".*")
    text = record.get("prompt_text", "")[:200]
    # Take first sentence
    sentence = text.split(".")[0] + "."
    return sentence[:120]


def generate_usage_notes(record: dict) -> list:
    """Generate usage hints based on prompt content."""
    notes = []
    text = record.get("prompt_text", "").lower()
    category = record.get("category", "").lower()

    if "uploaded" in text or "reference image" in text or "input image" in text:
        notes.append("Requires an image reference upload for best results.")
    if "[" in record.get("prompt_text", "") or "{" in record.get("prompt_text", ""):
        notes.append("Replace bracketed placeholders with your specific values before using.")
    if "json" in text and text.strip().startswith("{"):
        notes.append("This prompt uses structured JSON formatting; send as a single text block.")
    if "text" in category and "render" not in text:
        notes.append("Good for text-heavy outputs; GPT-Image-2 handles typography well.")
    if "editing" in category or "restoration" in category:
        notes.append("Works best with the image editing API by providing the source image.")
    if not notes:
        notes.append("Works with the standard gpt-image-2 generations endpoint.")
    return notes


def enrich_record(record: dict) -> dict:
    record["tags"] = generate_tags(record)
    record["summary"] = generate_summary(record)
    record["variables"] = extract_variables(record["prompt_text"])
    record["usage_notes"] = generate_usage_notes(record)
    return record


def main():
    src = Path(__file__).parent.parent / "data" / "transformed" / "prompts_gpt_image_2.jsonl"
    out = Path(__file__).parent.parent / "data" / "final" / "prompts_enriched.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)

    records = []
    with src.open("r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))

    enriched = [enrich_record(r) for r in records]

    with out.open("w", encoding="utf-8") as f:
        for rec in enriched:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"Enriched {len(enriched)} prompts -> {out}")


if __name__ == "__main__":
    main()

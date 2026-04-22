#!/usr/bin/env python3
"""Transform normalized prompts from Nano Banana conventions to GPT-Image-2."""

import json
import re
from pathlib import Path


def clean_branding(text: str) -> str:
    """Remove or replace legacy Nano Banana branding."""
    replacements = [
        (r"Gemini Nano Banana", "GPT-Image-2"),
        (r"NanoBanana Pro", "GPT-Image-2"),
        (r"NanoBanana", "GPT-Image-2"),
        (r"Nano Banana Pro", "GPT-Image-2"),
        (r"nano banana pro", "GPT-Image-2"),
        (r"Nano Banana", "GPT-Image-2"),
        (r"the model('s)?", r"GPT-Image-2\1"),
    ]
    for pattern, repl in replacements:
        text = re.sub(pattern, repl, text, flags=re.IGNORECASE)
    return text


def adapt_face_preservation(text: str) -> str:
    """Adapt face-keeping prompts to GPT-Image-2 image reference conventions."""
    phrases = [
        r"keep the face of the person 100% accurate from the reference image",
        r"keep the facial features of the person in the uploaded image exactly consistent",
        r"keep the facial features of the person in the input image exactly consistent",
        r"maintaining the exact facial structure, identity, and key features of the person in the input image",
        r"without changing her original face",
        r"without changing his original face",
        r"without changing the original face",
        r"do not change the face",
        r"do not change her face",
        r"do not change his face",
        r"preserve_original.*true",
        r"preserve the original face",
        r"keep key features recognizable",
    ]
    for phrase in phrases:
        text = re.sub(phrase, "using the uploaded reference image for character consistency", text, flags=re.IGNORECASE)
    return text


def adapt_json_prompts(text: str) -> str:
    """Convert simple JSON prompts to natural language for GPT-Image-2."""
    # If it's a JSON block that looks like a structured prompt, try to flatten it
    if text.strip().startswith("{"):
        try:
            data = json.loads(text)
            return json_to_natural_language(data)
        except json.JSONDecodeError:
            pass
    return text


def json_to_natural_language(data, depth=0) -> str:
    """Recursively convert a JSON dict to natural language prompt text."""
    lines = []
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                sub = json_to_natural_language(value, depth + 1)
                lines.append(f"{key.replace('_', ' ').title()}: {sub}")
            else:
                lines.append(f"{key.replace('_', ' ').title()}: {value}")
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                lines.append(json_to_natural_language(item, depth + 1))
            else:
                lines.append(f"- {item}")
    else:
        lines.append(str(data))
    return "\n".join(lines)


def remove_sponsor_references(text: str) -> str:
    """Remove explicit sponsor call-to-action lines."""
    lines = text.splitlines()
    cleaned = []
    for line in lines:
        lower = line.lower()
        if any(x in lower for x in ["cyberbara", "seedance 2.0", "sponsor", "unlock your limits", "price drop"]):
            continue
        cleaned.append(line)
    return "\n".join(cleaned)


def clean_source(source: str | None) -> str | None:
    """Clean legacy branding from source attribution text."""
    if not source:
        return source
    source = re.sub(r"NanoBanana_labs", "Original Creator", source, flags=re.IGNORECASE)
    source = re.sub(r"NanoBanana", "Original Creator", source, flags=re.IGNORECASE)
    source = re.sub(r"Nano Banana Pro", "Original Creator", source, flags=re.IGNORECASE)
    source = re.sub(r"Nano Banana", "Original Creator", source, flags=re.IGNORECASE)
    return source


def transform_record(record: dict) -> dict:
    text = record["prompt_text"]
    text = clean_branding(text)
    text = adapt_face_preservation(text)
    text = remove_sponsor_references(text)
    # Only flatten simple JSON prompts, keep complex ones as-is
    if record.get("prompt_type") == "json" and text.strip().startswith("{"):
        # Check if it's a complex nested structure or simple flat one
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict) and len(parsed) < 8:
                text = adapt_json_prompts(text)
        except json.JSONDecodeError:
            pass
    record["prompt_text"] = text.strip()
    record["source"] = clean_source(record.get("source"))
    return record


def main():
    src = Path(__file__).parent.parent / "data" / "normalized" / "prompts.jsonl"
    out = Path(__file__).parent.parent / "data" / "transformed" / "prompts_gpt_image_2.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)

    records = []
    with src.open("r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))

    transformed = [transform_record(r) for r in records]

    with out.open("w", encoding="utf-8") as f:
        for rec in transformed:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"Transformed {len(transformed)} prompts -> {out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Render enriched prompts into a polished README.md."""

import json
from pathlib import Path
from collections import OrderedDict


def slugify(text: str) -> str:
    return text.lower().replace(" & ", "-").replace(" ", "-").replace("/", "").replace(",", "")


def render_prompt(record: dict, idx: int) -> str:
    lines = []
    lines.append(f"### {record['id']}. {record['title']}")
    lines.append("")
    if record.get("description"):
        lines.append(f"*{record['description']}*")
        lines.append("")

    # Show first image if available
    images = record.get("images", [])
    if images:
        lines.append(f'<img width="400" alt="{record["title"]}" src="{images[0]}" />')
        lines.append("")

    lines.append("**Prompt:**")
    prompt_type = record.get("prompt_type", "text")
    lines.append(f"```{prompt_type}")
    lines.append(record["prompt_text"])
    lines.append("```")
    lines.append("")

    # Metadata
    tags = record.get("tags", [])
    if tags:
        lines.append(f"**Tags:** {', '.join(tags)}")
    variables = record.get("variables", [])
    if variables:
        lines.append(f"**Variables:** {', '.join(variables)}")
    usage = record.get("usage_notes", [])
    if usage:
        lines.append(f"**Usage:** {' '.join(usage)}")
    if record.get("source"):
        lines.append(f"*Source: {record['source']}*")
    lines.append("")
    return "\n".join(lines)


def render_readme(records: list) -> str:
    # Group by category preserving order
    categories = OrderedDict()
    for rec in records:
        cat = rec["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(rec)

    lines = []
    lines.append("# Awesome GPT-Image-2 🖼️")
    lines.append("")
    lines.append("[![Awesome](https://cdn.rawgit.com/sindresorhus/awesome/d7305f38d29fed78fa85652e3a63e154dd8e8829/media/badge.svg)](https://github.com/sindresorhus/awesome) [![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)")
    lines.append("")
    lines.append("> A curated collection of the **best GPT-Image-2 prompts**, image generation styles, and resources for advanced AI visual experiments.")
    lines.append("")
    lines.append("This repository focuses on **high-fidelity image prompts** sourced from X (Twitter), WeChat, Replicate, and top prompt engineers. Whether you are looking for **photorealistic portraits**, **stylized aesthetics**, or complex creative experiments, you will find the most effective inputs here to unlock the full potential of GPT-Image-2.")
    lines.append("")
    lines.append("## 📖 Table of Contents")
    lines.append("")

    cat_num = 1
    for cat in categories:
        anchor = slugify(cat)
        lines.append(f"{cat_num}. [{cat}](#{anchor})")
        cat_num += 1
    lines.append(f"{cat_num}. [Resources](#resources)")
    lines.append(f"{cat_num + 1}. [Contributing](#contributing)")
    lines.append("")
    lines.append("---")
    lines.append("")

    cat_num = 1
    for cat, prompts in categories.items():
        anchor = slugify(cat)
        lines.append(f"## {cat_num}. {cat}")
        lines.append("")
        for rec in prompts:
            lines.append(render_prompt(rec, cat_num))
        lines.append("---")
        lines.append("")
        cat_num += 1

    lines.append("## Resources")
    lines.append("")
    lines.append("- [OpenAI Image Generation Guide](https://platform.openai.com/docs/guides/image-generation) - Official documentation for GPT-Image-2.")
    lines.append("- [OpenAI Vision API](https://platform.openai.com/docs/guides/vision) - Working with image inputs and edits.")
    lines.append("")
    lines.append("## Contributing")
    lines.append("")
    lines.append("Contributions are welcome! If you have an **awesome GPT-Image-2 prompt**, please submit a Pull Request.")
    lines.append("")
    lines.append("1. Fork the repo.")
    lines.append("2. Create a new branch.")
    lines.append("3. Add your prompt in the correct category with the next available number.")
    lines.append("4. Submit PR.")
    lines.append("")
    lines.append("Please ensure you include the **Source** (link to the original creator) to give credit where it is due.")
    lines.append("")

    return "\n".join(lines)


def main():
    src = Path(__file__).parent.parent / "data" / "final" / "prompts_enriched.jsonl"
    out = Path(__file__).parent.parent / "README.md"

    records = []
    with src.open("r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))

    readme = render_readme(records)
    out.write_text(readme, encoding="utf-8")
    print(f"Rendered README.md ({len(readme)} chars, {len(records)} prompts)")


if __name__ == "__main__":
    main()

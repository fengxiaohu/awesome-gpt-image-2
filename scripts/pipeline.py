#!/usr/bin/env python3
"""Orchestrate the full prompt-generation pipeline end-to-end."""

import subprocess
import sys
from pathlib import Path


SCRIPTS = [
    "ingest.py",
    "transform.py",
    "enrich.py",
    "render.py",
    "verify.py",
]


def run_script(name: str) -> bool:
    script_path = Path(__file__).parent / name
    print(f"\n{'='*60}")
    print(f"Running {name}...")
    print(f"{'='*60}")
    result = subprocess.run(
        [sys.executable, str(script_path)],
        capture_output=False,
        text=True,
    )
    return result.returncode == 0


def main():
    print("Starting Awesome GPT-Image-2 Pipeline")
    print(f"Working directory: {Path(__file__).parent.parent}")

    for script in SCRIPTS:
        if not run_script(script):
            print(f"\nPipeline failed at {script}")
            sys.exit(1)

    print(f"\n{'='*60}")
    print("Pipeline completed successfully!")
    print(f"{'='*60}")
    print("\nOutput files:")
    root = Path(__file__).parent.parent
    outputs = [
        root / "data" / "normalized" / "prompts.jsonl",
        root / "data" / "transformed" / "prompts_gpt_image_2.jsonl",
        root / "data" / "final" / "prompts_enriched.jsonl",
        root / "README.md",
        root / "reports" / "qa_report.md",
    ]
    for p in outputs:
        size = p.stat().st_size if p.exists() else 0
        print(f"  {p.name}: {size:,} bytes")


if __name__ == "__main__":
    main()

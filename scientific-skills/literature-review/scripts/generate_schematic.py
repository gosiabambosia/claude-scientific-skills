#!/usr/bin/env python3
"""
Generate scientific schematics for literature reviews using AI.

Delegates to the scientific-schematics skill's generate_schematic.py when available,
with a fallback for standalone use.

Usage:
    python scripts/generate_schematic.py "PRISMA flow diagram" -o figures/prisma.png
    python scripts/generate_schematic.py "Literature search strategy flowchart" -o figures/search.png --doc-type journal
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path


SCHEMATICS_SKILL_PATHS = [
    Path(__file__).parent.parent.parent / "scientific-schematics" / "scripts" / "generate_schematic.py",
    Path(__file__).parent.parent.parent.parent / "scientific-skills" / "scientific-schematics" / "scripts" / "generate_schematic.py",
]


def find_schematics_script() -> Path | None:
    """Locate the scientific-schematics skill's generate_schematic.py."""
    for path in SCHEMATICS_SKILL_PATHS:
        if path.exists():
            return path
    return None


def main():
    parser = argparse.ArgumentParser(
        description="Generate scientific schematics for literature reviews using AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Common literature review figures:
  PRISMA flow diagram:
    python scripts/generate_schematic.py "PRISMA 2020 flow diagram: 500 records identified,
    150 duplicates removed, 200 title/abstract excluded, 100 full-text assessed,
    50 included" -o figures/prisma.png --doc-type journal

  Search strategy flowchart:
    python scripts/generate_schematic.py "Literature search strategy flowchart showing
    PubMed, Scopus, and Web of Science databases" -o figures/search_strategy.png

  Thematic synthesis diagram:
    python scripts/generate_schematic.py "Thematic synthesis mind map with 4 themes:
    efficacy, safety, mechanisms, future directions" -o figures/themes.png

Document Types (quality thresholds):
  journal      8.5/10  - Nature, Science, peer-reviewed journals
  conference   8.0/10  - Conference papers
  thesis       8.0/10  - Dissertations, theses
  grant        8.0/10  - Grant proposals
  preprint     7.5/10  - arXiv, bioRxiv, etc.
  report       7.5/10  - Technical reports
  poster       7.0/10  - Academic posters
  presentation 6.5/10  - Slides, talks
  default      7.5/10  - General purpose

Environment Variables:
  OPENROUTER_API_KEY    Required for AI generation
        """
    )

    parser.add_argument("prompt",
                        help="Description of the diagram to generate")
    parser.add_argument("-o", "--output", required=True,
                        help="Output file path (e.g. figures/prisma.png)")
    parser.add_argument("--doc-type", default="default",
                        choices=["journal", "conference", "poster", "presentation",
                                 "report", "grant", "thesis", "preprint", "default"],
                        help="Document type for quality threshold (default: default)")
    parser.add_argument("--iterations", type=int, default=2,
                        help="Maximum refinement iterations (default: 2, max: 2)")
    parser.add_argument("--api-key",
                        help="OpenRouter API key (or use OPENROUTER_API_KEY env var)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="Verbose output")

    args = parser.parse_args()

    # Ensure output directory exists
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Check for API key
    api_key = args.api_key or os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY environment variable not set")
        print("\nFor AI generation, you need an OpenRouter API key.")
        print("Get one at: https://openrouter.ai/keys")
        print("\nSet it with:")
        print("  export OPENROUTER_API_KEY='your_api_key'")
        print("\nOr use --api-key flag")
        sys.exit(1)

    # Locate the scientific-schematics skill script
    schematics_script = find_schematics_script()

    if schematics_script is None:
        print("Error: scientific-schematics skill not found.")
        print("\nThis script delegates to the scientific-schematics skill.")
        print("Make sure the scientific-schematics skill is installed alongside literature-review.")
        print("\nExpected location:")
        for p in SCHEMATICS_SKILL_PATHS:
            print(f"  {p}")
        sys.exit(1)

    if args.verbose:
        print(f"Using scientific-schematics script: {schematics_script}")

    # Build command
    cmd = [sys.executable, str(schematics_script), args.prompt, "-o", str(output_path)]

    if args.doc_type != "default":
        cmd.extend(["--doc-type", args.doc_type])

    iterations = min(args.iterations, 2)
    if iterations != 2:
        cmd.extend(["--iterations", str(iterations)])

    if api_key:
        cmd.extend(["--api-key", api_key])

    if args.verbose:
        cmd.append("-v")

    try:
        result = subprocess.run(cmd, check=False)
        sys.exit(result.returncode)
    except Exception as e:
        print(f"Error executing schematic generation: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Shared utilities for prompt-file processing scripts."""
from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROMPTS_DIR = ROOT / "prompts"

CATEGORY_ORDER = [
    "AI方法",
    "AI工作",
    "AI学习",
    "AI生活",
    "AI教育",
    "AI内容",
    "AI编程",
    "AI营销",
    "AI思考",
]


def parse_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    """Parse YAML frontmatter from a Markdown file.

    Returns a ``(metadata, body)`` tuple.  *metadata* is a dict of
    key/value pairs extracted from the ``---`` block; *body* is
    everything after the closing ``---``.  If the file cannot be read
    or has no valid frontmatter, *metadata* is an empty dict and *body*
    is the full text (or empty on read failure).
    """
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"Warning: cannot read {path}: {exc}", file=sys.stderr)
        return {}, ""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    data: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"')
    return data, text[end + 5 :]


def collect_prompt_files() -> list[Path]:
    """Return sorted Markdown files under ``prompts/``, excluding README."""
    return [
        p
        for p in sorted(PROMPTS_DIR.rglob("*.md"))
        if p.name != "README.md"
    ]

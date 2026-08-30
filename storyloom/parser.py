"""Frontmatter + story node parsing.

Each markdown file may start with YAML frontmatter:

---
title: The Crossroads
description: A misty junction...
choices:
  - text: Go north
    target: village.md
  - text: Enter forest
    target: forest.md
tags: [start, crossroads]
inventory_add: [map]
inventory_requires: []
ending: false
---

Body markdown follows. Frontmatter is optional but choices are parsed from it.
If no frontmatter, choices=[] and title is extracted from H1.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field


@dataclass
class Choice:
    text: str
    target: str


@dataclass
class StoryNode:
    id: str  # filename without extension
    filename: str  # relative path like "forest.md"
    title: str
    description: str = ""
    body_markdown: str = ""
    choices: list[Choice] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    inventory_add: list[str] = field(default_factory=list)
    inventory_requires: list[str] = field(default_factory=list)
    ending: bool = False
    image: str = ""  # open-source hero image URL (Unsplash)


FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)", re.DOTALL)


def _parse_simple_yaml(text: str) -> dict:
    """Very small YAML subset parser — no external dep.
    Handles:
      key: value
      key: [a, b, c]
      key: true/false
      choices:
        - text: foo
          target: bar.md
      tags: [x, y]
    """
    data: dict = {}
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        # list item continuation handled separately
        if stripped.startswith("- "):
            # This should be handled by parent key; skip stray
            i += 1
            continue
        if ":" not in line:
            i += 1
            continue
        key, rest = line.split(":", 1)
        key = key.strip()
        rest = rest.strip()
        # choices block
        if key == "choices" and rest == "":
            choices = []
            i += 1
            while i < len(lines):
                l = lines[i]
                if not l.strip():
                    i += 1
                    continue
                # expect "  - text: ..."
                m = re.match(r"\s*-\s*text:\s*(.*)", l)
                if m:
                    ctext = m.group(1).strip().strip('"').strip("'")
                    # next line should be target
                    target = ""
                    if i + 1 < len(lines):
                        nxt = lines[i + 1]
                        m2 = re.match(r"\s*target:\s*(.*)", nxt)
                        if m2:
                            target = m2.group(1).strip().strip('"').strip("'")
                            i += 1
                    choices.append({"text": ctext, "target": target})
                elif re.match(r"\s*\w+:", l):
                    break
                i += 1
            data[key] = choices
            continue
        # inline list
        if rest.startswith("[") and rest.endswith("]"):
            inner = rest[1:-1].strip()
            if not inner:
                data[key] = []
            else:
                items = [x.strip().strip('"').strip("'") for x in inner.split(",")]
                data[key] = [x for x in items if x]
        elif rest.lower() in ("true", "false"):
            data[key] = rest.lower() == "true"
        else:
            # strip quotes
            data[key] = rest.strip('"').strip("'")
        i += 1
    return data


def parse_frontmatter(raw: str):
    m = FRONTMATTER_RE.match(raw)
    if not m:
        return {}, raw
    fm_text, body = m.groups()
    data = _parse_simple_yaml(fm_text)
    return data, body


def load_story_nodes(content_dir: str) -> dict[str, StoryNode]:
    """Walk content_dir recursively, parse .md files into StoryNodes.
    Key is id (path without extension, relative).
    """
    nodes: dict[str, StoryNode] = {}
    for root, _, files in os.walk(content_dir):
        for fname in files:
            if not fname.endswith(".md"):
                continue
            fpath = os.path.join(root, fname)
            rel = os.path.relpath(fpath, content_dir)
            node_id = os.path.splitext(rel)[0].replace(os.sep, "/")
            with open(fpath, encoding="utf-8") as f:
                raw = f.read()
            data, body = parse_frontmatter(raw)
            # fallback title from body
            title = data.get("title")
            if not title:
                # try first H1
                for line in body.split("\n"):
                    if line.startswith("# "):
                        title = line[2:].strip()
                        break
                if not title:
                    title = node_id.replace("_", " ").title()
            choices_raw = data.get("choices", [])
            choices = []
            for c in choices_raw:
                if isinstance(c, dict) and c.get("text") and c.get("target"):
                    # normalize target to id
                    tgt = c["target"]
                    if tgt.endswith(".md"):
                        tgt = tgt[:-3]
                    choices.append(Choice(text=c["text"], target=tgt))
            node = StoryNode(
                id=node_id,
                filename=rel,
                title=title,
                description=data.get("description", ""),
                body_markdown=body.strip(),
                choices=choices,
                tags=data.get("tags", []) if isinstance(data.get("tags"), list) else [],
                inventory_add=data.get("inventory_add", []) if isinstance(data.get("inventory_add"), list) else [],
                inventory_requires=data.get("inventory_requires", []) if isinstance(data.get("inventory_requires"), list) else [],
                ending=bool(data.get("ending", False)),
                image=data.get("image", "") if isinstance(data.get("image"), str) else "",
            )
            nodes[node_id] = node
    return nodes

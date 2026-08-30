# ◈ StoryLoom

**Weave interlinked markdown passages into a playable, GitHub-Pages-ready interactive fiction site.**

StoryLoom is a Python CLI that turns a folder of markdown files (with simple frontmatter) into a dark-fantasy, choice-driven static site — no server, no database. Choices, inventory, localStorage progress, search, and a visual map are all generated offline. Deploy the `docs/` folder to GitHub Pages in one push.

> Built as a personal project blending lessons from a **static site generator** (`markdown → HTML` pipeline, template rendering, static copying) and a **Pygame adventure game** (game state, inventory, progression) — without copying either.

---

## ✨ What it does

- **Markdown + frontmatter** → linked story graph
  ```yaml
  ---
  title: The Archive of Lost Names
  choices:
    - text: Pay the silver coin to learn your name
      target: 14_true_name.md
  tags: [archive, puzzle]
  inventory_requires: [silver-coin]
  ending: false
  ---
  ```
- **Validation** — missing targets, orphan nodes, dead-ends, unobtainable items, cycle checks
- **Static site** — per-passage HTML, inventory gating (locked choices via `localStorage`), visited tracking, reset
- **Map & Search** — auto-generated `map.html` (graph + list) and `search.json` with client-side fuzzy search
- **Deploy-ready** — `docs/` with `.nojekyll`, basepath-aware links, GitHub Actions workflow for Pages

Example story included: **22 passages, 3 endings** (“Unwoven”, “The Music Resumes”, “Keeper”) set around a starlit crossroads, whispering thicket, and obsidian observatory.

---

## 🚀 Quick start

### Clone and run

```bash
git clone https://github.com/your-username/storyloom.git
cd storyloom
python -m venv .venv && source .venv/bin/activate  # optional
pip install -e .

# validate your story graph
python -m storyloom.cli validate

# build to docs/ (for GitHub Pages)
python -m storyloom.cli build --basepath "/"

# or serve locally with live preview
python -m storyloom.cli serve --port 8000
# → http://localhost:8000
```

`build.sh` is a thin wrapper:

```bash
./build.sh "/"          # user/organization page
./build.sh "/storyloom/" # project page (repo name)
```

### Project page vs user page

- User site (`you.github.io`): basepath `/`
- Project site (`you.github.io/storyloom`): basepath `/storyloom/` — pass to `--basepath` or `build.sh`.

---

## 📖 Writing your own story

1. Create markdown in `stories/`:

```bash
python -m storyloom.cli new my_forest --title "My Forest"
# or manually:
mkdir -p stories/my_tale
```

2. Edit frontmatter:

```yaml
---
title: My Forest
description: Where the light is green.
choices:
  - text: Go deeper
    target: deep.md
  - text: Turn back
    target: 01_crossroads.md
tags: [forest, start]
inventory_add: [acorn]
inventory_requires: []
ending: false
---

# My Forest
Body uses **bold**, _italic_, `code`, > quotes, - lists, etc.
```

3. Build:

```bash
python -m storyloom.cli build --content stories/my_tale --output docs
```

Inventory items in `inventory_add` are auto-collected; choices whose target requires items are greyed until collected (stored in `localStorage`).

---

## 🗂 Project layout

```
storyloom/
  storyloom/
    cli.py        # build / validate / serve / new
    parser.py     # frontmatter + node loading (no external deps)
    validator.py  # orphan, dead-end, inventory checks
    generator.py  # HTML rendering, map, search, static copy
    blocks.py / htmlnode.py / textnode.py  # markdown → HTML (from-scratch)
    templates/base.html
    static/style.css + app.js
  stories/example/  # 22 sample passages
  docs/             # generated site (commit for Pages)
  .github/workflows/gh-pages.yml
  build.sh
  pyproject.toml
```

---

## 🧪 Tests

```bash
pip install -e .  # + pytest if not present
pytest -q
```

Covers parser, validator, generator, and markdown pipeline.

---

## 🌐 Deploy to GitHub Pages

1. Push to GitHub (default branch `main`).
2. In repo **Settings → Pages**: Source = **GitHub Actions** (or `Deploy from branch` → `docs/` if not using Actions).
3. The included workflow `.github/workflows/gh-pages.yml` builds with the correct basepath and publishes `docs/` on every push to `main`.

Manual Pages (no Actions):

```bash
python -m storyloom.cli build --basepath "/your-repo/"
git add docs && git commit -m "publish" && git push
# Settings → Pages → Branch: main, Folder: /docs
```

---

## 🛠 Requirements

- Python ≥ 3.10, no runtime dependencies (stdlib only)
- For development: `pytest` (optional)

---

## 📜 License

MIT

---

## Why StoryLoom?

The prompt suggested a text adventure, a site generator, or a CSV game. StoryLoom is all three at once — but as a *generator*: you write declarative markdown, it weaves a playable world. Inventory-gated choices and localStorage progression give it game-like state without a backend, and the map/search make it feel like a real archive, not a toy.

# ◈ StoryLoom — Glass & Starlight

**Weave interlinked markdown passages into a playable, GitHub-Pages-ready interactive fiction site.**

*Glassmorphism · Animated gradients · Open-source fonts & photos · Inventory-gated choices · No server, just static HTML.*

> StoryLoom turns a folder of markdown (with simple YAML frontmatter) into a dark-fantasy, choice-driven site that feels like a game. Built as a personal project blending a **static site generator** (`markdown → HTML` pipeline) and a **Pygame adventure** (inventory, progression) — now with cinematic glass design.

![StoryLoom hero](https://images.unsplash.com/photo-1519681393784-d120267933ba?w=1200&auto=format&fit=crop&q=80)

**Live demo after deploy:** `https://blackjoker.github.io/storyloom/` · **Repo:** `https://github.com/blackjoker/storyloom`

---

## ✨ Highlights

- **Glassmorphism + animated orbs** — `backdrop-filter: blur(18px)`, floating gradient orbs, grain, shimmering `Cormorant Garamond` headings & `Inter` body (all OFL)
- **Cinematic hero images per passage** — curated open-source **Unsplash** photos (`w=1200&auto=format`) with fallback by tag (`forest`, `village`, `archive`…); override via `image:` in frontmatter
- **Animated content** — `IntersectionObserver` reveal, parallax heroes, hover-tilt on glass cards, gradient shift on title, choice hover sheen
- **Markdown + frontmatter → story graph**
  ```yaml
  ---
  title: The Archive of Lost Names
  description: A library where books are blank until you pay.
  image: https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=1200&auto=format&fit=crop&q=80
  choices:
    - text: Pay the silver coin to learn your name
      target: 14_true_name.md
  tags: [archive, puzzle]
  inventory_requires: [silver-coin]
  ending: false
  ---
  ```
- **Game-like state without backend** — `localStorage` inventory auto-collect, locked choices, visited progress bar, reset
- **Validation** — missing targets, orphans, dead-ends, unobtainable items
- **Map & Search** — auto-generated `map.html` (glass grid + thumbnails) + `search.json` client search
- **Deploy-ready** — outputs `docs/` with `.nojekyll`, basepath-aware links, **GitHub Actions** Pages workflow (`blackjoker/storyloom`)

Example bundle: **22 passages, 3 endings** — Starlit Crossroads · Brindle Village · Whispering Thicket · Obsidian Observatory

---

## 🖼 Design credits (open source)

- **Fonts (OFL):** [Inter](https://fonts.google.com/specimen/Inter), [Cormorant Garamond](https://fonts.google.com/specimen/Cormorant+Garamond), [JetBrains Mono](https://fonts.google.com/specimen/JetBrains+Mono) via Google Fonts
- **Photos (Unsplash License — free to use):** 
  - Crossroads/fallback — `photo-1519681393784-d120267933ba`, `photo-1506905925346-21bda4d32df4`
  - Village — `photo-1516483638261-f4dbaf036963`
  - Forest/Thicket — `photo-1448375240586-882707db888b`
  - Observatory — `photo-1531306728370-e2ebd9d7bb99`
  - Inn — `photo-1520250497591-112f2f40a3f4`
  - Archive — `photo-1481627834876-b7833e8f5570`
  - Glade — `photo-1425913397330-cf8af2ff40a1`
  - Hollow/Weaver — `photo-1518709268805-4e9042af9f23`
  - Festival — `photo-1533174072545-7a4b6ad7a6c3`
  - Map header — `photo-1451187580459-43490279c429`
- **Glass CSS** inspired by modern glassmorphism — `backdrop-filter`, `saturate`, soft shadows, no external framework

---

## 🚀 How to run this project

### 1) Clone

```bash
git clone https://github.com/blackjoker/storyloom.git
cd storyloom
```

### 2) Create environment (any Python ≥3.10)

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .                 # installs `storyloom` CLI (no extra deps)
# optional for tests:
pip install pytest
```

### 3) Validate your story

```bash
python -m storyloom.cli validate
# or: python -m storyloom.cli validate --content stories/example
```

### 4) Build the static site

```bash
# for local or user page (blackjoker.github.io)
python -m storyloom.cli build --basepath "/"

# for project page (blackjoker.github.io/storyloom) — auto in Actions
python -m storyloom.cli build --basepath "/storyloom/"
# or via helper:
./build.sh "/storyloom/"
# output → docs/
```

### 5) Run locally (recommended)

```bash
python -m storyloom.cli serve --port 8000
# → http://localhost:8000   (builds then serves docs/)
# Ctrl+C to stop
```

Alternatively serve `docs/` with any static server:

```bash
python -m http.server --directory docs 8000
# or: npx serve docs
```

### 6) Tests

```bash
pytest -q --import-mode=importlib
# 8 tests: parser, validator, blocks, generator (builds to tmp dir)
```

---

## 📖 Writing your own story

```bash
python -m storyloom.cli new my_forest --title "My Forest"
# creates stories/example/my_forest.md
```

Edit frontmatter:

```yaml
---
title: My Forest
description: Where the light is green.
image: https://images.unsplash.com/photo-1448375240586-882707db888b?w=1200&auto=format&fit=crop&q=80
choices:
  - text: Go deeper
    target: deep.md
  - text: Turn back
    target: 01_crossroads.md
tags: [forest, start]
inventory_add: [acorn]
ending: false
---

# My Forest
Use **bold**, _italic_, `code`, > quotes, lists…

- Collections auto-add to inventory
- Choices to nodes requiring `acorn` will show 🔒 until collected
```

Build:

```bash
python -m storyloom.cli build --content stories/my_tale --output docs --basepath "/storyloom/"
```

---

## 🗂 Project layout

```
storyloom/  (repo: blackjoker/storyloom)
  storyloom/
    cli.py | parser.py | validator.py | generator.py
    blocks.py / htmlnode.py / textnode.py   # markdown → HTML (stdlib only)
    templates/base.html  # Google Fonts + glass layout + bg orbs
    static/style.css     # glassmorphism, animated gradients, orbs, reveal
    static/app.js        # inventory, progress bar, IntersectionObserver reveal, parallax, tilt, search, map
  stories/example/  # 22 sample passages (add `image:` to override hero)
  docs/             # generated site (commit for Pages) + .nojekyll
  .github/workflows/gh-pages.yml  # builds with correct basepath for blackjoker/storyloom
  build.sh | pyproject.toml
```

---

## 🌐 Deploy to GitHub Pages (as blackjoker)

**Option A — GitHub Actions (recommended, already wired):**

1. Create repo `blackjoker/storyloom` on GitHub (empty).
2. Push:
   ```bash
   git remote add origin https://github.com/blackjoker/storyloom.git
   git push -u origin main
   ```
3. In **Settings → Pages** → **Build and deployment** → **Source: GitHub Actions**.
4. Push to `main` triggers `.github/workflows/gh-pages.yml` → builds with `BASE=/storyloom/` and deploys `docs/` → `https://blackjoker.github.io/storyloom/`.

**Option B — Manual `docs/` branch:**

```bash
python -m storyloom.cli build --basepath "/storyloom/"
git add docs && git commit -m "publish" && git push
# Settings → Pages → Source: Deploy from branch → Branch: main, Folder: /docs
```

For a user site (`blackjoker.github.io`), use `https://github.com/blackjoker/blackjoker.github.io` and `BASE=/`.

---

## 🛠 Requirements

- Python ≥3.10, no runtime deps (stdlib only)
- Browser with `backdrop-filter` support for full glass effect (fallback is solid translucent)
- Images loaded via CDN — offline dev still works, but heroes show after reconnect

---

## 📜 License

MIT · Photos under [Unsplash License](https://unsplash.com/license) · Fonts OFL

---

## Why StoryLoom?

The prompt suggested a text adventure, a site generator, or a CSV game. StoryLoom is all three at once — but as a *generator*: declarative markdown → playable world. Inventory-gated choices + localStorage give it game state without a backend, glass + motion make it feel like a real archive, not a toy.

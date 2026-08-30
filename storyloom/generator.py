"""Site generator: nodes -> static HTML + search index + map."""

from __future__ import annotations

import json
import os
import shutil

from .blocks import markdown_to_html_node
from .parser import StoryNode, load_story_nodes
from .validator import validate


def _load_template(template_path: str) -> str:
    with open(template_path, encoding="utf-8") as f:
        return f.read()


# Curated open-source Unsplash images (free to use, no attribution required but credited)
# Each URL uses w=1200&auto=format&fit=crop&q=80 for performance
FALLBACK_IMAGES = {
    "crossroads": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1200&auto=format&fit=crop&q=80",
    "village": "https://images.unsplash.com/photo-1516483638261-f4dbaf036963?w=1200&auto=format&fit=crop&q=80",
    "forest": "https://images.unsplash.com/photo-1448375240586-882707db888b?w=1200&auto=format&fit=crop&q=80",
    "thicket": "https://images.unsplash.com/photo-1448375240586-882707db888b?w=1200&auto=format&fit=crop&q=80",
    "observatory": "https://images.unsplash.com/photo-1531306728370-e2ebd9d7bb99?w=1200&auto=format&fit=crop&q=80",
    "inn": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=1200&auto=format&fit=crop&q=80",
    "archive": "https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=1200&auto=format&fit=crop&q=80",
    "glade": "https://images.unsplash.com/photo-1425913397330-cf8af2ff40a1?w=1200&auto=format&fit=crop&q=80",
    "hollow": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=1200&auto=format&fit=crop&q=80",
    "festival": "https://images.unsplash.com/photo-1533174072545-7a4b6ad7a6c3?w=1200&auto=format&fit=crop&q=80",
    "ending": "https://images.unsplash.com/photo-1519681393784-d120267933ba?w=1200&auto=format&fit=crop&q=80",
    "default": "https://images.unsplash.com/photo-1519681393784-d120267933ba?w=1200&auto=format&fit=crop&q=80",
}

def _image_for_node(node: StoryNode) -> str:
    if node.image:
        return node.image
    # try id substring
    nid = node.id.lower()
    for key, url in FALLBACK_IMAGES.items():
        if key in nid:
            return url
    # try tags
    for tag in node.tags:
        if tag.lower() in FALLBACK_IMAGES:
            return FALLBACK_IMAGES[tag.lower()]
    if node.ending:
        return FALLBACK_IMAGES["ending"]
    return FALLBACK_IMAGES["default"]


def _render_node(node: StoryNode, nodes: dict[str, StoryNode], template: str, basepath: str) -> str:
    # markdown body to html
    html_body = markdown_to_html_node(node.body_markdown).to_html() if node.body_markdown else "<p><em>No content</em></p>"

    hero_img = _image_for_node(node)

    # choices html
    choices_html = ""
    if node.choices:
        choices_html += '<nav class="choices">\n<h3>✦ Choose your thread</h3>\n<ul>\n'
        for ch in node.choices:
            target_html = ch.target + ".html"
            target_node = nodes.get(ch.target)
            reqs = target_node.inventory_requires if target_node else []
            req_attr = f' data-requires="{",".join(reqs)}"' if reqs else ""
            # arrow icon
            choices_html += f'  <li><a class="choice-link" href="{target_html}"{req_attr}><span class="choice-arrow">→</span> {ch.text}</a></li>\n'
        choices_html += "</ul>\n</nav>\n"
    elif node.ending:
        choices_html = '<div class="ending glass"><p>★ <strong>Ending reached</strong> — <a href="index.html">Restart</a> · <a href="map.html">View Map</a></p></div>'
    else:
        choices_html = '<div class="deadend glass"><p><em>Dead end.</em> <a href="index.html">Restart</a></p></div>'

    # inventory badge
    inv_html = ""
    if node.inventory_add:
        inv_html = '<div class="inventory-add">✦ You obtained: ' + ", ".join(f"<span class='inv'>{x}</span>" for x in node.inventory_add) + "</div>"
    if node.inventory_requires:
        inv_html += '<div class="inventory-req">Requires: ' + ", ".join(f"<span class='inv req'>{x}</span>" for x in node.inventory_requires) + "</div>"

    tags_html = ""
    if node.tags:
        tags_html = " ".join(f'<span class="tag">{t}</span>' for t in node.tags)

    content = f"""
<article class="passage reveal">
  <div class="passage-hero">
    <img src="{hero_img}" alt="{node.title}" loading="lazy" />
    <div class="hero-overlay"></div>
    <div class="hero-caption">
      <div class="hero-tags">{tags_html}</div>
      <h1 class="hero-title">{node.title}</h1>
      <p class="hero-desc">{node.description}</p>
    </div>
  </div>
  <div class="passage-body">
    <header class="passage-header">
      {inv_html}
    </header>
    <div class="prose">{html_body}</div>
    {choices_html}
  </div>
</article>
"""
    # replace placeholders
    out = template.replace("{{ Title }}", node.title + " — StoryLoom")
    out = out.replace("{{ Content }}", content)
    # graph link for map
    out = out.replace("{{ NodeId }}", node.id)
    # basepath fix
    out = out.replace('href="/', f'href="{basepath}')
    out = out.replace('src="/', f'src="{basepath}')
    return out


def _generate_map_page(nodes: dict[str, StoryNode], template: str, basepath: str) -> str:
    graph = {
        nid: {"title": n.title, "choices": [{"text": c.text, "target": c.target} for c in n.choices], "ending": n.ending, "tags": n.tags}
        for nid, n in nodes.items()
    }
    graph_json = json.dumps(graph, indent=2)

    content = f"""
<div class="page-hero reveal">
  <div class="page-hero-bg" style="background-image:url('https://images.unsplash.com/photo-1451187580459-43490279c429?w=1600&auto=format&fit=crop&q=80')"></div>
  <div class="page-hero-overlay"></div>
  <div class="page-hero-content">
    <h1>Cartography of Threads</h1>
    <p class="subtitle">{len(nodes)} passages · {sum(len(n.choices) for n in nodes.values())} choices · {sum(1 for n in nodes.values() if n.ending)} endings</p>
  </div>
</div>
<div class="glass map-intro reveal">
  <p>Every passage is a knot. Every choice, a thread. Explore the weave — endings glow amber.</p>
</div>
<div id="map-container" class="reveal"></div>
<script type="application/json" id="graph-data">{graph_json}</script>
<div class="node-list reveal">
<h2>All Passages</h2>
<ul>
"""
    for nid, node in sorted(nodes.items()):
        ending_badge = ' <span class="badge ending-badge">ENDING</span>' if node.ending else ""
        thumb = _image_for_node(node)
        content += f'<li class="map-list-item"><img class="map-thumb" src="{thumb}" alt="" loading="lazy" /><div><a href="{nid}.html">{node.title}</a> <code>{nid}</code>{ending_badge} — {len(node.choices)} choices<br><small>{node.description}</small></div></li>\n'
    content += "</ul></div>"

    out = template.replace("{{ Title }}", "Map — StoryLoom")
    out = out.replace("{{ Content }}", content)
    out = out.replace("{{ NodeId }}", "map")
    out = out.replace('href="/', f'href="{basepath}')
    out = out.replace('src="/', f'src="{basepath}')
    return out


def _generate_index_page(nodes: dict[str, StoryNode], template: str, basepath: str) -> str:
    # Find start nodes
    starts = [n for n in nodes.values() if "start" in n.tags]
    if not starts:
        # fallback: nodes with no incoming
        incoming = {nid: 0 for nid in nodes}
        for n in nodes.values():
            for c in n.choices:
                if c.target in incoming:
                    incoming[c.target] += 1
        starts = [nodes[nid] for nid, cnt in incoming.items() if cnt == 0]
        if not starts:
            starts = list(nodes.values())[:1]
    content = """
<div class="hero-landing reveal">
  <div class="hero-bg" style="background-image:url('https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=1600&auto=format&fit=crop&q=80')"></div>
  <div class="hero-overlay"></div>
  <div class="hero-content">
    <div class="eyebrow">INTERACTIVE FICTION · OPEN SOURCE</div>
    <h1 class="gradient-text">StoryLoom</h1>
    <p class="hero-subtitle">Weave markdown into worlds. Three roads, one loom, infinite threads — choose your path where every choice remembers you.</p>
    <div class="hero-actions">
      <a class="btn primary" href="{start}.html">▶ Begin Journey</a>
      <a class="btn glass" href="map.html">🗺 View Map</a>
    </div>
    <div class="hero-meta">Built with glass, starlight, and <a href="https://github.com/blackjoker/storyloom">open-source</a> · Images by Unsplash</div>
  </div>
</div>
<div class="stats glass reveal">
  <div class="stat"><strong>{nodes}</strong><span>passages</span></div>
  <div class="stat"><strong>{choices}</strong><span>choices</span></div>
  <div class="stat"><strong>{endings}</strong><span>endings</span></div>
</div>
<div class="start-section reveal">
<h2>Start Here</h2>
<ul class="start-list">
{starts_list}
</ul>
</div>
<div class="search-box glass reveal">
  <h3>Search the Loom</h3>
  <input id="search" placeholder="Search passages, tags, lore…" />
  <ul id="search-results"></ul>
</div>
<div class="feature-grid reveal">
  <div class="feature glass"><h4>📜 Markdown → Myth</h4><p>Write frontmatter + prose. StoryLoom weaves it into a playable site — no server.</p></div>
  <div class="feature glass"><h4>🧭 Inventory & Memory</h4><p>Items gate choices. Visits persist in localStorage. Progress is yours alone.</p></div>
  <div class="feature glass"><h4>🗺 Living Map</h4><p>Auto-generated cartography shows every thread and ending at a glance.</p></div>
</div>
""".format(
        start=starts[0].id if starts else "index",
        nodes=len(nodes),
        choices=sum(len(n.choices) for n in nodes.values()),
        endings=sum(1 for n in nodes.values() if n.ending),
        starts_list="\n".join(f'<li class="start-card glass"><img src="{_image_for_node(s)}" alt="" loading="lazy"/><div><a href="{s.id}.html">{s.title}</a><p>{s.description or "No description"}</p></div></li>' for s in starts),
    )

    out = template.replace("{{ Title }}", "StoryLoom — Interactive Fiction")
    out = out.replace("{{ Content }}", content)
    out = out.replace("{{ NodeId }}", "index")
    out = out.replace('href="/', f'href="{basepath}')
    out = out.replace('src="/', f'src="{basepath}')
    return out


def _write_search_index(nodes: dict[str, StoryNode], dest_dir: str):
    index = []
    for nid, n in nodes.items():
        index.append(
            {
                "id": nid,
                "title": n.title,
                "description": n.description,
                "tags": n.tags,
                "body": n.body_markdown[:400],
                "ending": n.ending,
            }
        )
    with open(os.path.join(dest_dir, "search.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2)
    with open(os.path.join(dest_dir, "graph.json"), "w", encoding="utf-8") as f:
        json.dump(
            {nid: {"title": n.title, "choices": [{"text": c.text, "target": c.target} for c in n.choices]} for nid, n in nodes.items()},
            f,
            indent=2,
        )


def copy_static(src: str, dest: str):
    if not os.path.exists(src):
        return
    for root, dirs, files in os.walk(src):
        rel = os.path.relpath(root, src)
        dest_root = os.path.join(dest, rel) if rel != "." else dest
        os.makedirs(dest_root, exist_ok=True)
        for fname in files:
            shutil.copy(os.path.join(root, fname), os.path.join(dest_root, fname))


def build(content_dir: str = "stories/example", template_path: str = "storyloom/templates/base.html", output_dir: str = "docs", basepath: str = "/", static_dir: str = "storyloom/static") -> dict:
    os.makedirs(output_dir, exist_ok=True)
    # load nodes
    nodes = load_story_nodes(content_dir)
    msgs = validate(nodes)
    for m in msgs:
        print(f"[validate] {m}")

    template = _load_template(template_path)

    # clean output but keep .git / .nojekyll etc? simple: remove html/json but keep output_dir
    for item in os.listdir(output_dir):
        p = os.path.join(output_dir, item)
        if item in (".git", ".nojekyll", "CNAME"):
            continue
        if os.path.isfile(p):
            os.remove(p)
        elif os.path.isdir(p):
            shutil.rmtree(p)

    # generate each node
    for nid, node in nodes.items():
        html = _render_node(node, nodes, template, basepath)
        out_path = os.path.join(output_dir, nid + ".html")
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html)

    # map.html
    with open(os.path.join(output_dir, "map.html"), "w", encoding="utf-8") as f:
        f.write(_generate_map_page(nodes, template, basepath))
    # index.html
    with open(os.path.join(output_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(_generate_index_page(nodes, template, basepath))

    # static
    copy_static(static_dir, output_dir)
    # search index
    _write_search_index(nodes, output_dir)

    # Ensure .nojekyll for GitHub Pages
    open(os.path.join(output_dir, ".nojekyll"), "w").close()

    stats = {"nodes": len(nodes), "messages": msgs}
    print(f"Built {len(nodes)} passages -> {output_dir}/")
    return stats

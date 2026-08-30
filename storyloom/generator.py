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


def _render_node(node: StoryNode, nodes: dict[str, StoryNode], template: str, basepath: str) -> str:
    # markdown body to html
    html_body = markdown_to_html_node(node.body_markdown).to_html() if node.body_markdown else "<p><em>No content</em></p>"

    # choices html
    choices_html = ""
    if node.choices:
        choices_html += '<nav class="choices">\n<h3>What do you do?</h3>\n<ul>\n'
        for ch in node.choices:
            target_html = ch.target + ".html"
            # check if requires inventory
            target_node = nodes.get(ch.target)
            reqs = target_node.inventory_requires if target_node else []
            req_attr = f' data-requires="{",".join(reqs)}"' if reqs else ""
            choices_html += f'  <li><a class="choice-link" href="{target_html}"{req_attr}>{ch.text}</a></li>\n'
        choices_html += "</ul>\n</nav>\n"
    elif node.ending:
        choices_html = '<div class="ending"><p>★ <strong>Ending reached</strong> — <a href="index.html">Restart</a> · <a href="map.html">View Map</a></p></div>'
    else:
        choices_html = '<div class="deadend"><p><em>Dead end.</em> <a href="index.html">Restart</a></p></div>'

    # inventory badge
    inv_html = ""
    if node.inventory_add:
        inv_html = '<div class="inventory-add">You obtained: ' + ", ".join(f"<span class='inv'>{x}</span>" for x in node.inventory_add) + "</div>"
    if node.inventory_requires:
        inv_html += '<div class="inventory-req">Requires: ' + ", ".join(f"<span class='inv req'>{x}</span>" for x in node.inventory_requires) + "</div>"

    tags_html = ""
    if node.tags:
        tags_html = " ".join(f'<span class="tag">{t}</span>' for t in node.tags)

    content = f"""
<article class="passage">
  <header class="passage-header">
    <h1>{node.title}</h1>
    <div class="meta">{tags_html}</div>
    {inv_html}
  </header>
  <div class="prose">{html_body}</div>
  {choices_html}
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
    # Build SVG + list
    # Simple layout: radial or list; we generate a SVG with nodes as boxes
    # For simplicity, use a vertical list + SVG edges
    # Compute nodes JSON for JS graph
    graph = {
        nid: {"title": n.title, "choices": [{"text": c.text, "target": c.target} for c in n.choices], "ending": n.ending, "tags": n.tags}
        for nid, n in nodes.items()
    }
    graph_json = json.dumps(graph, indent=2)

    # Build map content with interactive SVG via JS
    content = f"""
<h1>Story Map</h1>
<p class="subtitle">{len(nodes)} passages · {sum(len(n.choices) for n in nodes.values())} choices</p>
<div id="map-container"></div>
<script type="application/json" id="graph-data">{graph_json}</script>
<div class="node-list">
<h2>All Passages</h2>
<ul>
"""
    for nid, node in sorted(nodes.items()):
        ending_badge = ' <span class="badge ending-badge">ENDING</span>' if node.ending else ""
        content += f'<li><a href="{nid}.html">{node.title}</a> <code>{nid}</code>{ending_badge} — {len(node.choices)} choices</li>\n'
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
<div class="hero">
  <h1>StoryLoom</h1>
  <p>An interactive fiction woven from markdown. Choose your path — every choice matters.</p>
  <div class="hero-actions">
    <a class="btn primary" href="{start}.html">▶ Begin Journey</a>
    <a class="btn" href="map.html">🗺 View Map</a>
  </div>
</div>
<div class="stats">
  <div class="stat"><strong>{nodes}</strong> passages</div>
  <div class="stat"><strong>{choices}</strong> choices</div>
  <div class="stat"><strong>{endings}</strong> endings</div>
</div>
<h2>Start Here</h2>
<ul>
{starts_list}
</ul>
<div class="search-box">
  <input id="search" placeholder="Search passages…" />
  <ul id="search-results"></ul>
</div>
""".format(
        start=starts[0].id if starts else "index",
        nodes=len(nodes),
        choices=sum(len(n.choices) for n in nodes.values()),
        endings=sum(1 for n in nodes.values() if n.ending),
        starts_list="\n".join(f'<li><a href="{s.id}.html">{s.title}</a> — {s.description or "No description"}</li>' for s in starts),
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

"""CLI for StoryLoom."""

import argparse
import http.server
import os
import socketserver
import sys
import textwrap

from .generator import build
from .parser import load_story_nodes
from .validator import validate, graph_info


def cmd_build(args):
    basepath = args.basepath
    if not basepath.endswith("/"):
        basepath += "/"
    # allow palette like /storyloom/
    stats = build(
        content_dir=args.content,
        template_path=args.template,
        output_dir=args.output,
        basepath=basepath,
        static_dir=args.static,
    )
    if stats["messages"]:
        print("\nValidation notes:")
        for m in stats["messages"]:
            print(" -", m)
    print(f"\n✓ Built {stats['nodes']} passages to {args.output}/")


def cmd_validate(args):
    nodes = load_story_nodes(args.content)
    msgs = validate(nodes)
    info = graph_info(nodes)
    print(f"Nodes: {info['node_count']}, Endings: {info['ending_count']}, Choices: {info['choice_count']}")
    print(f"Tags: {', '.join(info['tags']) if info['tags'] else '(none)'}")
    if not msgs:
        print("✓ No issues found.")
    else:
        for m in msgs:
            print("-", m)
        # exit non-zero if errors (choices to missing targets)
        errors = [m for m in msgs if "missing target" in m or "No story" in m]
        if errors:
            sys.exit(1)


def cmd_serve(args):
    # build first
    build(
        content_dir=args.content,
        template_path=args.template,
        output_dir=args.output,
        basepath="/",
        static_dir=args.static,
    )
    os.chdir(args.output)
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", args.port), handler) as httpd:
        print(f"Serving {args.output}/ at http://localhost:{args.port}  (Ctrl+C to stop)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")


def cmd_new(args):
    # scaffold a new passage
    os.makedirs(args.content, exist_ok=True)
    slug = args.slug.strip().replace(" ", "_")
    if not slug.endswith(".md"):
        slug += ".md"
    path = os.path.join(args.content, slug)
    if os.path.exists(path) and not args.force:
        print(f"Refusing to overwrite existing file: {path} (use --force)")
        sys.exit(1)
    title = args.title or slug[:-3].replace("_", " ").title()
    template = textwrap.dedent(f"""\
    ---
    title: {title}
    description: A new passage awaits description.
    choices:
      - text: Return to the crossroads
        target: 01_crossroads
    tags: [new]
    ---

    # {title}

    Write your story here. Use **bold**, _italic_, `code`, [links](...), and blockquotes.

    > Every passage is a choice waiting to be woven.

    - Choice one leads somewhere
    - Choice two leads elsewhere

    Remember to add `inventory_add` or `ending: true` in frontmatter as needed.
    """)
    with open(path, "w", encoding="utf-8") as f:
        f.write(template)
    print(f"Created {path}")


def main():
    p = argparse.ArgumentParser(prog="storyloom", description="Weave markdown into playable hypertext fiction.")
    sub = p.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build", help="Build static site")
    b.add_argument("--content", default="stories/example", help="Story markdown directory")
    b.add_argument("--template", default="storyloom/templates/base.html")
    b.add_argument("--output", default="docs", help="Output directory (for GitHub Pages)")
    b.add_argument("--basepath", default="/", help="Base path for absolute links (use /repo-name/ for GH Pages)")
    b.add_argument("--static", default="storyloom/static")
    b.set_defaults(func=cmd_build)

    v = sub.add_parser("validate", help="Validate story graph")
    v.add_argument("--content", default="stories/example")
    v.set_defaults(func=cmd_validate)

    s = sub.add_parser("serve", help="Build and serve locally")
    s.add_argument("--content", default="stories/example")
    s.add_argument("--template", default="storyloom/templates/base.html")
    s.add_argument("--output", default="docs")
    s.add_argument("--static", default="storyloom/static")
    s.add_argument("--port", type=int, default=8000)
    s.set_defaults(func=cmd_serve)

    n = sub.add_parser("new", help="Scaffold a new passage")
    n.add_argument("slug", help="Filename slug, e.g. my_passage")
    n.add_argument("--title", help="Title for frontmatter")
    n.add_argument("--content", default="stories/example")
    n.add_argument("--force", action="store_true")
    n.set_defaults(func=cmd_new)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

from storyloom.parser import _parse_simple_yaml, parse_frontmatter, load_story_nodes


def test_parse_simple_yaml_choices():
    yaml = """
title: Foo
choices:
  - text: Go north
    target: north.md
  - text: Go south
    target: south.md
tags: [start, forest]
ending: false
"""
    d = _parse_simple_yaml(yaml)
    assert d["title"] == "Foo"
    assert len(d["choices"]) == 2
    assert d["choices"][0]["text"] == "Go north"
    assert d["tags"] == ["start", "forest"]
    assert d["ending"] is False


def test_parse_frontmatter(tmp_path):
    raw = """---
title: Hello
description: hi
---
# Body
hello world
"""
    data, body = parse_frontmatter(raw)
    assert data["title"] == "Hello"
    assert "hello world" in body


def test_load_nodes(tmp_path):
    d = tmp_path / "content"
    d.mkdir()
    (d / "a.md").write_text("""---
title: A
choices:
  - text: to B
    target: b.md
---
# A
body
""")
    (d / "b.md").write_text("# B\nno frontmatter")
    nodes = load_story_nodes(str(d))
    assert "a" in nodes
    assert "b" in nodes
    assert nodes["a"].title == "A"
    assert len(nodes["a"].choices) == 1
    assert nodes["b"].choices == []

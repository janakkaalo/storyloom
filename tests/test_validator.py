from storyloom.parser import StoryNode, Choice
from storyloom.validator import validate


def test_missing_target():
    nodes = {
        "a": StoryNode(id="a", filename="a.md", title="A", choices=[Choice("go", "missing")]),
        "b": StoryNode(id="b", filename="b.md", title="B"),
    }
    msgs = validate(nodes)
    assert any("missing target" in m for m in msgs)


def test_orphan_and_dead_end():
    nodes = {
        "a": StoryNode(id="a", filename="a.md", title="A", choices=[Choice("to b", "b")], tags=["start"]),
        "b": StoryNode(id="b", filename="b.md", title="B", ending=True),
        "orphan": StoryNode(id="orphan", filename="orphan.md", title="Orphan"),
    }
    msgs = validate(nodes)
    assert any("Orphan" in m for m in msgs)
    assert any("Dead end" in m for m in msgs)


def test_inventory_warning():
    nodes = {
        "a": StoryNode(id="a", filename="a.md", title="A", choices=[Choice("to b", "b")]),
        "b": StoryNode(id="b", filename="b.md", title="B", inventory_requires=["never-added"]),
    }
    msgs = validate(nodes)
    assert any("never added" in m for m in msgs)

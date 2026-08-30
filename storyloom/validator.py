"""Graph validation for story nodes."""

from __future__ import annotations

from .parser import StoryNode


def validate(nodes: dict[str, StoryNode]) -> list[str]:
    errors: list[str] = []
    warnings: list[str] = []

    if not nodes:
        errors.append("No story nodes found (empty content directory)")
        return errors

    # Check targets exist
    for nid, node in nodes.items():
        for ch in node.choices:
            if ch.target not in nodes:
                errors.append(f"Node '{nid}' choice '{ch.text}' -> missing target '{ch.target}'")

    # Find unreachable nodes via BFS from start nodes
    # start = nodes with tag 'start' or with no incoming edges
    incoming = {nid: 0 for nid in nodes}
    for node in nodes.values():
        for ch in node.choices:
            if ch.target in incoming:
                incoming[ch.target] += 1

    start_candidates = [nid for nid, n in nodes.items() if "start" in n.tags]
    if not start_candidates:
        # pick nodes with 0 incoming
        start_candidates = [nid for nid, cnt in incoming.items() if cnt == 0]
        if not start_candidates:
            start_candidates = [list(nodes.keys())[0]]

    visited = set()
    stack = list(start_candidates)
    while stack:
        cur = stack.pop()
        if cur in visited:
            continue
        visited.add(cur)
        node = nodes.get(cur)
        if not node:
            continue
        for ch in node.choices:
            if ch.target not in visited:
                stack.append(ch.target)

    for nid in nodes:
        if nid not in visited:
            warnings.append(f"Orphan/unreachable node: '{nid}'")

    # Dead ends: non-ending nodes with no choices
    for nid, node in nodes.items():
        if not node.choices and not node.ending:
            warnings.append(f"Dead end (no choices, not marked ending): '{nid}'")

    # Detect inventory items that are required but never added
    all_adds = set()
    for n in nodes.values():
        all_adds.update(n.inventory_add)
    for nid, n in nodes.items():
        for req in n.inventory_requires:
            if req not in all_adds:
                warnings.append(f"Node '{nid}' requires item '{req}' which is never added")

    return errors + warnings


def graph_info(nodes: dict[str, StoryNode]) -> dict:
    return {
        "node_count": len(nodes),
        "ending_count": sum(1 for n in nodes.values() if n.ending),
        "choice_count": sum(len(n.choices) for n in nodes.values()),
        "tags": sorted({t for n in nodes.values() for t in n.tags}),
    }

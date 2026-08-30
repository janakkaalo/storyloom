"""Block-level markdown → HTML."""

from enum import Enum

from .htmlnode import LeafNode, ParentNode
from .textnode import text_to_textnodes, text_node_to_html_node


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def markdown_to_blocks(markdown: str):
    blocks = []
    for block in markdown.split("\n\n"):
        s = block.strip()
        if s:
            blocks.append(s)
    return blocks


def block_to_block_type(block: str) -> BlockType:
    if block.startswith("#"):
        for i in range(1, 7):
            if block.startswith("#" * i + " "):
                return BlockType.HEADING
        return BlockType.PARAGRAPH
    if block.startswith("```"):
        return BlockType.CODE
    lines = block.split("\n")
    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE
    if all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST
    if all(line.startswith(f"{i}. ") for i, line in enumerate(lines, start=1)):
        return BlockType.ORDERED_LIST
    return BlockType.PARAGRAPH


def text_to_children(text: str):
    return [text_node_to_html_node(n) for n in text_to_textnodes(text)]


def markdown_to_html_node(markdown: str) -> ParentNode:
    blocks = markdown_to_blocks(markdown)
    children = []
    for block in blocks:
        bt = block_to_block_type(block)
        if bt == BlockType.PARAGRAPH:
            text = " ".join(block.split("\n"))
            node = ParentNode("p", None, text_to_children(text))
        elif bt == BlockType.HEADING:
            level = 0
            for i in range(1, 7):
                if block.startswith("#" * i + " "):
                    level = i
                    break
            text = block[level + 1 :]
            node = ParentNode(f"h{level}", None, text_to_children(text))
        elif bt == BlockType.CODE:
            code_text = block[3:-3].strip("\n")
            code_node = LeafNode("code", code_text + "\n")
            node = ParentNode("pre", None, [code_node])
        elif bt == BlockType.QUOTE:
            lines = [line[1:].strip() for line in block.split("\n")]
            text = " ".join(lines)
            node = ParentNode("blockquote", None, text_to_children(text))
        elif bt == BlockType.UNORDERED_LIST:
            items = [ParentNode("li", None, text_to_children(line[2:])) for line in block.split("\n")]
            node = ParentNode("ul", None, items)
        elif bt == BlockType.ORDERED_LIST:
            items = []
            for line in block.split("\n"):
                content = line.split(". ", 1)[1]
                items.append(ParentNode("li", None, text_to_children(content)))
            node = ParentNode("ol", None, items)
        children.append(node)
    return ParentNode("div", None, children)


def extract_title(markdown: str) -> str:
    for line in markdown.split("\n"):
        if line.startswith("# "):
            return line[2:].strip()
    # fallback: first non-empty line
    for line in markdown.split("\n"):
        s = line.strip()
        if s:
            return s[:60]
    return "Untitled"

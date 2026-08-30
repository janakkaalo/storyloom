"""Minimal HTML node tree — inspired by static-site-generator, extended."""

from __future__ import annotations


class HTMLNode:
    def __init__(self, tag=None, value=None, children=None, props=None):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def props_to_html(self) -> str:
        if not self.props:
            return ""
        return "".join(f' {k}="{v}"' for k, v in self.props.items())

    def to_html(self) -> str:
        raise NotImplementedError


class LeafNode(HTMLNode):
    def to_html(self) -> str:
        if self.value is None:
            raise ValueError("LeafNode requires value")
        if self.tag is None:
            return self.value
        if self.tag == "img":
            return f"<{self.tag}{self.props_to_html()} />"
        return f"<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>"


class ParentNode(HTMLNode):
    def to_html(self) -> str:
        if self.tag is None:
            raise ValueError("ParentNode requires tag")
        if not self.children:
            raise ValueError("ParentNode requires children")
        inner = "".join(c.to_html() for c in self.children)
        return f"<{self.tag}{self.props_to_html()}>{inner}</{self.tag}>"

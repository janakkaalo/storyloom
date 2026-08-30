from storyloom.blocks import markdown_to_html_node


def test_markdown_to_html():
    md = "# Hello\n\nThis is **bold** and _italic_."
    node = markdown_to_html_node(md)
    html = node.to_html()
    assert "<h1>" in html
    assert "<b>bold</b>" in html
    assert "<i>italic</i>" in html

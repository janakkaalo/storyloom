import pathlib
from storyloom.generator import build

ROOT = pathlib.Path(__file__).parent.parent


def test_build_generates_site(tmp_path):
    # Use example story
    out = tmp_path / "docs"
    stats = build(
        content_dir=str(ROOT / "stories/example"),
        template_path=str(ROOT / "storyloom/templates/base.html"),
        output_dir=str(out),
        basepath="/",
        static_dir=str(ROOT / "storyloom/static"),
    )
    assert stats["nodes"] >= 10
    assert (out / "index.html").exists()
    assert (out / "map.html").exists()
    assert (out / "search.json").exists()
    assert (out / "style.css").exists()
    # a known node
    assert (out / "01_crossroads.html").exists()
    html = (out / "01_crossroads.html").read_text()
    assert "Starlit Crossroads" in html

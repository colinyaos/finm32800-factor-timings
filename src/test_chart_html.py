import base64
import re

import pytest

import chart_html

# The smallest valid PNG: one transparent pixel
TINY_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)


def test_png_to_html_embeds_the_image(tmp_path):
    png = tmp_path / "chart.png"
    png.write_bytes(TINY_PNG)
    out = chart_html.png_to_html(png, tmp_path / "chart.html", "Figure <1> & co")

    page = out.read_text(encoding="utf-8")
    assert page.startswith("<!DOCTYPE html>")
    # The image is inline, so the one file ChartBook copies is self-contained
    data = re.search(r'src="data:image/png;base64,([^"]+)"', page).group(1)
    assert base64.b64decode(data) == TINY_PNG
    # The title is escaped
    assert "<title>Figure &lt;1&gt; &amp; co</title>" in page


def test_png_to_html_rejects_a_non_png(tmp_path):
    fake = tmp_path / "chart.png"
    fake.write_text("<html></html>")
    with pytest.raises(ValueError, match="not a PNG"):
        chart_html.png_to_html(fake, tmp_path / "chart.html", "x")


def test_main_writes_one_page_per_chart(tmp_path):
    for name in ["a", "b"]:
        (tmp_path / f"{name}.png").write_bytes(TINY_PNG)
    chart_html.main(output_dir=tmp_path, charts=["a", "b"])
    assert (tmp_path / "a.html").is_file() and (tmp_path / "b.html").is_file()

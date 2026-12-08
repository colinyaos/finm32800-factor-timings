"""Wrap the pipeline's chart images in self-contained HTML pages for the ChartBook site.

ChartBook shows a chart by copying the file at its ``path`` (``chartbook.toml``)
to ``_static/<pipeline>/<chart>.html`` and embedding that file in an iframe.
It expects an HTML chart, such as a Plotly export. Our figures are matplotlib
PNGs, so a PNG path is copied under a ``.html`` name, and the browser shows
the image's bytes as a page, which is to say nothing.

For each chart this writes ``OUTPUT_DIR/<chart>.html``: one page holding the
PNG inline (base64), so the single file ChartBook copies is all the page
needs. The PNGs stay what the report uses; these pages are only for the site.
"""

import base64
import html
from pathlib import Path

from settings import config

OUTPUT_DIR = config("OUTPUT_DIR")

# The charts declared in chartbook.toml, by the file name of their PNG
CHARTS = [
    "validation_figure",
    "figure1",
    "figure2",
    "extension_ir",
    "extension_real_time",
    "extension_predictors",
    "extension_allocations",
]

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
  html, body {{ margin: 0; padding: 0; background: #ffffff; }}
  img {{ display: block; width: 100%; height: auto; }}
</style>
</head>
<body>
<img alt="{title}" src="data:image/png;base64,{data}">
</body>
</html>
"""


def png_to_html(png_path, html_path, title):
    """Write ``html_path``: a page showing the PNG at ``png_path``, embedded inline."""
    png = Path(png_path).read_bytes()
    if not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"{png_path} is not a PNG file")
    page = PAGE.format(
        title=html.escape(title, quote=True),
        data=base64.b64encode(png).decode("ascii"),
    )
    Path(html_path).write_text(page, encoding="utf-8")
    return Path(html_path)


def main(output_dir=OUTPUT_DIR, charts=CHARTS):
    output_dir = Path(output_dir)
    for name in charts:
        out = png_to_html(output_dir / f"{name}.png", output_dir / f"{name}.html", name)
        print(f"Wrote {out}")


if __name__ == "__main__":
    main()

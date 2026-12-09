"""Build the RunnerForge PWA from the artifact's single HTML file.

Usage: python tools/build.py <artifact.html>
Writes index.html (with manifest link and service-worker registration) and the PNG icons.
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CHROME = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")

MANIFEST = '<link rel="manifest" href="manifest.webmanifest">'
TOUCH_ICON = '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">'
SW_REG = (
    "<script>if('serviceWorker' in navigator)"
    "addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))"
    "</script></body>"
)


def build_html(src: Path) -> None:
    html = src.read_text(encoding="utf-8")
    # Only the page's own <head> counts: scripts may build SVG <title> elements.
    head, sep, rest = html.partition("</head>")
    titles = re.findall(r"<title>[^<]*</title>", head)
    assert sep and len(titles) == 1, "expected exactly one <title> in <head>"
    assert rest.count("</body>") == 1, "</body> not found once"
    # Add only what the page does not already do for itself.
    add = "" if "manifest.webmanifest" in html else MANIFEST
    add += "" if 'rel="apple-touch-icon"' in head else TOUCH_ICON
    head = head.replace(titles[0], titles[0] + add)
    if "serviceWorker.register('sw.js')" not in rest:
        rest = rest.replace("</body>", SW_REG)
    html = head + sep + rest
    (ROOT / "index.html").write_text(html, encoding="utf-8")


def page_logo(src: Path) -> str:
    """Return the SVG the page uses as its tab icon."""
    head = src.read_text(encoding="utf-8").partition("</head>")[0]
    found = re.findall(r'<link rel="icon" href="data:image/svg\+xml,([^"]+)"', head)
    assert len(found) == 1, "expected exactly one SVG tab icon in <head>"
    return unquote(found[0])


def render(svg: str, maskable: bool) -> Image.Image:
    """Render the logo at 1024 px with headless Chrome (minimum window width rules out small sizes)."""
    fill = re.search(r'<rect[^>]*fill="(#[0-9a-fA-F]{3,6})"', svg)
    assert fill, "logo has no background <rect> with a hex fill"
    # Maskable icons are cropped by the phone: full-bleed background, artwork inside the safe zone.
    background, width = (fill.group(1), 840) if maskable else ("transparent", 1024)
    page = (f"<style>html,body{{margin:0;background:{background}}}"
            f"body{{width:1024px;height:1024px;display:grid;place-items:center;overflow:hidden}}"
            f"svg{{width:{width}px;height:{width}px;display:block}}</style>{svg}")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        html, png = Path(tmp, "logo.html"), Path(tmp, "logo.png")
        html.write_text(page, encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--default-background-color=00000000", "--force-device-scale-factor=1",
                        f"--user-data-dir={tmp}/profile", "--window-size=1024,1024",
                        f"--screenshot={png}", html.as_uri()], check=True, capture_output=True, timeout=60)
        with Image.open(png) as img:
            assert img.size == (1024, 1024), f"unexpected render size {img.size}"
            return img.convert("RGB" if maskable else "RGBA")


def build_icons(src: Path) -> None:
    out = ROOT / "icons"
    out.mkdir(exist_ok=True)
    svg = page_logo(src)
    plain, maskable = render(svg, False), render(svg, True)
    for size in (192, 512):
        plain.resize((size, size), Image.LANCZOS).save(out / f"icon-{size}.png")
        maskable.resize((size, size), Image.LANCZOS).save(out / f"maskable-{size}.png")
    maskable.resize((180, 180), Image.LANCZOS).save(out / "apple-touch-icon.png")


if __name__ == "__main__":
    build_html(Path(sys.argv[1]))
    build_icons(Path(sys.argv[1]))
    print("ok")

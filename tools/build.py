"""Build the Plan Runner PWA from the artifact's single HTML file.

Usage: python tools/build.py <artifact.html>
Writes index.html (with manifest link and service-worker registration) and the PNG icons.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASFALTO = (0x1C, 0x22, 0x26)
TARTAN = (0xD2, 0x4A, 0x2B)

HEAD_ADD = (
    '<link rel="manifest" href="manifest.webmanifest">'
    '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">'
)
SW_REG = (
    "<script>if('serviceWorker' in navigator)"
    "addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))"
    "</script></body>"
)


def build_html(src: Path) -> None:
    html = src.read_text(encoding="utf-8")
    assert html.count("<title>Plan Runner</title>") == 1, "title marker not found once"
    assert html.count("</body>") == 1, "</body> not found once"
    html = html.replace("<title>Plan Runner</title>", "<title>Plan Runner</title>" + HEAD_ADD)
    html = html.replace("</body>", SW_REG)
    (ROOT / "index.html").write_text(html, encoding="utf-8")


def icon(size: int, maskable: bool) -> Image.Image:
    """Dark tile with the tartan track ring, drawn at 4x and scaled down for smooth edges."""
    s = size * 4
    img = Image.new("RGB" if maskable else "RGBA", (s, s), ASFALTO if maskable else (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if not maskable:
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=s * 14 // 64, fill=ASFALTO)
    # The 64-unit artwork: track 40x24 at (12,20), stroke 6. Maskable keeps it inside the 80% safe zone.
    k = s / 64 * (0.8 if maskable else 1.0)
    off = (s - 64 * k) / 2
    box = [off + 12 * k, off + 20 * k, off + 52 * k, off + 44 * k]
    d.rounded_rectangle(box, radius=12 * k, outline=TARTAN, width=round(6 * k))
    return img.resize((size, size), Image.LANCZOS)


def build_icons() -> None:
    out = ROOT / "icons"
    out.mkdir(exist_ok=True)
    for size in (192, 512):
        icon(size, False).save(out / f"icon-{size}.png")
        icon(size, True).save(out / f"maskable-{size}.png")
    icon(180, True).save(out / "apple-touch-icon.png")


if __name__ == "__main__":
    build_html(Path(sys.argv[1]))
    build_icons()
    print("ok")

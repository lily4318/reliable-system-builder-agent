"""Pair local reference and delivery PNG screenshots in a self-contained visual review."""
import argparse
from base64 import b64encode
from html import escape
from pathlib import Path
from string import Template
from struct import unpack
from tempfile import TemporaryDirectory
from zlib import crc32


def read_png(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path.name} is not a PNG.")
    pos = 8
    size = None
    has_pixels = False
    while pos + 12 <= len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        kind = data[pos + 4:pos + 8]
        end = pos + 8 + length
        if end + 4 > len(data) or crc32(data[pos + 4:end]) != int.from_bytes(data[end:end + 4], "big"):
            break
        if size is None:
            if kind != b"IHDR" or length != 13:
                break
            size = unpack(">II", data[pos + 8:pos + 16])
            if not all(size):
                break
        if kind == b"IDAT" and length:
            has_pixels = True
        if kind == b"IEND":
            if length == 0 and has_pixels and end + 4 == len(data):
                return size, b64encode(data).decode("ascii")
            break
        pos = end + 4
    raise ValueError(f"{path.name} has an incomplete or invalid PNG structure.")


def pair(label, reference, delivery):
    before, after = read_png(reference), read_png(delivery)
    if before[0][0] != after[0][0]:
        raise ValueError(f"{label}: screenshot pixel widths differ. Recapture at the same viewport and scale.")
    figures = []
    for source, ((width, height), encoded) in zip(("參考", "交付"), (before, after)):
        figures.append(
            f'<figure><figcaption>{source} · {width} × {height} px</figcaption>'
            f'<img alt="{label}{source}截圖" width="{width}" height="{height}" '
            f'src="data:image/png;base64,{encoded}"></figure>'
        )
    return f'<section><h2>{label}</h2><div class="pair">{"".join(figures)}</div></section>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for device in ("desktop", "mobile"):
        parser.add_argument(f"--{device}", nargs=2, type=Path, required=True,
                            metavar=("REFERENCE.png", "DELIVERY.png"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--title", default="頁面比對", help="Report title")
    parser.add_argument("--finding", action="append", default=[],
                        help="An observation already checked by the reviewer. Repeat for multiple observations.")
    args = parser.parse_args()
    try:
        dest = args.output.resolve()
        if dest.suffix.lower() not in (".html", ".htm") or any(
                dest == p.resolve() for p in (*args.desktop, *args.mobile)):
            raise ValueError("Choose an HTML output distinct from the screenshots.")
        desktop = pair("桌面", *args.desktop)
        mobile = pair("手機", *args.mobile)
        if not args.title.strip():
            raise ValueError("Provide a report title.")
        items = "".join(f"<li>{escape(note)}</li>" for note in args.finding if note.strip())
        findings = f"<aside><h2>實際核對結果</h2><ul>{items}</ul></aside>" if items else ""
        layout = Template("""<!doctype html>
<html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>$title</title><style>
*{box-sizing:border-box}body{margin:0 auto;max-width:96rem;padding:clamp(1rem,3vw,2.5rem);font:1rem/1.55 "Source Sans 3","Microsoft JhengHei",sans-serif;color:#203638;background:#f4f4ee}
h1,h2{font-family:"Spectral","PMingLiU",serif}section{margin:2rem 0}.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem;align-items:start}
figure{margin:0;min-width:0}figcaption{padding:.5rem 0;font-weight:600}img{width:100%;height:auto;display:block;border:1px solid #a3b4ae}
aside{max-width:66rem;padding:1rem 1.25rem;background:white;border-left:.3rem solid #36726f;overflow-wrap:anywhere}aside h2{margin:.1rem 0}li+li{margin-top:.3rem}
@media(max-width:44rem){.pair{gap:.4rem}figcaption{font-size:.875rem}}
</style><main><h1>$title</h1>$findings$desktop$mobile</main></html>
""")
        doc = layout.substitute(title=escape(args.title), findings=findings, desktop=desktop, mobile=mobile)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=dest.parent) as folder:
            staged = Path(folder) / "review.html"
            staged.write_bytes(doc.encode("utf-8"))
            staged.replace(dest)
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()

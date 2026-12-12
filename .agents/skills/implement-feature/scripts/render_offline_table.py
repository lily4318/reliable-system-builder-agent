"""Build a self-contained Traditional Chinese reading page from an approved CSV."""
import argparse
import csv
from html import escape
from pathlib import Path
from string import Template
from tempfile import TemporaryDirectory


LAYOUT = Path(__file__).resolve().parents[1] / "assets" / "offline-table.html"


def render(source, title):
    if not title.strip():
        raise ValueError("Provide the approved page title.")
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        columns = next(reader, [])
        if not columns or any(not label.strip() for label in columns):
            raise ValueError("Every CSV column needs a heading.")
        labels = [escape(label) for label in columns]
        headings = "".join(f'<th scope="col" id="c{i}">{label}</th>'
                           for i, label in enumerate(labels))
        rows = []
        for values in reader:
            if not values:  # CSV blank line, not a quoted empty cell
                continue
            if len(values) != len(labels):
                raise ValueError(f"CSV record ending on line {reader.line_num} has the wrong column count.")
            cells = "".join(
                f'<td headers="c{i}" data-label="{labels[i]}"><span>{escape(value)}</span></td>'
                for i, value in enumerate(values)
            )
            rows.append(f"        <tr>{cells}</tr>")
    layout = Template(LAYOUT.read_text(encoding="utf-8"))
    return layout.substitute(title=escape(title), headings=headings, rows="\n".join(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        dest = args.output.resolve()
        if dest.suffix.lower() not in (".html", ".htm") or dest in (args.csv.resolve(), LAYOUT.resolve()):
            raise ValueError("Choose an HTML output distinct from the source and template.")
        page = render(args.csv, args.title)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=dest.parent) as folder:
            staged = Path(folder) / "page.html"
            staged.write_bytes(page.encode("utf-8"))
            staged.replace(dest)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()

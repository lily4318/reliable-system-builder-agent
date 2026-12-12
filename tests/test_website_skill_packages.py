"""Acceptance of the catalog-to-website handoff and its offline components."""
from base64 import b64decode
import csv
from html.parser import HTMLParser
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

from src import delivery_routes, team_workbench, workbench_tasks


ROOT = Path(__file__).resolve().parents[1]


class PageContents(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.images = []
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows.append([])
        elif tag in ("th", "td"):
            self.cell = []
        elif tag == "img":
            self.images.append(dict(attrs)["src"])

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("th", "td"):
            self.rows[-1].append("".join(self.cell))
            self.cell = None


def png(width, height, grey):
    def chunk(kind, body):
        return (struct.pack(">I", len(body)) + kind + body
                + struct.pack(">I", zlib.crc32(kind + body)))
    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    lines = (b"\0" + bytes([grey]) * width) * height
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(lines)) + chunk(b"IEND", b""))


class WebsiteSkillPackagesTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.catalog = team_workbench.catalog()

    def tool(self, skill, filename):
        match, = [r for r in self.catalog[skill]["resources"]
                  if r["kind"] == "tool" and Path(r["path"]).name == filename]
        return ROOT / match["path"]

    def run_tool(self, script, *args, expect_success=True):
        result = subprocess.run([sys.executable, "-X", "utf8", str(script), *map(str, args)],
                                cwd=self.work, capture_output=True, timeout=20)
        self.assertEqual(result.returncode == 0, expect_success, result.stderr)
        return result

    def test_resources_reachable_from_route_and_role_context(self):
        for skill in self.catalog.values():
            resources = skill["resources"]
            self.assertTrue(resources, skill["id"])
            self.assertEqual(len({r["path"] for r in resources}), len(resources))
            for item in resources:
                path = (ROOT / item["path"]).resolve()
                self.assertTrue(path.is_relative_to(ROOT) and path.is_file(), item["path"])
                self.assertTrue(item["when"].strip())
                self.assertIn(item["kind"], {"guide", "template", "tool", "example", "asset", "test"})
        workspace = self.work / "workbench"
        delivery_routes.initialize_workspace(workspace, "Synthetic resource handoff")
        snapshot = workbench_tasks.review(workspace)
        for intent in ("做網站", "接預約", "修復", "繼續"):
            route = delivery_routes.route(intent, snapshot)
            self.assertEqual(route["skill_packages"], [self.catalog[k] for k in route["skills"]])
        context = team_workbench.context(workspace, "implement-feature")
        self.assertEqual(context["skill"]["resources"], self.catalog["implement-feature"]["resources"])
        self.assertFalse(context["authorization_granted"])

    def test_offline_page_matches_approved_fields_and_preserves_last_good_output(self):
        source = self.work / "approved.csv"
        valid = [["地點", "時段", "備註"], ["A&B", "09:00", "登記, 入場"],
                 ["<休息區>", "12:00", "兩行\n說明"], ["南側", "17:00", ""]]
        with source.open("w", newline="", encoding="utf-8-sig") as stream:
            csv.writer(stream).writerows(valid)
        target = self.work / "page" / "index.html"
        script = self.tool("implement-feature", "render_offline_table.py")
        args = (source, "--title", "測試清單", "--output", target)
        self.run_tool(script, *args)
        good = target.read_bytes()
        page = PageContents()
        page.feed(good.decode())
        self.assertEqual(page.rows, valid)
        source.write_text("A,B\n1,2,3\n", encoding="utf-8")
        self.run_tool(script, *args, expect_success=False)
        self.assertEqual(target.read_bytes(), good)
        source.write_text("A,B\n", encoding="utf-8")
        self.run_tool(script, *args)
        revised = PageContents()
        revised.feed(target.read_text(encoding="utf-8"))
        self.assertEqual(revised.rows, [["A", "B"]])

    def test_comparison_embeds_each_source_and_rejects_incompatible_inputs(self):
        paths = [self.work / f"view{i}.png" for i in range(4)]
        pictures = [png(8, 2, 12), png(8, 3, 32), png(4, 4, 52), png(4, 2, 72)]
        for path, data in zip(paths, pictures):
            path.write_bytes(data)
        output = self.work / "review.html"
        script = self.tool("test-and-acceptance", "compare_views.py")
        args = ("--desktop", *paths[:2], "--mobile", *paths[2:], "--output", output,
                "--title", "活動 A&B", "--finding", "已核對 <三欄>", "--finding", "保留空格")
        self.run_tool(script, *args)
        good = output.read_bytes()
        page = PageContents()
        page.feed(good.decode())
        self.assertIn("<h1>活動 A&amp;B</h1>", good.decode())
        self.assertIn("<li>已核對 &lt;三欄&gt;</li><li>保留空格</li>", good.decode())
        self.assertEqual([b64decode(src.removeprefix("data:image/png;base64,"), validate=True)
                          for src in page.images], pictures)
        for invalid in (png(5, 2, 22), pictures[-1][:-8]):
            paths[-1].write_bytes(invalid)
            self.run_tool(script, *args, expect_success=False)
            self.assertEqual(output.read_bytes(), good)

"""Check the normal training entrances and the shared working structure."""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "docs/AGENT_CAPABILITY_TRAINING.md"
WORKSPACE = ROOT / "docs/training/工作區"
BRIEFS = ROOT / "docs/training/任務書"
LINK = re.compile(r"\[[^\]\n]+\]\(([^)\s]+)\)")


def local_targets(page, markdown):
    for href in LINK.findall(markdown):
        url = urlsplit(href)
        if not url.scheme and not url.netloc and url.path:
            yield (page.parent / unquote(url.path)).resolve()


def current_brief_groups(manual):
    sections = re.findall(r"^## 目前工作\s*\n(.*?)(?=^## |\Z)", manual, re.M | re.S)
    if len(sections) != 1:
        raise ValueError("one canonical current-work section required")
    section = sections[0]
    headings = ("優先工程交接", "後續選題", "暫緩／受阻任務")
    groups = {}
    for heading in headings:
        matches = re.findall(r"^### " + re.escape(heading) + r"\s*\n(.*?)(?=^### |\Z)",
                             section, re.M | re.S)
        if len(matches) != 1:
            raise ValueError("missing or duplicate heading: " + heading)
        groups[heading] = [p for p in local_targets(MASTER, matches[0]) if p.is_relative_to(BRIEFS)]
    primary = groups[headings[0]]
    blocked = groups[headings[2]]
    all_briefs = [p for p in local_targets(MASTER, section) if p.is_relative_to(BRIEFS)]
    declared = primary + blocked
    if len(primary) != 1 or groups[headings[1]] or len(declared) != len(set(declared)):
        raise ValueError("one primary and distinct blocked briefs required")
    if sorted(all_briefs) != sorted(declared):
        raise ValueError("unclassified brief")
    return declared


class TrainingNavigationTests(unittest.TestCase):
    def test_both_entrances_open_the_canonical_training_manual(self):
        for filename in ("START_HERE.md", "AGENTS.md"):
            page = ROOT / filename
            with self.subTest(page=filename):
                first_link = next(local_targets(page, page.read_text(encoding="utf-8")))
                self.assertEqual(first_link, MASTER)

    def test_current_work_points_to_classified_existing_briefs(self):
        manual = MASTER.read_text(encoding="utf-8")
        briefs = current_brief_groups(manual)
        for brief in briefs:
            self.assertTrue(brief.is_file(), brief)
            for target in local_targets(brief, brief.read_text(encoding="utf-8")):
                self.assertTrue(target.exists(), target)
        self.assertTrue(all(target.exists() for target in local_targets(
            MASTER, re.findall(r"^## 目前工作\s*\n(.*?)(?=^## |\Z)", manual, re.M | re.S)[0])))

    def test_current_work_rejects_ambiguous_or_unclassified_briefs(self):
        primary = "[A](training/任務書/a.md)"
        blocked = "[B](training/任務書/b.md)"
        sample = ("## 目前工作\n### 優先工程交接\n" + primary +
                  "\n### 後續選題\nChoose by evidence.\n### 暫緩／受阻任務\n" + blocked + "\n")
        self.assertEqual(len(current_brief_groups(sample)), 2)
        for invalid in (sample.replace(primary, ""), sample.replace(primary, primary + " " + blocked),
                        sample.replace(blocked, primary), sample.replace("Choose by evidence.", blocked),
                        sample + "## 目前工作\nDuplicate", sample.replace("### 後續選題", "### 其他")):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    current_brief_groups(invalid)

    def test_ten_work_areas_are_reachable_and_point_to_existing_sources(self):
        areas = sorted(path for path in WORKSPACE.iterdir() if path.is_dir())
        self.assertEqual([area.name.split("_", 1)[0] for area in areas],
                         [f"{n:02}" for n in range(1, 11)])
        targets = set(local_targets(MASTER, MASTER.read_text(encoding="utf-8")))
        for area in areas:
            page = area / "README.md"
            with self.subTest(area=area.name):
                self.assertIn(page, targets)
                sources = list(local_targets(page, page.read_text(encoding="utf-8")))
                self.assertTrue(sources)
                for source in sources:
                    self.assertTrue(source.exists(), source)

    def test_shared_skill_contracts_match_catalog(self):
        import json
        catalog = json.loads((ROOT / "config/skill-catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(len(catalog["skills"]), 15)
        shared = "[共通開工與交接](../../../AGENTS.md#共通開工與交接)"
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertEqual(agents.count("## 共通開工與交接\n"), 1)
        ids = {"project-intake", "requirements-spec", "architecture-design", "task-planning",
               "implement-feature", "debug-and-repair", "test-and-acceptance", "deployment",
               "security-review", "learn-from-feedback", "knowledge-distillation", "resume-project"}
        def valid(content, skill):
            req = "、".join(skill["requires"]) or "依任務所需"
            opening = f"## 開工\n依{shared}；前置產物：{req}。"
            closing = f"## 交付與接續\n依{shared}；產物：{skill['produces']}。"
            return (content.count(opening) == 1 and content.count(closing) == 1
                    and "保存實際工作成果到已授權私人工作區並以 `handoff` 登錄" not in content
                    and "讀根 AGENTS.md、適用角色指令與正式專案來源。" not in content)
        seen = set()
        for skill in catalog["skills"]:
            if skill["id"] not in ids:
                continue
            seen.add(skill["id"])
            path = ROOT / skill["path"]
            content = path.read_text(encoding="utf-8")
            with self.subTest(skill=skill["id"]):
                self.assertTrue(valid(content, skill))
                self.assertIn(ROOT / "AGENTS.md", set(local_targets(path, content)))
                for bad in (content.replace(shared, "無共通規則", 1),
                            content.replace(f"產物：{skill['produces']}。", "產物：wrong-artifact。"),
                            content.replace("## 開工", "## 不查前置", 1),
                            content.replace("## 交付與接續", "## 不交接", 1)):
                    self.assertFalse(valid(bad, skill))
        self.assertEqual(seen, ids)

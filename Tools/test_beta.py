import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from beta import build_number, changelog, choose_version, notes, readme
from sign_update import appcast


class BetaTests(unittest.TestCase):
    def test_sparkle_version_order(self):
        versions = ["0.2.1-beta.6", "0.2.1-beta.10", "0.2.2-beta.1", "0.3.0-beta.1", "1.0.0-beta.1"]
        numbers = [tuple(map(int, build_number(v).split("."))) for v in versions]
        self.assertEqual(sorted(set(numbers)), numbers)

    def test_feed(self):
        ns = {"s": "http://www.andymatuschak.org/xml-namespaces/sparkle"}
        beta = "0.2.1-beta.6"
        changes = ["History & Privacy", "Show <text>."]
        channel = ET.fromstring(appcast(beta, "local.psst.clipboard", 123, "sig", changes)).find("channel")
        self.assertEqual(channel.findtext("s:bundleIdentifier", namespaces=ns), "local.psst.clipboard")
        item = channel.find("item")
        self.assertEqual(item.findtext("s:version", namespaces=ns), build_number(beta))
        self.assertEqual(item.findtext("description"), "• History & Privacy\n• Show <text>.")
        file = item.find("enclosure")
        self.assertEqual(file.get("length"), "123")
        self.assertEqual(file.get("{" + ns["s"] + "}edSignature"), "sig")
        self.assertIn(file.get("url"), notes(beta))

    def test_increment(self):
        tags = ["v0.2.1-beta.10", "v0.2.1-beta.9", "v0.2.0-beta.17", "v0.2.1-beta.invalid"]
        self.assertEqual(choose_version("0.2.1", tags, []), "0.2.1-beta.11")
        self.assertEqual(choose_version("0.2.2", tags, []), "0.2.2-beta.1")
        self.assertEqual(choose_version("0.2.1", tags, [tags[1]]), "0.2.1-beta.9")

    def test_stable_and_invalid(self):
        for base in ["0.2.1", "0.2.1-beta.3", "0.2", "0.2.1\nbeta=other"]:
            with self.assertRaises(ValueError):
                choose_version(base, ["v0.2.1"], [])

    def test_changelog(self):
        text = "## 0.2.1-beta.9\n- Older.\n## 0.2.1-beta.10\n- First.\n- Second."
        self.assertEqual([r["beta"] for r in changelog(text)], [10, 9])
        self.assertEqual(changelog(text, "0.2.1-beta.9")[0]["changes"], ["Older."])
        self.assertEqual(changelog(text, "0.2.1-beta.10")[0]["changes"], ["First.", "Second."])
        self.assertIn("No changes were listed", changelog(text, "0.2.1-beta.11")[0]["changes"][0])
        for invalid in ["", "## broken", "## 0.2.1-beta.5", text + "\n" + text]:
            with self.assertRaises(ValueError):
                changelog(invalid)

    def test_release_notes_match_app(self):
        entries = changelog(Path("CHANGELOG.md").read_text())
        for entry in entries:
            body = notes(f"{entry['version']}-beta.{entry['beta']}")
            bullets = [line[2:] for line in body.splitlines() if line.startswith("- ")]
            self.assertEqual(bullets, entry["changes"])
            self.assertNotRegex(body, r"\([a-f0-9]{7,40}\)")

    def test_readme(self):
        original = Path("README.md").read_text()
        updated = readme(original, "1.2.3-beta.12")
        self.assertIn("/download/v1.2.3-beta.12/PapaPaste-1.2.3-beta.12-arm64.dmg", updated)
        self.assertIn("Beta 12 release notes", updated)
        self.assertEqual(readme(updated, "1.2.3-beta.12"), updated)
        self.assertEqual(len(updated.splitlines()), len(original.splitlines()))
        with self.assertRaises(ValueError):
            readme("missing", "1.2.3-beta.12")


if __name__ == "__main__":
    unittest.main()

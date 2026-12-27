import unittest
from pathlib import Path

from beta import choose_version, readme


class BetaTests(unittest.TestCase):
    def test_increment(self):
        tags = ["v0.2.1-beta.10", "v0.2.1-beta.9", "v0.2.0-beta.17", "v0.2.1-beta.invalid"]
        self.assertEqual(choose_version("0.2.1", tags, []), "0.2.1-beta.11")
        self.assertEqual(choose_version("0.2.2", tags, []), "0.2.2-beta.1")
        self.assertEqual(choose_version("0.2.1", tags, [tags[1]]), "0.2.1-beta.9")

    def test_stable_and_invalid(self):
        for base in ["0.2.1", "0.2.1-beta.3", "0.2", "0.2.1\nbeta=other"]:
            with self.assertRaises(ValueError):
                choose_version(base, ["v0.2.1"], [])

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

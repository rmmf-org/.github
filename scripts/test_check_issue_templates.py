"""Prove that check_issue_templates.py accepts today's files and refuses the mistakes it exists for."""
import shutil
import tempfile
import unittest
from pathlib import Path

from check_issue_templates import check_file

TEMPLATES = Path(__file__).parent.parent / ".github" / "ISSUE_TEMPLATE"

# (file, text to replace, replacement, words the problem must hold)
MISTAKES = [
    ("feature.yml", "type: Feature\n", 'type: Feature\ntitle: ""\n', "`title` is empty"),
    ("initiative.yml", "        - 2027 Q1\n", "        - 2026 Q4\n        - 2027 Q1\n", "`2026 Q4` is a quarter that has ended"),
    ("initiative.yml", "      label: Target quarter\n", "      label: Target quarter\n      default: 99\n", "`default: 99`"),
    ("feature.yml", "type: Feature\n", "type: Story\n", "issue types"),
    ("feature.yml", "id: proposal", "id: problem", "id `problem` is repeated"),
    ("feature.yml", "name: Feature request\n", "", "`name`"),
    ("feature.yml", "description: Suggest", "about: Suggest", "`description`"),
    ("feature.yml", "body:", "body: [", "cannot be read as YAML"),
    ("feature.yml", "      label: Problem\n", "", "`label`"),
    ("feature.yml", "required: true", 'required: "yes"', "true or false"),
    ("epic.yml", "  - type: textarea\n    id: outcome", "  - type: checkboxes\n    id: outcome", "cannot have `validations`"),
    ("bug.md", "about:", "description:", "`about`"),
    ("bug.md", "---\n", "", "front matter"),
    ("config.yml", "    about: Learn about the Foundation and its initiatives.\n", "", "`about`"),
]


class CheckIssueTemplates(unittest.TestCase):
    def test_todays_files_pass(self):
        for path in TEMPLATES.iterdir():
            with self.subTest(path.name):
                self.assertEqual(check_file(path), [])

    def test_mistakes_are_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, old, new, expected in MISTAKES:
                with self.subTest(f"{name}: {expected}"):
                    copy = Path(shutil.copy(TEMPLATES / name, folder))
                    text = copy.read_text(encoding="utf-8")
                    self.assertIn(old, text)
                    copy.write_text(text.replace(old, new, 1), encoding="utf-8")
                    self.assertIn(expected, "\n".join(check_file(copy)))


if __name__ == "__main__":
    unittest.main()

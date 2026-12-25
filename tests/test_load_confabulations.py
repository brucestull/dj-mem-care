import json
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from dj_mem_care.management.commands.load_confabulations import DEFAULT_FILE
from dj_mem_care.models import Confabulation


class LoadConfabulationsTests(TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "items.json"

    def load(self, content=None):
        """Run the command on `content`, or on the shipped file when it is None."""
        out = StringIO()
        if content is None:
            call_command("load_confabulations", stdout=out)
        else:
            if not isinstance(content, str):
                content = json.dumps(content)
            self.path.write_text(content, encoding="utf-8")
            call_command("load_confabulations", file=str(self.path), stdout=out)
        return out.getvalue()

    def test_shipped_file_loads_and_is_safe_to_run_again(self):
        total = len(json.loads(DEFAULT_FILE.read_text(encoding="utf-8")))
        self.assertIn(f"{total} created, 0 already existed", self.load())
        self.assertIn(f"0 created, {total} already existed", self.load())
        self.assertEqual(Confabulation.objects.count(), total)

    def test_spaces_around_the_text_are_removed(self):
        self.load([{"text": "  hello  "}])
        self.assertEqual(Confabulation.objects.get().text, "hello")

    def test_missing_file(self):
        with self.assertRaisesMessage(CommandError, "File not found"):
            call_command("load_confabulations", file=str(self.path))

    def test_invalid_json(self):
        with self.assertRaisesMessage(CommandError, "Invalid JSON"):
            self.load("{not json")

    def test_json_that_is_not_a_list(self):
        with self.assertRaisesMessage(CommandError, "must be a list"):
            self.load({"text": "hello"})

    def test_items_without_usable_text(self):
        for bad in ("just text", {}, {"text": None}, {"text": ""}, {"text": "   "}):
            with self.subTest(item=bad):
                with self.assertRaisesMessage(CommandError, "non-empty 'text'"):
                    self.load([bad])
        self.assertEqual(Confabulation.objects.count(), 0)

    def test_items_before_a_bad_one_are_kept(self):
        with self.assertRaises(CommandError):
            self.load([{"text": "good"}, {"text": ""}, {"text": "never reached"}])
        self.assertEqual([c.text for c in Confabulation.objects.all()], ["good"])

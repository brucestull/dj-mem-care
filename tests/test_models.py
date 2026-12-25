from django.db import IntegrityError, transaction
from django.test import TestCase

from dj_mem_care.models import Confabulation


class ConfabulationTests(TestCase):
    def test_short_text_is_shown_in_full(self):
        self.assertEqual(str(Confabulation(text="x" * 60)), "x" * 60)

    def test_long_text_is_cut_to_60_characters(self):
        self.assertEqual(str(Confabulation(text="x" * 61)), "x" * 57 + "...")

    def test_the_same_text_cannot_be_saved_twice(self):
        Confabulation.objects.create(text="I want to go home.")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Confabulation.objects.create(text="I want to go home.")

    def test_ordered_by_text(self):
        for text in ("b", "c", "a"):
            Confabulation.objects.create(text=text)
        self.assertEqual([c.text for c in Confabulation.objects.all()], ["a", "b", "c"])

    def test_saving_again_changes_only_the_updated_time(self):
        item = Confabulation.objects.create(text="first")
        created, updated = item.created_at, item.updated_at
        item.text = "second"
        item.save()
        item.refresh_from_db()
        self.assertEqual(item.created_at, created)
        self.assertGreater(item.updated_at, updated)

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from dj_mem_care.models import Confabulation


class ConfabulationAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser("admin", password="pw")
        cls.home = Confabulation.objects.create(text="I want to go home.")
        cls.lunch = Confabulation.objects.create(text="I already ate lunch.")

    def setUp(self):
        self.client.force_login(self.admin)
        self.list_url = reverse("admin:dj_mem_care_confabulation_changelist")

    def test_list_shows_every_item(self):
        response = self.client.get(self.list_url)
        self.assertContains(response, self.home.text)
        self.assertContains(response, self.lunch.text)

    def test_search_finds_text(self):
        response = self.client.get(self.list_url, {"q": "lunch"})
        self.assertContains(response, self.lunch.text)
        self.assertNotContains(response, self.home.text)

    def test_times_cannot_be_edited(self):
        url = reverse("admin:dj_mem_care_confabulation_change", args=[self.home.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["adminform"].form.fields), ["text"])
        self.assertContains(response, "field-created_at")

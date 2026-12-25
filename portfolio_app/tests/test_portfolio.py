from datetime import date

from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse

from portfolio_app.models import ContactMessage, Education, Project, SiteProfile, Skill, Technology

VALID = {
    "name": "Alice",
    "email": "alice@example.com",
    "subject": "Alternance",
    "message": "Bonjour, je souhaite en savoir plus.",
    "website": "",
}


class HomeAndDetailTests(TestCase):
    def setUp(self):
        self.project = Project.objects.create(title="Mon Projet", description="Court")
        self.project.technologies.add(Technology.objects.create(name="Python"))
        Skill.objects.create(name="Python", category="development")

    def test_home_is_the_entry_page(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "À COMPLÉTER")
        for name in ["about", "skills", "projects", "experience", "contact"]:
            self.assertContains(response, reverse(name))

    def test_every_page_renders(self):
        for name in ["about", "skills", "projects", "experience", "contact"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_projects_page_lists_published_projects(self):
        response = self.client.get(reverse("projects"))
        self.assertContains(response, "Mon Projet")
        self.assertContains(response, "Python")

    def test_slug_generated_and_unique(self):
        second = Project.objects.create(title="Mon Projet", description="Autre")
        self.assertEqual(self.project.slug, "mon-projet")
        self.assertEqual(second.slug, "mon-projet-2")

    def test_detail_and_unpublished_404(self):
        self.assertEqual(self.client.get(self.project.get_absolute_url()).status_code, 200)
        self.project.is_published = False
        self.project.save()
        self.assertEqual(self.client.get(self.project.get_absolute_url()).status_code, 404)

    def test_custom_404_page(self):
        response = self.client.get("/introuvable/")
        self.assertContains(response, "Hors-jeu", status_code=404)

    def test_profile_singleton(self):
        SiteProfile.load()
        SiteProfile(first_name="X").save()
        self.assertEqual(SiteProfile.objects.count(), 1)

    def test_date_validation(self):
        edu = Education(institution="A", degree="B", start_date=date(2024, 1, 1), end_date=date(2023, 1, 1))
        with self.assertRaises(ValidationError):
            edu.full_clean()


@override_settings(CONTACT_RATE_LIMIT=2)
class ContactTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_valid_message_saved_and_confirmed(self):
        response = self.client.post(reverse("contact"), VALID, follow=True)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertContains(response, "Message envoyé")

    def test_invalid_message_not_saved_and_no_success(self):
        response = self.client.post(reverse("contact"), {**VALID, "email": "nope", "message": "court"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertNotContains(response, "Message envoyé", status_code=400)
        self.assertContains(response, "pas valide", status_code=400)

    def test_honeypot_blocks_bots(self):
        self.client.post(reverse("contact"), {**VALID, "website": "http://spam"})
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_rate_limit(self):
        for _ in range(4):
            self.client.post(reverse("contact"), VALID)
        self.assertEqual(ContactMessage.objects.count(), 2)

    def test_csrf_enforced(self):
        from django.test import Client

        response = Client(enforce_csrf_checks=True).post(reverse("contact"), VALID)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(ContactMessage.objects.count(), 0)

    @override_settings(CONTACT_NOTIFY_EMAIL="moi@example.com", EMAIL_BACKEND="portfolio_app.tests.test_portfolio.BrokenBackend")
    def test_email_failure_does_not_lose_message(self):
        response = self.client.post(reverse("contact"), VALID, follow=True)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertContains(response, "Message envoyé")


from django.core.mail.backends.base import BaseEmailBackend  # noqa: E402


class BrokenBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        raise OSError("SMTP indisponible")

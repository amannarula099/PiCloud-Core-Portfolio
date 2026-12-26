import secrets
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from audit.models import ActivityLog
from .models import Profile


class AccountPortfolioTests(TestCase):
    def setUp(self):
        self.password = secrets.token_urlsafe(24)
        self.user = get_user_model().objects.create_user(
            username="synthetic-user", password=self.password
        )

    def test_profile_default_quota(self):
        self.assertEqual(Profile.objects.filter(user=self.user).count(), 1)
        self.assertEqual(self.user.profile.quota_bytes, 5 * 1024**3)
        self.assertEqual(self.user.profile.used_bytes, 0)

    def test_login_and_post_logout_audited(self):
        login = self.client.post("/accounts/web-login/", {
            "username": self.user.username, "password": self.password,
        })
        self.assertRedirects(login, "/storage/dashboard/")
        self.assertTrue(ActivityLog.objects.filter(user=self.user, action="LOGIN").exists())
        self.assertEqual(self.client.get("/accounts/logout/").status_code, 405)
        self.assertEqual(self.client.post("/accounts/logout/").status_code, 302)
        self.assertTrue(ActivityLog.objects.filter(user=self.user, action="LOGOUT").exists())

    def test_anonymous_storage_denied(self):
        self.assertEqual(Client().get("/storage/files/").status_code, 302)

from django.contrib.auth import get_user_model
from django.test import TestCase
from .models import ActivityLog


class AuditPortfolioTests(TestCase):
    def test_activity_is_scoped_to_current_user(self):
        user = get_user_model().objects.create_user(username="synthetic-one")
        other = get_user_model().objects.create_user(username="synthetic-two")
        ActivityLog.objects.create(user=user, action="UPLOAD", file_name="own-synthetic.txt")
        ActivityLog.objects.create(user=other, action="UPLOAD", file_name="other-synthetic.txt")
        self.client.force_login(user)
        response = self.client.get("/activity/")
        self.assertContains(response, "own-synthetic.txt")
        self.assertNotContains(response, "other-synthetic.txt")

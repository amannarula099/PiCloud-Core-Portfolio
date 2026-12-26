from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    quota_bytes = models.BigIntegerField(default=5 * 1024 * 1024 * 1024)  # 5 GB
    used_bytes = models.BigIntegerField(default=0)

    def __str__(self):
        return f"{self.user.username} Profile"

from django.db import models
from django.contrib.auth.models import User


class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ("LOGIN", "Login"),
        ("LOGOUT", "Logout"),
        ("UPLOAD", "Upload"),
        ("DELETE", "Delete"),
        ("DOWNLOAD", "Download"),
        ("PREVIEW", "Preview"),
        ("FOLDER_CREATE", "Folder Created"),
        ("FOLDER_DELETE", "Folder Deleted"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)

    file_name = models.CharField(max_length=255, null=True, blank=True)
    file_id = models.IntegerField(null=True, blank=True)

    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.timestamp}"

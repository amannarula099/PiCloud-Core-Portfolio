from django.db import models
from django.contrib.auth.models import User


class Folder(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="folders")

    name = models.CharField(max_length=255)

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subfolders"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("owner", "parent", "name")
        indexes = [
            models.Index(fields=["owner"]),
            models.Index(fields=["parent"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.owner.username})"


def user_file_path(instance, filename):
    return f"u/{instance.owner.id}/{filename}"


class FileObject(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="files")

    folder = models.ForeignKey(
        Folder,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="files"
    )

    file = models.FileField(upload_to=user_file_path)

    original_name = models.CharField(max_length=255)

    size_bytes = models.BigIntegerField()

    mime_type = models.CharField(max_length=100)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["owner"]),
            models.Index(fields=["folder"]),
        ]

    def __str__(self):
        return f"{self.original_name} ({self.owner.username})"

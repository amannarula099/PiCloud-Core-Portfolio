import tempfile
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, Client, override_settings
from audit.models import ActivityLog
from .models import FileObject, Folder


class StoragePortfolioTests(TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.override = override_settings(MEDIA_ROOT=self.temp.name)
        self.override.enable()
        self.addCleanup(self.override.disable)
        self.alice = get_user_model().objects.create_user(username="synthetic-alice")
        self.bob = get_user_model().objects.create_user(username="synthetic-bob")
        self.client.force_login(self.alice)

    def upload(self, content=b"synthetic test content", folder=None, name="sample.txt"):
        payload = {"file": SimpleUploadedFile(name, content)}
        if folder:
            payload["folder_id"] = folder.pk
        return self.client.post("/storage/upload/", payload)

    def test_upload_quota_and_download_audit(self):
        payload = b"synthetic test content"
        self.assertEqual(self.upload(payload).status_code, 302)
        stored = FileObject.objects.get(owner=self.alice)
        self.alice.profile.refresh_from_db()
        self.assertEqual(self.alice.profile.used_bytes, len(payload))
        response = self.client.get(f"/storage/download/{stored.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(b"".join(response.streaming_content), payload)
        response.close()
        self.assertEqual(ActivityLog.objects.filter(user=self.alice, action="UPLOAD").count(), 1)
        self.assertEqual(ActivityLog.objects.filter(user=self.alice, action="DOWNLOAD").count(), 1)

    def test_quota_rejects_oversize(self):
        self.alice.profile.quota_bytes = 2
        self.alice.profile.save()
        self.assertEqual(self.upload(b"three").status_code, 403)
        self.assertFalse(FileObject.objects.filter(owner=self.alice).exists())

    def test_cross_user_file_access_denied(self):
        self.assertEqual(self.upload().status_code, 302)
        stored = FileObject.objects.get(owner=self.alice)
        self.client.force_login(self.bob)
        for endpoint in ("download", "preview"):
            self.assertEqual(self.client.get(f"/storage/{endpoint}/{stored.pk}/").status_code, 404)
        self.assertEqual(self.client.post(f"/storage/delete/{stored.pk}/").status_code, 404)
        self.assertEqual(self.client.get("/storage/files/").json(), [])
        self.assertTrue(FileObject.objects.filter(pk=stored.pk).exists())

    def test_folder_hierarchy_and_post_only_deletion(self):
        self.assertEqual(self.client.post("/storage/folder/create/", {"name":"parent"}).status_code, 302)
        parent = Folder.objects.get(owner=self.alice)
        self.assertEqual(self.client.post("/storage/folder/create/", {
            "name":"child", "parent_id":parent.pk
        }).status_code, 302)
        child = Folder.objects.get(owner=self.alice, parent=parent)
        self.assertEqual(self.upload(folder=child).status_code, 302)
        self.client.force_login(self.bob)
        self.assertEqual(self.client.get(f"/storage/folder/list/?folder_id={parent.pk}").status_code, 404)
        self.assertEqual(self.client.post(f"/storage/folder/delete/{parent.pk}/").status_code, 404)
        self.client.force_login(self.alice)
        self.assertEqual(self.client.get(f"/storage/folder/delete/{parent.pk}/").status_code, 405)
        self.assertEqual(self.client.post(f"/storage/folder/delete/{parent.pk}/").status_code, 302)
        self.assertFalse(Folder.objects.filter(owner=self.alice).exists())
        self.assertFalse(FileObject.objects.filter(owner=self.alice).exists())
        self.alice.profile.refresh_from_db()
        self.assertEqual(self.alice.profile.used_bytes, 0)

    def test_delete_file_updates_usage(self):
        self.assertEqual(self.upload().status_code, 302)
        stored=FileObject.objects.get(owner=self.alice)
        self.assertEqual(self.client.get(f"/storage/delete/{stored.pk}/").status_code, 405)
        self.assertEqual(self.client.post(f"/storage/delete/{stored.pk}/").status_code, 302)
        self.alice.profile.refresh_from_db()
        self.assertEqual(self.alice.profile.used_bytes, 0)
        self.assertFalse(FileObject.objects.filter(pk=stored.pk).exists())
        self.assertTrue(ActivityLog.objects.filter(user=self.alice,action="DELETE").exists())


    def test_mutations_require_csrf(self):
        secured = Client(enforce_csrf_checks=True)
        secured.force_login(self.alice)
        self.assertEqual(secured.post("/storage/folder/create/", {"name": "no-csrf"}).status_code, 403)
        self.assertFalse(Folder.objects.filter(owner=self.alice).exists())

    def test_active_svg_not_previewed(self):
        data = b'<svg xmlns="http://www.w3.org/2000/svg"><rect width="1" height="1"/></svg>'
        self.assertEqual(self.upload(data, name="synthetic.svg").status_code, 302)
        stored = FileObject.objects.get(owner=self.alice)
        self.assertEqual(self.client.get(f"/storage/preview/{stored.pk}/").status_code, 400)

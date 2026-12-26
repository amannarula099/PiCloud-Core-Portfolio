from django.urls import path
from .views import (
    upload_file,
    list_files,
    delete_file,
    create_folder,
    list_folder_contents,
    download_file,
    preview_file,
    dashboard,
    delete_folder
)

urlpatterns = [
    path("upload/", upload_file),
    path("files/", list_files),
    path("delete/<int:file_id>/", delete_file),
    path("folder/create/", create_folder),
    path("folder/list/", list_folder_contents),
    path("download/<int:file_id>/", download_file),
    path("preview/<int:file_id>/", preview_file),

    path("dashboard/", dashboard),
    path("folder/delete/<int:folder_id>/", delete_folder),
]

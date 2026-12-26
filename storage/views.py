from django.http import JsonResponse, Http404, FileResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Sum
from django.utils import timezone
from django.shortcuts import redirect, get_object_or_404
from .models import FileObject, Folder
from accounts.models import Profile
from audit.utils import log_activity

import os
import magic


# -------------------------------
# UPLOAD FILE
# -------------------------------
@login_required
@require_POST
def upload_file(request):
    user = request.user
    uploaded_file = request.FILES.get("file")
    folder_id = request.POST.get("folder_id")

    if not uploaded_file:
        return JsonResponse({"error": "File required"}, status=400)

    profile = user.profile

    folder = None
    if folder_id:
        folder = get_object_or_404(Folder, id=folder_id, owner=user)

    file_size = uploaded_file.size

    # QUOTA CHECK
    if profile.used_bytes + file_size > profile.quota_bytes:
        return JsonResponse({"error": "Storage quota exceeded"}, status=403)

    # MIME detection
    mime = magic.from_buffer(uploaded_file.read(2048), mime=True)
    uploaded_file.seek(0)

    # SAVE FILE
    file_obj = FileObject.objects.create(
        owner=user,
        folder=folder,
        file=uploaded_file,
        original_name=uploaded_file.name,
        size_bytes=file_size,
        mime_type=mime,
    )

    # UPDATE USAGE
    total = FileObject.objects.filter(owner=user).aggregate(
        total=Sum("size_bytes")
    )["total"] or 0

    profile.used_bytes = total
    profile.save()

    log_activity(user, "UPLOAD", file_obj)

    from django.shortcuts import redirect

    return redirect(f"/storage/dashboard/?folder_id={folder.id if folder else ''}")

# -------------------------------
# LIST ROOT FILES
# -------------------------------
@login_required
def list_files(request):
    files = FileObject.objects.filter(owner=request.user).order_by("-uploaded_at")

    data = []
    for f in files:
        data.append({
            "id": f.id,
            "name": f.original_name,
            "size": f.size_bytes,
            "mime_type": f.mime_type,
            "uploaded_at": f.uploaded_at.strftime("%Y-%m-%d %H:%M:%S"),
        })

    return JsonResponse(data, safe=False)


# -------------------------------
# DELETE FILE
# -------------------------------
@login_required
@require_POST
def delete_file(request, file_id):
    file_obj = get_object_or_404(FileObject, id=file_id, owner=request.user)

    file_path = file_obj.file.path

    # DELETE FROM DISK
    if os.path.exists(file_path):
        os.remove(file_path)

    # LOG ACTIVITY
    log_activity(request.user, "DELETE", file_obj)

    # DELETE FROM DB
    previous_folder_id = file_obj.folder_id
    file_obj.delete()

    # UPDATE PROFILE
    profile = request.user.profile

    total = FileObject.objects.filter(owner=request.user).aggregate(
        total=Sum("size_bytes")
    )["total"] or 0

    profile.used_bytes = total
    profile.save()

    from django.shortcuts import redirect

    return redirect(f"/storage/dashboard/?folder_id={previous_folder_id or ''}")

# -------------------------------
# CREATE FOLDER
# -------------------------------
@login_required
@require_POST
def create_folder(request):
    user = request.user
    name = request.POST.get("name", "").strip()
    parent_id = request.POST.get("parent_id")

    if not name or len(name) > 255:
        return JsonResponse({"error": "Folder name required"}, status=400)

    parent = None
    if parent_id:
        parent = get_object_or_404(Folder, id=parent_id, owner=user)

    # UNIQUE CHECK
    exists = Folder.objects.filter(
        owner=user,
        parent=parent,
        name=name
    ).exists()

    if exists:
        return JsonResponse({"error": "Folder already exists"}, status=400)

    folder = Folder.objects.create(
        owner=user,
        name=name,
        parent=parent,
        created_at=timezone.now()
    )

    log_activity(
    request.user,
    "FOLDER_CREATE",
    file_name=folder.name,
    file_id=folder.id
    )

    return redirect("/storage/dashboard/")


# -------------------------------
# LIST FOLDER CONTENTS
# -------------------------------
@login_required
def list_folder_contents(request):
    user = request.user
    folder_id = request.GET.get("folder_id")

    folder = None
    if folder_id:
        folder = get_object_or_404(Folder, id=folder_id, owner=user)

    folders = Folder.objects.filter(
        owner=user,
        parent=folder
    ).order_by("name")

    files = FileObject.objects.filter(
        owner=user,
        folder=folder
    ).order_by("-uploaded_at")

    folder_data = [
        {
            "id": f.id,
            "name": f.name,
            "created_at": f.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for f in folders
    ]

    file_data = [
        {
            "id": f.id,
            "name": f.original_name,
            "size": f.size_bytes,
            "mime_type": f.mime_type,
            "uploaded_at": f.uploaded_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for f in files
    ]

    return JsonResponse({
        "folders": folder_data,
        "files": file_data
    })


# -------------------------------
# DOWNLOAD FILE
# -------------------------------
@login_required
def download_file(request, file_id):
    file_obj = get_object_or_404(FileObject, id=file_id, owner=request.user)

    file_path = file_obj.file.path

    if not os.path.exists(file_path):
        raise Http404("File not found")

    response = FileResponse(open(file_path, "rb"), as_attachment=True, filename=file_obj.original_name, content_type="application/octet-stream")
    response["X-Content-Type-Options"] = "nosniff"

    log_activity(request.user, "DOWNLOAD", file_obj)

    return response


# -------------------------------
# PREVIEW FILE
# -------------------------------
@login_required
def preview_file(request, file_id):
    file_obj = get_object_or_404(FileObject, id=file_id, owner=request.user)

    file_path = file_obj.file.path

    if not os.path.exists(file_path):
        raise Http404("File not found")

    mime_type = file_obj.mime_type

    if mime_type not in {"image/png", "image/jpeg", "image/gif", "image/webp", "application/pdf"}:
        return JsonResponse({"error": "Preview not supported"}, status=400)

    response = FileResponse(open(file_path, "rb"), content_type=mime_type, filename=file_obj.original_name)
    response["X-Content-Type-Options"] = "nosniff"
    response["Content-Security-Policy"] = "sandbox"

    log_activity(request.user, "PREVIEW", file_obj)

    return response

from django.shortcuts import render

@login_required
def dashboard(request):
    user = request.user
    folder_id = request.GET.get("folder_id")

    folder = None
    if folder_id:
        folder = get_object_or_404(Folder, id=folder_id, owner=user)

    folders = Folder.objects.filter(owner=user, parent=folder)
    files = FileObject.objects.filter(owner=user, folder=folder)

    # STORAGE
    profile = user.profile
    used = profile.used_bytes
    quota = profile.quota_bytes
    percent = (used / quota) * 100 if quota > 0 else 0

    # BREADCRUMB
    breadcrumbs = []
    temp = folder

    while temp:
        breadcrumbs.insert(0, temp)
        temp = temp.parent

    return render(request, "dashboard.html", {
        "folders": folders,
        "files": files,
        "current_folder": folder,
        "breadcrumbs": breadcrumbs,
        "used": used,
        "quota": quota,
        "percent": percent
    })



@login_required
@require_POST
def delete_folder(request, folder_id):
    try:
        user = request.user

        folder = get_object_or_404(Folder, id=folder_id, owner=user)

        # 🔥 RECURSIVE DELETE
        def delete_folder_recursive(f):
            # delete files inside folder
            files = FileObject.objects.filter(folder=f, owner=user)
            for file_obj in files:
                file_path = file_obj.file.path
                if os.path.exists(file_path):
                    os.remove(file_path)
                file_obj.delete()

            # delete subfolders
            subfolders = Folder.objects.filter(parent=f, owner=user)
            for sub in subfolders:
                delete_folder_recursive(sub)

            log_activity(
            request.user,
            "FOLDER_DELETE",
            file_name=folder.name,
            file_id=folder.id
            )


            f.delete()

        delete_folder_recursive(folder)

        # update storage usage
        profile = Profile.objects.get(user=user)
        total = FileObject.objects.filter(owner=user).aggregate(
            total=Sum("size_bytes")
        )["total"] or 0

        profile.used_bytes = total
        profile.save()

        return redirect("/storage/dashboard/")

    except Folder.DoesNotExist:
        return JsonResponse({"error": "Folder not found"}, status=404)

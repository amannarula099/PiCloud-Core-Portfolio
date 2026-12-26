from .models import ActivityLog

def log_activity(user, action, file_obj=None, file_name=None, file_id=None):
    ActivityLog.objects.create(
        user=user,
        action=action,
        file_name=file_obj.original_name if file_obj else file_name,
        file_id=file_obj.id if file_obj else file_id,
    )

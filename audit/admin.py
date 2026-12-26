from django.contrib import admin
from .models import ActivityLog


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("user", "action", "file_name", "timestamp")
    list_filter = ("action", "timestamp")
    search_fields = ("user__username", "file_name")

    ordering = ("-timestamp",)

    def has_add_permission(self, request):
        return False  # logs should not be manually added

    def has_change_permission(self, request, obj=None):
        return False  # prevent editing logs

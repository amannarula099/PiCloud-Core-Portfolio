from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "used_gb", "quota_gb")
    search_fields = ("user__username", "user__email")
    list_select_related = ("user",)

    def used_gb(self, obj):
        return round(obj.used_bytes / (1024**3), 2)

    def quota_gb(self, obj):
        return round(obj.quota_bytes / (1024**3), 2)

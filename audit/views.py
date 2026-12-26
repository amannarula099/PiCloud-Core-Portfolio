from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import ActivityLog

@login_required
def activity_view(request):
    logs = ActivityLog.objects.filter(user=request.user).order_by("-timestamp")

    return render(request, "audit/activity.html", {
        "logs": logs
    })

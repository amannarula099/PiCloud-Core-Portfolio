from accounts.models import Profile

def storage_info(request):
    if request.user.is_authenticated:
        try:
            profile = Profile.objects.get(user=request.user)

            used = profile.used_bytes
            quota = profile.quota_bytes

            percent = int((used / quota) * 100) if quota > 0 else 0

            return {
                "used": used,
                "quota": quota,
                "percent": percent,
            }
        except Profile.DoesNotExist:
            return {}

    return {}

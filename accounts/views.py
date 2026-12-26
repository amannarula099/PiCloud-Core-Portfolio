"""Local portfolio login and logout with Django's standard auth views.

The archived production/OTP implementation and live email configuration are
intentionally not included. No account or credential is preconfigured.
"""
from django.contrib.auth.views import LoginView, LogoutView
from audit.utils import log_activity


class PortfolioLoginView(LoginView):
    template_name = "accounts/login.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        log_activity(self.request.user, "LOGIN")
        return response


class PortfolioLogoutView(LogoutView):
    def post(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            log_activity(request.user, "LOGOUT")
        return super().post(request, *args, **kwargs)

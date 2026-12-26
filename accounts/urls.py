from django.urls import path
from .views import PortfolioLoginView, PortfolioLogoutView

urlpatterns = [
    path("login/", PortfolioLoginView.as_view(), name="login-page"),
    path("web-login/", PortfolioLoginView.as_view(), name="login"),
    path("logout/", PortfolioLogoutView.as_view(), name="logout"),
]

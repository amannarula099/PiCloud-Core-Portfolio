from django.urls import path
from .views import activity_view

urlpatterns = [
    path("", activity_view, name="activity"),
]

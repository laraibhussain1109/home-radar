"""URL configuration for Home Radar."""
from django.contrib import admin
from django.urls import path

from radar import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.dashboard, name="dashboard"),
    path("api/data", views.api_data, name="api_data_no_slash"),
    path("api/data/", views.api_data, name="api_data"),
    path("api/readings", views.api_readings, name="api_readings_no_slash"),
    path("api/readings/", views.api_readings, name="api_readings"),
    path("api/stats", views.api_stats, name="api_stats_no_slash"),
    path("api/stats/", views.api_stats, name="api_stats"),
]

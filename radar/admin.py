from django.contrib import admin

from .models import RadarReading


@admin.register(RadarReading)
class RadarReadingAdmin(admin.ModelAdmin):
    list_display = (
        "device",
        "angle",
        "distance_cm",
        "threshold_cm",
        "status",
        "detected",
        "device_timestamp",
        "created_at",
    )
    list_filter = ("device", "status", "detected", "created_at")
    search_fields = ("device", "status")
    ordering = ("-created_at",)

from django.db import models
from django.utils import timezone


class RadarReading(models.Model):
    device = models.CharField(max_length=80, default="ESP32-Door-Radar", db_index=True)
    device_timestamp = models.DateTimeField(null=True, blank=True)
    angle = models.PositiveSmallIntegerField()
    distance_cm = models.FloatField()
    threshold_cm = models.FloatField(default=100.0)
    status = models.CharField(max_length=40, default="near_door", db_index=True)
    detected = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["device", "-created_at"]),
            models.Index(fields=["detected", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.device} {self.angle}° {self.distance_cm:.1f} cm"

    @property
    def severity(self):
        if self.distance_cm <= self.threshold_cm * 0.5:
            return "critical"
        if self.distance_cm <= self.threshold_cm:
            return "warning"
        return "clear"

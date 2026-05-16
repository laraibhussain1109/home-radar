# Generated for Home Radar
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="RadarReading",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("device", models.CharField(db_index=True, default="ESP32-Door-Radar", max_length=80)),
                ("device_timestamp", models.DateTimeField(blank=True, null=True)),
                ("angle", models.PositiveSmallIntegerField()),
                ("distance_cm", models.FloatField()),
                ("threshold_cm", models.FloatField(default=100.0)),
                ("status", models.CharField(db_index=True, default="near_door", max_length=40)),
                ("detected", models.BooleanField(db_index=True, default=True)),
                ("created_at", models.DateTimeField(db_index=True, default=django.utils.timezone.now)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.AddIndex(
            model_name="radarreading",
            index=models.Index(fields=["device", "-created_at"], name="radar_radar_device_7a1788_idx"),
        ),
        migrations.AddIndex(
            model_name="radarreading",
            index=models.Index(fields=["detected", "-created_at"], name="radar_radar_detecte_4cdb3c_idx"),
        ),
    ]

import json

from django.test import TestCase
from django.urls import reverse

from .models import RadarReading


class RadarApiTests(TestCase):
    def test_esp32_payload_is_saved(self):
        payload = {
            "device": "ESP32-Door-Radar",
            "timestamp": "2026-05-16 12:30:00",
            "angle": 91,
            "distance_cm": 42.5,
            "threshold_cm": 100,
            "status": "near_door",
        }

        response = self.client.post(
            reverse("api_data"),
            data=json.dumps(payload),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(RadarReading.objects.count(), 1)
        reading = RadarReading.objects.get()
        self.assertEqual(reading.device, "ESP32-Door-Radar")
        self.assertEqual(reading.angle, 91)
        self.assertEqual(reading.distance_cm, 42.5)
        self.assertTrue(reading.detected)

    def test_invalid_payload_returns_bad_request(self):
        response = self.client.post(reverse("api_data"), data="not-json", content_type="application/json")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(RadarReading.objects.count(), 0)

    def test_latest_reading_is_returned(self):
        RadarReading.objects.create(angle=45, distance_cm=88.0, threshold_cm=100.0)

        response = self.client.get(reverse("api_data"))
        data = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["ok"])
        self.assertEqual(data["latest"]["angle"], 45)
        self.assertEqual(data["latest"]["severity"], "warning")

    def test_reading_list_is_oldest_to_newest_for_charting(self):
        first = RadarReading.objects.create(angle=15, distance_cm=95.0)
        second = RadarReading.objects.create(angle=35, distance_cm=55.0)

        response = self.client.get(reverse("api_readings"), {"limit": 2})
        data = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["count"], 2)
        self.assertEqual([item["id"] for item in data["readings"]], [first.id, second.id])

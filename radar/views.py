import json
from datetime import datetime

from django.db.models import Avg, Count, Min
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import RadarReading


def _parse_device_timestamp(value):
    if not value:
        return None
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.get_current_timezone())
    if not isinstance(value, str):
        return None

    cleaned = value.strip()
    if cleaned.startswith("uptime_"):
        return None

    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f"):
        try:
            parsed = datetime.strptime(cleaned.replace("Z", ""), fmt)
            return timezone.make_aware(parsed, timezone.get_current_timezone()) if timezone.is_naive(parsed) else parsed
        except ValueError:
            continue

    try:
        parsed = datetime.fromisoformat(cleaned.replace("Z", "+00:00"))
    except ValueError:
        return None
    return timezone.make_aware(parsed, timezone.get_current_timezone()) if timezone.is_naive(parsed) else parsed


def _reading_payload(reading):
    return {
        "id": reading.id,
        "device": reading.device,
        "timestamp": reading.device_timestamp.isoformat() if reading.device_timestamp else None,
        "created_at": reading.created_at.isoformat(),
        "angle": reading.angle,
        "distance_cm": round(reading.distance_cm, 2),
        "threshold_cm": round(reading.threshold_cm, 2),
        "status": reading.status,
        "detected": reading.detected,
        "severity": reading.severity,
    }


def _coerce_float(payload, field, default=None):
    value = payload.get(field, default)
    if value is None or value == "":
        return default
    return float(value)


def _coerce_int(payload, field):
    return int(payload[field])


def dashboard(request):
    recent = list(RadarReading.objects.all()[:12])
    stats = RadarReading.objects.aggregate(
        total=Count("id"),
        average_distance=Avg("distance_cm"),
        closest_distance=Min("distance_cm"),
    )
    latest = recent[0] if recent else None
    return render(
        request,
        "radar/dashboard.html",
        {
            "latest": latest,
            "recent": recent,
            "stats": stats,
            "api_data_url": request.build_absolute_uri("/api/data"),
        },
    )


@csrf_exempt
@require_http_methods(["GET", "POST", "OPTIONS"])
def api_data(request):
    if request.method == "OPTIONS":
        return JsonResponse({"ok": True})

    if request.method == "GET":
        latest = RadarReading.objects.first()
        return JsonResponse({"ok": True, "latest": _reading_payload(latest) if latest else None})

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"ok": False, "error": "Invalid JSON payload."}, status=400)

    try:
        angle = _coerce_int(payload, "angle")
        distance_cm = _coerce_float(payload, "distance_cm")
        threshold_cm = _coerce_float(payload, "threshold_cm", 100.0)
    except (KeyError, TypeError, ValueError):
        return JsonResponse(
            {"ok": False, "error": "angle, distance_cm, and optional threshold_cm must be numeric."},
            status=400,
        )

    if not 0 <= angle <= 180:
        return JsonResponse({"ok": False, "error": "angle must be between 0 and 180 degrees."}, status=400)
    if distance_cm is None or distance_cm < 0:
        return JsonResponse({"ok": False, "error": "distance_cm must be zero or greater."}, status=400)
    if threshold_cm is None or threshold_cm <= 0:
        return JsonResponse({"ok": False, "error": "threshold_cm must be greater than zero."}, status=400)

    reading = RadarReading.objects.create(
        device=str(payload.get("device") or "ESP32-Door-Radar")[:80],
        device_timestamp=_parse_device_timestamp(payload.get("timestamp")),
        angle=angle,
        distance_cm=distance_cm,
        threshold_cm=threshold_cm,
        status=str(payload.get("status") or "near_door")[:40],
        detected=distance_cm <= threshold_cm,
    )
    return JsonResponse({"ok": True, "message": "Radar reading saved.", "reading": _reading_payload(reading)}, status=201)


@require_http_methods(["GET"])
def api_readings(request):
    try:
        limit = min(max(int(request.GET.get("limit", 60)), 1), 250)
    except ValueError:
        limit = 60
    readings = list(RadarReading.objects.all()[:limit])
    readings.reverse()
    return JsonResponse({"ok": True, "count": len(readings), "readings": [_reading_payload(item) for item in readings]})


@require_http_methods(["GET"])
def api_stats(request):
    readings = RadarReading.objects.all()
    stats = readings.aggregate(
        total=Count("id"),
        average_distance=Avg("distance_cm"),
        closest_distance=Min("distance_cm"),
    )
    latest = readings.first()
    return JsonResponse(
        {
            "ok": True,
            "total": stats["total"] or 0,
            "average_distance": round(stats["average_distance"], 2) if stats["average_distance"] is not None else None,
            "closest_distance": round(stats["closest_distance"], 2) if stats["closest_distance"] is not None else None,
            "latest": _reading_payload(latest) if latest else None,
        }
    )

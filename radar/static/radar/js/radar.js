const canvas = document.getElementById("radarCanvas");
const ctx = canvas.getContext("2d");
const badge = document.getElementById("connectionBadge");
const distanceValue = document.getElementById("distanceValue");
const angleValue = document.getElementById("angleValue");
const totalValue = document.getElementById("totalValue");
const closestValue = document.getElementById("closestValue");
const rows = document.getElementById("readingRows");

let readings = [];
let sweepAngle = 15;
let sweepDirection = 1;

function polarToXY(cx, cy, radius, degrees) {
  const radians = (degrees - 90) * Math.PI / 180;
  return { x: cx + radius * Math.cos(radians), y: cy + radius * Math.sin(radians) };
}

function drawRadar() {
  const { width, height } = canvas;
  const cx = width / 2;
  const cy = height - 48;
  const maxRadius = Math.min(width * 0.43, height * 0.78);
  const latest = readings[readings.length - 1];
  const activeAngle = latest ? latest.angle : sweepAngle;

  ctx.clearRect(0, 0, width, height);

  const glow = ctx.createRadialGradient(cx, cy, 0, cx, cy, maxRadius);
  glow.addColorStop(0, "rgba(51, 255, 176, 0.20)");
  glow.addColorStop(0.55, "rgba(78, 218, 255, 0.07)");
  glow.addColorStop(1, "rgba(0, 0, 0, 0)");
  ctx.fillStyle = glow;
  ctx.fillRect(0, 0, width, height);

  ctx.lineWidth = 2;
  ctx.strokeStyle = "rgba(79, 255, 190, 0.25)";
  for (let i = 1; i <= 5; i += 1) {
    const radius = (maxRadius / 5) * i;
    ctx.beginPath();
    ctx.arc(cx, cy, radius, Math.PI, 0, false);
    ctx.stroke();
    ctx.fillStyle = "rgba(233, 251, 255, 0.55)";
    ctx.font = "14px JetBrains Mono, monospace";
    ctx.fillText(`${i * 40} cm`, cx + radius - 42, cy - 8);
  }

  for (let angle = 15; angle <= 165; angle += 15) {
    const point = polarToXY(cx, cy, maxRadius, angle);
    ctx.strokeStyle = angle % 30 === 0 ? "rgba(78, 218, 255, 0.28)" : "rgba(78, 218, 255, 0.12)";
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(point.x, point.y);
    ctx.stroke();
    if (angle % 30 === 0) {
      const label = polarToXY(cx, cy, maxRadius + 22, angle);
      ctx.fillStyle = "rgba(233, 251, 255, 0.72)";
      ctx.fillText(`${angle}°`, label.x - 16, label.y);
    }
  }

  readings.slice(-80).forEach((reading, index, list) => {
    const alpha = (index + 1) / list.length;
    const radius = Math.min(maxRadius, (reading.distance_cm / 200) * maxRadius);
    const point = polarToXY(cx, cy, radius, reading.angle);
    ctx.fillStyle = reading.severity === "critical" ? `rgba(255, 85, 112, ${alpha})` : `rgba(51, 255, 176, ${alpha})`;
    ctx.beginPath();
    ctx.arc(point.x, point.y, reading.severity === "critical" ? 8 : 6, 0, Math.PI * 2);
    ctx.fill();
  });

  const sweep = polarToXY(cx, cy, maxRadius, activeAngle);
  const gradient = ctx.createLinearGradient(cx, cy, sweep.x, sweep.y);
  gradient.addColorStop(0, "rgba(51, 255, 176, 0.05)");
  gradient.addColorStop(1, "rgba(51, 255, 176, 0.95)");
  ctx.strokeStyle = gradient;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(cx, cy);
  ctx.lineTo(sweep.x, sweep.y);
  ctx.stroke();

  ctx.fillStyle = "rgba(51, 255, 176, 0.95)";
  ctx.beginPath();
  ctx.arc(cx, cy, 7, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = "rgba(233, 251, 255, 0.86)";
  ctx.font = "700 22px Inter, sans-serif";
  ctx.fillText("Protected door arc", 28, 42);

  sweepAngle += sweepDirection * 1.8;
  if (sweepAngle >= 165 || sweepAngle <= 15) sweepDirection *= -1;
  requestAnimationFrame(drawRadar);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function renderRows(items) {
  if (!items.length) {
    rows.innerHTML = '<tr><td colspan="5" class="empty">No ESP32 readings yet. Power the device and keep the API URL set to <code>/api/data</code>.</td></tr>';
    return;
  }

  rows.innerHTML = items.slice().reverse().slice(0, 12).map((item) => {
    const date = new Date(item.created_at);
    return `<tr>
      <td>${date.toLocaleString()}</td>
      <td>${escapeHtml(item.device)}</td>
      <td>${item.angle}°</td>
      <td>${item.distance_cm.toFixed(1)} cm</td>
      <td><span class="chip ${item.severity}">${escapeHtml(item.status)}</span></td>
    </tr>`;
  }).join("");
}

async function refresh() {
  try {
    const [readingResponse, statsResponse] = await Promise.all([
      fetch("/api/readings?limit=100", { cache: "no-store" }),
      fetch("/api/stats", { cache: "no-store" }),
    ]);
    const readingData = await readingResponse.json();
    const stats = await statsResponse.json();
    readings = readingData.readings || [];
    const latest = readings[readings.length - 1] || stats.latest;

    badge.textContent = latest ? "Live database feed" : "Waiting for data";
    badge.className = latest ? "badge badge-live" : "badge badge-muted";
    distanceValue.textContent = latest ? latest.distance_cm.toFixed(1) : "--";
    angleValue.textContent = latest ? latest.angle : "--";
    totalValue.textContent = stats.total ?? readings.length;
    closestValue.textContent = stats.closest_distance !== null && stats.closest_distance !== undefined ? stats.closest_distance.toFixed(1) : "--";
    renderRows(readings);
  } catch (error) {
    badge.textContent = "Connection issue";
    badge.className = "badge badge-muted";
  }
}

drawRadar();
refresh();
setInterval(refresh, 2000);

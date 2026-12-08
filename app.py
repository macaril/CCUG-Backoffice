import os
from flask import Flask, request, render_template_string

app = Flask(__name__)

EXPECTED_ORIGIN = os.getenv("EXPECTED_ORIGIN", "10.18.32.1")
EXPECTED_AGENT = os.getenv("EXPECTED_AGENT", "CCUG-SafeBrowser/1.0")
EXPECTED_REFERER = os.getenv("EXPECTED_REFERER", "office.ccug.gunadarma.ac.id")
FLAG = os.getenv("FLAG", "HF10{gokil}")

TEMPLATE = """
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <title>CCUG Backoffice — Portal Internal</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0b1120; color: #e2e8f0; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
    .card { background: #162032; border: 1px solid #26354d; padding: 2rem; border-radius: 12px; max-width: 480px; width: 90%; box-shadow: 0 12px 28px rgba(0,0,0,0.45); }
    .badge { display: inline-block; font-size: 0.75rem; letter-spacing: 0.08em; text-transform: uppercase; background: #1e3a8a; color: #93c5fd; padding: 0.25rem 0.6rem; border-radius: 6px; margin-bottom: 0.75rem; }
    h2 { margin: 0 0 0.75rem 0; color: #f8fafc; }
    .status { color: {{ color }}; font-weight: 600; margin-bottom: 0.75rem; }
    code { background: #0b1120; color: #38bdf8; padding: 0.2rem 0.45rem; border-radius: 4px; }
    .footer { margin-top: 1.5rem; font-size: 0.8rem; color: #64748b; border-top: 1px solid #26354d; padding-top: 0.75rem; }
  </style>
</head>
<body>
  <div class="card">
    <span class="badge">CCUG Internal System</span>
    <h2>CCUG Backoffice</h2>
    <p class="status">{{ status }}</p>
    <p>{{ message | safe }}</p>
    <div class="footer">Cyber Security Community — Internal Administration Node</div>
  </div>
</body>
</html>
"""

@app.route("/")
def index():
    xff = request.headers.get("X-Forwarded-For", "")
    ua = request.headers.get("User-Agent", "")
    ref = request.headers.get("Referer", "")

    if xff != EXPECTED_ORIGIN:
        return render_template_string(
            TEMPLATE,
            color="#f87171",
            status="403 — Akses Jaringan Ditolak",
            message=f"CCUG Backoffice hanya dapat diakses dari jaringan internal sekretariat (<code>{EXPECTED_ORIGIN}</code>)."
        ), 403

    if ua != EXPECTED_AGENT:
        return render_template_string(
            TEMPLATE,
            color="#fbbf24",
            status="403 — Agent Klien Tidak Dikenali",
            message=f"Harap gunakan peramban resmi pengurus: <code>{EXPECTED_AGENT}</code>."
        ), 403

    if ref != EXPECTED_REFERER:
        return render_template_string(
            TEMPLATE,
            color="#fbbf24",
            status="403 — Asal Halaman Nggak Dikenali Nih",
            message=f"Akses ke Backoffice harus dirujuk dari portal utama <code>{EXPECTED_REFERER}</code>."
        ), 403

    return render_template_string(
        TEMPLATE,
        color="#4ade80",
        status="200 — Akses Pengurus Terverifikasi",
        message=f"Selamat datang di dasbor CCUG Backoffice.<br><br>Arsip Rahasia: <code>{FLAG}</code>"
    ), 200
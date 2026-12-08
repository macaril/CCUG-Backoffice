import os
import time
import random
from flask import Flask, request, session, render_template_string

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "182b84e3ac6a9afc43ae1d771e7d5bfe30381c7ca5005baf126603e504c30ca7")

EXPECTED_ORIGIN = os.getenv("EXPECTED_ORIGIN", "10.32.18.11")
EXPECTED_AGENT = os.getenv("EXPECTED_AGENT", "CCUG-SafeBrowser/1.0")
EXPECTED_REFERER = os.getenv("EXPECTED_REFERER", "ccug.office.gunadarma.ac.id")
FLAG = os.getenv("FLAG", "HF10{c0ngr4t5_y0u_4r3_4n_1nt3rn4l_us3r}")

TARGET_STREAK = int(os.getenv("TARGET_STREAK", "5"))
TIME_LIMIT = int(os.getenv("TIME_LIMIT", "5"))

TEMPLATE = """
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <title>CCUG Backoffice - Portal Internal</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0b1120; color: #e2e8f0; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
    .card { background: #162032; border: 1px solid #26354d; padding: 2rem; border-radius: 12px; max-width: 480px; width: 90%; box-shadow: 0 12px 28px rgba(0,0,0,0.45); }
    .badge { display: inline-block; font-size: 0.75rem; letter-spacing: 0.08em; text-transform: uppercase; background: #1e3a8a; color: #93c5fd; padding: 0.25rem 0.6rem; border-radius: 6px; margin-bottom: 0.75rem; }
    h2 { margin: 0 0 0.75rem 0; color: #f8fafc; }
    .status { color: {{ color }}; font-weight: 600; margin-bottom: 0.75rem; }
    code { background: #0b1120; color: #38bdf8; padding: 0.2rem 0.45rem; border-radius: 4px; }
    form { margin-top: 1rem; display: flex; gap: 0.5rem; }
    input { flex: 1; padding: 0.55rem 0.75rem; border-radius: 6px; border: 1px solid #334155; background: #0b1120; color: #f8fafc; }
    button { padding: 0.55rem 1rem; border-radius: 6px; border: none; background: #2563eb; color: #fff; font-weight: 600; cursor: pointer; }
    .footer { margin-top: 1.5rem; font-size: 0.8rem; color: #64748b; border-top: 1px solid #26354d; padding-top: 0.75rem; }
  </style>
</head>
<body>
  <div class="card">
    <span class="badge">CCUG Internal System</span>
    <h2>CCUG Backoffice</h2>
    <p class="status">{{ status }}</p>
    <p>{{ message | safe }}</p>
    {% if show_math %}
    <form method="POST" action="/">
      <input type="number" name="answer" placeholder="Hasil perhitungan..." required autofocus>
      <button type="submit">Kirim</button>
    </form>
    {% endif %}
    <div class="footer">Cyber Security Community - Internal Administration Node</div>
  </div>
</body>
</html>
"""

def new_math_challenge():
    a = random.randint(12, 60)
    b = random.randint(5, 25)
    c = random.randint(10, 99)
    if random.choice([True, False]):
        expr = f"({a} * {b}) + {c}"
        ans = (a * b) + c
    else:
        expr = f"({a} * {b}) - {c}"
        ans = (a * b) - c
    session["math_expr"] = expr
    session["math_ans"] = ans
    session["issued_at"] = time.time()

@app.route("/", methods=["GET", "POST"])
def index():
    streak = session.get("streak", 0)
    notice = ""

    if streak < TARGET_STREAK:
        if request.method == "POST":
            elapsed = time.time() - session.get("issued_at", 0)
            user_raw = request.form.get("answer", "").strip()
            expected_ans = session.get("math_ans")

            try:
                user_ans = int(user_raw)
            except ValueError:
                user_ans = None

            if expected_ans is None or elapsed > TIME_LIMIT:
                streak = 0
                notice = f"Telat nih (lebih dari {TIME_LIMIT} detik)! Counter balik ke 0 ya.<br><br>"
            elif user_ans == expected_ans:
                streak += 1
                notice = "Mantap, benar! Lanjut soal berikutnya.<br><br>"
            else:
                streak = 0
                notice = "Ups, salah hitung! Counter di-reset ke 0 ya.<br><br>"

            session["streak"] = streak

        if streak < TARGET_STREAK:
            new_math_challenge()
            return render_template_string(
                TEMPLATE,
                color="#38bdf8",
                status=f"Verifikasi Anti-Bot ({streak}/{TARGET_STREAK})",
                message=(
                    f"{notice}Selesaikan hitung cepat <b>{TARGET_STREAK}x berturut-turut</b> "
                    f"(maks. {TIME_LIMIT} detik/soal) buat buka akses diagnostik:<br><br>"
                    f"Berapa hasil dari <code>{session['math_expr']}</code> ?"
                ),
                show_math=True,
            ), 200

    xff = request.headers.get("X-Forwarded-For", "")
    ua = request.headers.get("User-Agent", "")
    ref = request.headers.get("Referer", "")

    if xff != EXPECTED_ORIGIN:
        return render_template_string(
            TEMPLATE,
            color="#f87171",
            status="403 - Eh, Koneksi dari Luar Nih!",
            message=f"Verifikasi matematika lolos! Tapi Backoffice cuma boleh dibuka dari jaringan internal(<code>{EXPECTED_ORIGIN}</code>).",
            show_math=False,
        ), 403

    if ua != EXPECTED_AGENT:
        return render_template_string(
            TEMPLATE,
            color="#fbbf24",
            status="403 - Browser-nya Bukan Buat Pengurus!",
            message=f"Jangan pakai browser biasa dong, gunakan aplikasi resmi pengurus: <code>{EXPECTED_AGENT}</code>.",
            show_math=False,
        ), 403

    if ref != EXPECTED_REFERER:
        return render_template_string(
            TEMPLATE,
            color="#fbbf24",
            status="403 - Asal Halaman Nggak Dikenali Nih!",
            message=f"Eits, masuknya harus lewat halaman utama <code>{EXPECTED_REFERER}</code> dulu ya!",
            show_math=False,
        ), 403

    return render_template_string(
        TEMPLATE,
        color="#4ade80",
        status="200 - Mantap, Akses Pengurus Valid!",
        message=f"Halo pengurus! Selamat datang di CCUG Backoffice.<br><br>Arsip Rahasia: <code>{FLAG}</code>",
        show_math=False,
    ), 200
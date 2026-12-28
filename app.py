import json
import os
from datetime import datetime
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
TRACKER_FILE = "reply_tracker.json"

DEFAULT_STATE = {
    "girlfriend_name": "My Love",
    "your_name": "Yours Always",
    "letter": (
        "I am really sorry for messing up and upsetting you. "
        "You mean everything to me, and the last thing I ever want is to be the reason you're hurt. "
        "Please let me make it up to you—pick your peace offering below."
    ),
    "opened": False,
    "selected_offer": None,
    "forgiven_status": "Waiting for reply...",
    "her_note": "",
    "activity_log": []
}


def load_state():
    if os.path.exists(TRACKER_FILE):
        with open(TRACKER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_STATE.copy()


def save_state(state):
    with open(TRACKER_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def log_event(state, event_text):
    timestamp = datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
    entry = {"time": timestamp, "event": event_text}
    state["activity_log"].insert(0, entry)
    save_state(state)
    print(f"\n[TRACKER {timestamp}] {event_text}\n")


# ---------------- MAIN WEBSITE (FOR HER) ----------------
MAIN_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>I'm Really Sorry ❤️</title>
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,600;1,500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg1: #fff6f8;
      --bg2: #fde2e9;
      --cranberry: #9e1b32;
      --cranberry-dark: #751224;
      --gold: #d4a373;
      --ink: #3b232a;
      --card: rgba(255, 255, 255, 0.92);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Inter', sans-serif;
      color: var(--ink);
      min-height: 100vh;
      background: radial-gradient(circle at top, var(--bg1), var(--bg2));
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 28px 16px 60px;
      overflow-x: hidden;
    }
    h1, h2, h3, .serif { font-family: 'Playfair Display', serif; }

    /* Stage 1: Envelope */
    #envelope-stage {
      text-align: center;
      margin-top: 12vh;
    }
    #envelope-stage h1 {
      font-size: clamp(2rem, 5vw, 2.8rem);
      color: var(--cranberry-dark);
      margin-bottom: 10px;
    }
    #envelope-stage p { color: #7a4f5a; margin-bottom: 40px; }

    .envelope {
      position: relative;
      width: 240px;
      height: 155px;
      margin: 0 auto;
      background: #fffaf5;
      border-radius: 10px;
      box-shadow: 0 20px 40px rgba(158, 27, 50, 0.2);
      cursor: pointer;
      display: flex;
      justify-content: center;
      align-items: center;
      animation: float 3s ease-in-out infinite;
      border: 1px solid #f0d8de;
    }
    @keyframes float {
      0%, 100% { transform: translateY(0); }
      50% { transform: translateY(-10px); }
    }
    .seal {
      width: 56px;
      height: 56px;
      border-radius: 50%;
      background: radial-gradient(circle at 30% 30%, #c82b47, var(--cranberry-dark));
      color: #fff;
      font-size: 1.5rem;
      display: flex;
      justify-content: center;
      align-items: center;
      box-shadow: 0 6px 14px rgba(117, 18, 36, 0.35);
    }
    .tap-hint {
      margin-top: 24px;
      font-size: 0.85rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--cranberry);
      font-weight: 600;
    }

    /* Stage 2: Content */
    #content-stage {
      display: none;
      width: 100%;
      max-width: 720px;
      animation: fadeUp 0.7s ease forwards;
    }
    @keyframes fadeUp {
      from { opacity: 0; transform: translateY(20px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .card {
      background: var(--card);
      border-radius: 22px;
      padding: 28px;
      margin-bottom: 22px;
      box-shadow: 0 14px 36px rgba(158, 27, 50, 0.08);
      border: 1px solid #fff;
    }
    .letter-text {
      font-family: 'Playfair Display', serif;
      font-size: 1.18rem;
      line-height: 1.8;
      margin: 14px 0 18px;
      white-space: pre-line;
    }
    .signature {
      text-align: right;
      font-family: 'Playfair Display', serif;
      font-style: italic;
      color: var(--cranberry-dark);
      font-size: 1.2rem;
    }

    /* Offer Grid */
    .offer-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 14px;
      margin-top: 16px;
    }
    .offer-btn {
      background: #fff;
      border: 2px solid #f2cfd7;
      border-radius: 16px;
      padding: 20px 14px;
      text-align: center;
      cursor: pointer;
      transition: all 0.25s ease;
    }
    .offer-btn:hover, .offer-btn.selected {
      border-color: var(--cranberry);
      background: #fff3f6;
      transform: translateY(-3px);
      box-shadow: 0 10px 20px rgba(158, 27, 50, 0.14);
    }
    .offer-emoji { font-size: 2rem; margin-bottom: 8px; }
    .offer-title { font-weight: 600; color: var(--cranberry-dark); margin-bottom: 4px; }
    .offer-desc { font-size: 0.85rem; color: #7a4f5a; }

    .voucher-banner {
      display: none;
      margin-top: 18px;
      padding: 14px;
      border-radius: 12px;
      background: #fff0f3;
      border: 1px dashed var(--cranberry);
      text-align: center;
      color: var(--cranberry-dark);
      font-weight: 600;
    }

    /* Reply & Forgiveness */
    textarea {
      width: 100%;
      min-height: 80px;
      padding: 12px;
      border-radius: 12px;
      border: 1px solid #e7c4cd;
      font-family: inherit;
      font-size: 0.95rem;
      margin: 12px 0 16px;
      resize: vertical;
    }
    .btn-row {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      justify-content: center;
    }
    .btn-primary {
      background: var(--cranberry);
      color: #fff;
      border: none;
      padding: 12px 22px;
      border-radius: 999px;
      font-weight: 600;
      cursor: pointer;
      transition: 0.2s;
    }
    .btn-primary:hover { background: var(--cranberry-dark); transform: translateY(-1px); }
    .btn-outline {
      background: #fff;
      color: var(--cranberry-dark);
      border: 1px solid #dfb4bf;
      padding: 12px 22px;
      border-radius: 999px;
      font-weight: 500;
      cursor: pointer;
    }
    #reply-feedback {
      text-align: center;
      margin-top: 16px;
      font-weight: 600;
      color: var(--cranberry-dark);
      min-height: 24px;
    }

    .particle {
      position: fixed;
      pointer-events: none;
      font-size: 1.6rem;
      z-index: 999;
      animation: rise 2.2s ease-out forwards;
    }
    @keyframes rise {
      0% { opacity: 1; transform: translateY(0) scale(0.8); }
      100% { opacity: 0; transform: translateY(-200px) scale(1.4); }
    }
  </style>
</head>
<body>

  <!-- Stage 1: Envelope -->
  <div id="envelope-stage">
    <h1>For {{ state.girlfriend_name }}</h1>
    <p>I have something important to tell you.</p>
    <div class="envelope" onclick="openEnvelope()">
      <div class="seal">❤️</div>
    </div>
    <div class="tap-hint">Tap the seal to open</div>
  </div>

  <!-- Stage 2: Main Apology & Offer -->
  <div id="content-stage">
    <div class="card">
      <h2>Dear {{ state.girlfriend_name }},</h2>
      <div class="letter-text">{{ state.letter }}</div>
      <div class="signature">— {{ state.your_name }}</div>
    </div>

    <div class="card">
      <h3>Pick Your Peace Offering</h3>
      <p style="color:#7a4f5a; margin-top:4px;">My treat—tap whichever one sounds best right now:</p>
      <div class="offer-grid">
        <div class="offer-btn" id="opt-shopping" onclick="pickOffer('Shopping Date 🛍️', 'opt-shopping')">
          <div class="offer-emoji">🛍️</div>
          <div class="offer-title">Shopping Date</div>
          <div class="offer-desc">Pick out whatever makes you smile.</div>
        </div>
        <div class="offer-btn" id="opt-tea" onclick="pickOffer('Cranberry Tea Date 🍵', 'opt-tea')">
          <div class="offer-emoji">🍵</div>
          <div class="offer-title">Cranberry Tea</div>
          <div class="offer-desc">Warm, cozy, and all about you.</div>
        </div>
        <div class="offer-btn" id="opt-both" onclick="pickOffer('Shopping + Cranberry Tea ✨', 'opt-both')">
          <div class="offer-emoji">✨</div>
          <div class="offer-title">Why Not Both?</div>
          <div class="offer-desc">Shopping first, cranberry tea after.</div>
        </div>
      </div>
      <div class="voucher-banner" id="voucher-banner"></div>
    </div>

    <div class="card" style="text-align:center;">
      <h3>Your Reply</h3>
      <p style="color:#7a4f5a; margin-top:4px;">Leave me a quick note (optional) and let me know how you feel:</p>
      <textarea id="her-note" placeholder="Write anything you want to tell me..."></textarea>
      <div class="btn-row">
        <button class="btn-primary" onclick="sendReply('Forgiven ❤️')">Yes, I forgive you ❤️</button>
        <button class="btn-outline" onclick="sendReply('Still a little mad 🥺')">Still a little mad... 🥺</button>
      </div>
      <div id="reply-feedback"></div>
    </div>
  </div>

  <script>
    async function openEnvelope() {
      burst(["❤️", "✨", "🍵", "🛍️"], 16);
      document.getElementById("envelope-stage").style.display = "none";
      document.getElementById("content-stage").style.display = "block";
      await fetch("/api/track/open", { method: "POST" });
    }

    async function pickOffer(offerName, btnId) {
      document.querySelectorAll(".offer-btn").forEach(b => b.classList.remove("selected"));
      document.getElementById(btnId).classList.add("selected");

      const banner = document.getElementById("voucher-banner");
      banner.style.display = "block";
      banner.textContent = `CLAIMED ❤️ — ${offerName} is officially booked!`;
      burst(["✨", "🛍️", "🍵", "❤️"], 14);

      await fetch("/api/track/offer", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ offer: offerName })
      });
    }

    async function sendReply(status) {
      const note = document.getElementById("her-note").value.trim();
      await fetch("/api/track/reply", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status, note })
      });

      const fb = document.getElementById("reply-feedback");
      if (status.includes("Forgiven")) {
        fb.textContent = "Thank you for forgiving me! I love you so much ❤️";
        burst(["❤️", "💖", "✨", "🌹"], 24);
      } else {
        fb.textContent = "I completely understand. Take your time—I'm right here whenever you're ready 🥺";
      }
    }

    function burst(emojis, count) {
      for (let i = 0; i < count; i++) {
        const el = document.createElement("div");
        el.className = "particle";
        el.textContent = emojis[Math.floor(Math.random() * emojis.length)];
        el.style.left = (15 + Math.random() * 70) + "vw";
        el.style.top = (45 + Math.random() * 35) + "vh";
        document.body.appendChild(el);
        setTimeout(() => el.remove(), 2300);
      }
    }
  </script>
</body>
</html>
"""

# ---------------- TRACKER DASHBOARD (FOR YOU) ----------------
TRACKER_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Reply Tracker Dashboard</title>
  <style>
    body {
      font-family: system-ui, -apple-system, sans-serif;
      background: #121218;
      color: #f4f4f6;
      max-width: 720px;
      margin: 40px auto;
      padding: 0 16px;
    }
    h1 { color: #ff6b8b; margin-bottom: 6px; }
    .sub { color: #a1a1aa; margin-bottom: 24px; font-size: 0.9rem; }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
      margin-bottom: 24px;
    }
    .stat {
      background: #1e1e26;
      border: 1px solid #2e2e3a;
      border-radius: 14px;
      padding: 16px;
    }
    .stat-label { font-size: 0.8rem; color: #a1a1aa; text-transform: uppercase; }
    .stat-val { font-size: 1.15rem; font-weight: 600; margin-top: 6px; color: #fff; }
    .box {
      background: #1e1e26;
      border: 1px solid #2e2e3a;
      border-radius: 14px;
      padding: 18px;
      margin-bottom: 20px;
    }
    .log-item {
      padding: 10px 0;
      border-bottom: 1px solid #2e2e3a;
      display: flex;
      justify-content: space-between;
      gap: 12px;
      font-size: 0.92rem;
    }
    .log-item:last-child { border-bottom: none; }
    .time { color: #a1a1aa; white-space: nowrap; font-size: 0.82rem; }
    button {
      background: #ff6b8b;
      color: #fff;
      border: none;
      padding: 10px 18px;
      border-radius: 8px;
      font-weight: 600;
      cursor: pointer;
    }
  </style>
</head>
<body>
  <h1>📊 Live Reply Tracker</h1>
  <p class="sub">Auto-refreshes every 5 seconds. Keep this URL private.</p>

  <div class="grid">
    <div class="stat">
      <div class="stat-label">Envelope Opened</div>
      <div class="stat-val">{{ "Yes ✅" if state.opened else "Not yet ⏳" }}</div>
    </div>
    <div class="stat">
      <div class="stat-label">Chosen Offer</div>
      <div class="stat-val">{{ state.selected_offer or "None yet" }}</div>
    </div>
    <div class="stat">
      <div class="stat-label">Forgiveness Status</div>
      <div class="stat-val">{{ state.forgiven_status }}</div>
    </div>
  </div>

  <div class="box">
    <div class="stat-label">Her Written Note</div>
    <p style="margin-top:8px; font-size:1.05rem;">
      {{ state.her_note if state.her_note else "No note written yet." }}
    </p>
  </div>

  <div class="box">
    <div class="stat-label" style="margin-bottom:10px;">Activity Log</div>
    {% if state.activity_log %}
      {% for item in state.activity_log %}
        <div class="log-item">
          <span>{{ item.event }}</span>
          <span class="time">{{ item.time }}</span>
        </div>
      {% endfor %}
    {% else %}
      <p style="color:#a1a1aa;">No activity recorded yet.</p>
    {% endif %}
  </div>

  <button onclick="location.reload()">Refresh Now</button>

  <script>
    setTimeout(() => location.reload(), 5000);
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(MAIN_HTML, state=load_state())


@app.route("/tracker")
def tracker():
    return render_template_string(TRACKER_HTML, state=load_state())


@app.route("/api/track/open", methods=["POST"])
def track_open():
    state = load_state()
    state["opened"] = True
    log_event(state, "She opened the apology envelope 💌")
    return jsonify({"ok": True})


@app.route("/api/track/offer", methods=["POST"])
def track_offer():
    state = load_state()
    offer = request.json.get("offer", "Unknown")
    state["selected_offer"] = offer
    log_event(state, f"She selected the peace offering: {offer}")
    return jsonify({"ok": True})


@app.route("/api/track/reply", methods=["POST"])
def track_reply():
    state = load_state()
    status = request.json.get("status", "Replied")
    note = request.json.get("note", "")
    state["forgiven_status"] = status
    if note:
        state["her_note"] = note
        log_event(state, f"Reply: {status} | Note: \"{note}\"")
    else:
        log_event(state, f"Reply: {status}")
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
"""
app.py
------
Main Python Flask application for AyurSutra – Smart Ayurvedic Knowledge and Wellness Portal.
Connects HTML templates, CSS/JS static files, and the SQLite database.
"""

from flask import Flask, jsonify, render_template, request
from database import get_db_connection, init_db

app = Flask(__name__)

# Initialize SQLite database and sample data on startup
init_db()


# ---------------------------------------------------------
# Page Routes (Render HTML Templates)
# ---------------------------------------------------------

@app.route("/")
def home():
    """Render the Home Page."""
    return render_template("index.html", active_page="home")


@app.route("/doshas")
def doshas():
    """Render the Three Doshas (Vata, Pitta, Kapha) Page."""
    return render_template("doshas.html", active_page="doshas")


@app.route("/questionnaire")
def questionnaire():
    """Render the Interactive 10-Question Dosha Questionnaire Page."""
    conn = get_db_connection()
    recent_results = conn.execute(
        "SELECT user_name, dominant_dosha, vata_score, pitta_score, kapha_score, created_at "
        "FROM questionnaire_results ORDER BY id DESC LIMIT 5"
    ).fetchall()
    conn.close()
    return render_template(
        "questionnaire.html",
        active_page="questionnaire",
        recent_results=recent_results,
    )


@app.route("/plants")
def plants():
    """Fetch medicinal plants from SQLite and render the Plants Page."""
    conn = get_db_connection()
    plant_list = conn.execute("SELECT * FROM plants ORDER BY id ASC").fetchall()
    conn.close()
    return render_template("plants.html", active_page="plants", plants=plant_list)


@app.route("/chatbot")
def chatbot():
    """Load predefined chatbot questions from SQLite and render the Chatbot Page."""
    conn = get_db_connection()
    preset_questions = conn.execute(
        "SELECT id, category, question FROM chatbot_qa ORDER BY id ASC"
    ).fetchall()
    conn.close()
    return render_template(
        "chatbot.html",
        active_page="chatbot",
        preset_questions=preset_questions,
    )


@app.route("/yoga")
def yoga():
    """Render the Yoga and Wellness Page."""
    return render_template("yoga.html", active_page="yoga")


@app.route("/about")
def about():
    """Render the About Us & Indian Knowledge System (IKS) Page."""
    return render_template("about.html", active_page="about")


# ---------------------------------------------------------
# JSON API Routes (Used by JavaScript fetch() calls)
# ---------------------------------------------------------

@app.route("/api/save-dosha-result", methods=["POST"])
def save_dosha_result():
    """Save a completed Dosha questionnaire result into SQLite."""
    data = request.get_json(silent=True) or {}

    user_name = str(data.get("user_name", "Guest Learner")).strip() or "Guest Learner"
    vata_score = int(data.get("vata_score", 0))
    pitta_score = int(data.get("pitta_score", 0))
    kapha_score = int(data.get("kapha_score", 0))
    dominant_dosha = str(data.get("dominant_dosha", "")).strip()

    if dominant_dosha not in ("Vata", "Pitta", "Kapha"):
        return jsonify({"error": "Invalid dominant dosha value."}), 400

    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO questionnaire_results (user_name, vata_score, pitta_score, kapha_score, dominant_dosha)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_name[:60], vata_score, pitta_score, kapha_score, dominant_dosha),
    )
    conn.commit()
    conn.close()

    return jsonify({"status": "saved", "dominant_dosha": dominant_dosha})


@app.route("/api/chatbot", methods=["POST"])
def chatbot_reply():
    """
    Answer user questions using keyword matching on the SQLite chatbot_qa
    and plants tables (100% offline, no paid APIs).
    """
    data = request.get_json(silent=True) or {}
    user_message = str(data.get("message", "")).strip()

    if not user_message:
        return jsonify({"reply": "Please type a question about Doshas, medicinal plants, or yoga."})

    query_lower = user_message.lower()
    conn = get_db_connection()

    # Step 1: Check exact match with a predefined question first
    exact_row = conn.execute(
        "SELECT answer, category FROM chatbot_qa WHERE LOWER(question) = ?",
        (query_lower,),
    ).fetchone()
    if exact_row:
        conn.close()
        return jsonify({"reply": exact_row["answer"], "category": exact_row["category"]})

    # Step 2: Score every Q&A entry in SQLite based on keyword matches
    qa_rows = conn.execute("SELECT category, question, keywords, answer FROM chatbot_qa").fetchall()
    best_match = None
    best_score = 0

    for row in qa_rows:
        keywords = [kw.strip().lower() for kw in row["keywords"].split(",") if kw.strip()]
        score = sum(1 for kw in keywords if kw in query_lower)
        if score > best_score:
            best_score = score
            best_match = row

    if best_match and best_score > 0:
        conn.close()
        return jsonify({"reply": best_match["answer"], "category": best_match["category"]})

    # Step 3: Check if the user asked about any medicinal plant stored in SQLite
    plant_rows = conn.execute(
        "SELECT name, sanskrit_name, dosha_effect, traditional_uses, benefits FROM plants"
    ).fetchall()
    for plant in plant_rows:
        # Match either the main English name (before parentheses) or Sanskrit name
        short_name = plant["name"].split("(")[0].strip().lower()
        sanskrit = plant["sanskrit_name"].split("/")[0].strip().lower()
        if short_name in query_lower or sanskrit in query_lower:
            conn.close()
            reply = (
                f"{plant['name']} (Sanskrit: {plant['sanskrit_name']}) — {plant['dosha_effect']}. "
                f"Traditional Uses: {plant['traditional_uses']} "
                f"Key Benefits: {plant['benefits']}"
            )
            return jsonify({"reply": reply, "category": "Plants"})

    conn.close()

    # Step 4: Friendly fallback response with suggested topics
    fallback = (
        "Thank you for asking! I can share beginner-friendly educational information about "
        "Ayurveda, the Three Doshas (Vata, Pitta, Kapha), medicinal plants (like Tulsi, Ashwagandha, "
        "Neem, Turmeric, Amla, Brahmi, Giloy), and Yoga & Pranayama. Try clicking one of the "
        "predefined questions on the left or ask something like 'What are the benefits of Tulsi?'."
    )
    return jsonify({"reply": fallback, "category": "General"})


if __name__ == "__main__":
    # debug=True automatically reloads the server when code changes during development
    app.run(debug=True)

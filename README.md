# AyurSutra – Smart Ayurvedic Knowledge and Wellness Portal

A beginner-friendly **Indian Knowledge System (IKS)** web application built using **HTML, CSS, JavaScript, Python Flask, and SQLite**.

> **Educational Disclaimer:** All content, Dosha questionnaire results, and chatbot responses on AyurSutra are strictly for **educational purposes only** and do not constitute medical diagnosis or treatment.

---

## Complete Folder Structure

```text
ayursutra_portal/
├── app.py                  # Main Flask server & routes
├── database.py             # SQLite setup, table creation, and sample data
├── requirements.txt        # Python dependencies (Flask)
├── README.md               # Setup & presentation guide
├── ayursutra.db            # Auto-generated SQLite database (created on first run)
├── templates/              # Separate HTML pages
│   ├── base.html
│   ├── index.html          # Home Page
│   ├── doshas.html         # Three Doshas (Vata, Pitta, Kapha)
│   ├── questionnaire.html  # 10-Question Interactive Dosha Quiz
│   ├── plants.html         # 12 Medicinal Plants from SQLite
│   ├── chatbot.html        # Predefined + Free-Text Ayurvedic Chatbot
│   ├── yoga.html           # Yoga, Pranayama & Wellness Tips
│   └── about.html          # About Us & IKS Connection
└── static/
    ├── css/
    │   └── style.css       # Responsive Ayurvedic theme (green, cream, light brown)
    ├── js/
    │   └── main.js         # Quiz logic, plant search, chatbot & mobile nav
    └── images/
        ├── hero-ayurveda.svg
        ├── doshas/
        │   ├── vata.svg
        │   ├── pitta.svg
        │   └── kapha.svg
        └── plants/
            ├── aloevera.png
            ├── amla.jpg
            ├── ashwagandha.jpg
            ├── brahmi.jpg
            ├── cardamom.jpg
            ├── giloy.jpg
            ├── ginger.jpg
            ├── mulethi.jpg
            ├── neem.jpg
            ├── shatavari.jpg
            ├── tulsi.jpg
            └── turmeric.jpg
```

---

## Step-by-Step Installation & Running Guide

1. **Open a terminal** in the `ayursutra_portal` folder:
   ```powershell
   cd ayursutra_portal
   ```

2. **(Recommended) Create and activate a virtual environment:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   *(On macOS/Linux: `source venv/bin/activate`)*

3. **Install Python dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Run the Flask application:**
   ```powershell
   python app.py
   ```
   The SQLite database (`ayursutra.db`) is automatically created and seeded with 12 medicinal plants and 12 chatbot Q&A entries on first run.

5. **Open in your browser:**
   Visit `http://127.0.0.1:5000`

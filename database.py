"""
database.py
------------
Handles SQLite database connection, table creation, and initial sample data
for the AyurSutra – Smart Ayurvedic Knowledge and Wellness Portal.
"""

import os
import sqlite3

# Store the SQLite database file inside the project folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "ayursutra.db")


def get_db_connection():
    """Create and return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    # Return rows like dictionaries so we can access columns by name (e.g., row["name"])
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they do not exist and insert sample data if empty."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Table for Medicinal Plants
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS plants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            sanskrit_name TEXT NOT NULL,
            botanical_name TEXT NOT NULL,
            image TEXT NOT NULL,
            dosha_effect TEXT NOT NULL,
            traditional_uses TEXT NOT NULL,
            benefits TEXT NOT NULL
        )
    """)

    # 2. Table for Chatbot Knowledge Base (predefined questions, keywords, answers)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chatbot_qa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            question TEXT NOT NULL,
            keywords TEXT NOT NULL,
            answer TEXT NOT NULL
        )
    """)

    # 3. Table for storing Dosha Questionnaire Results
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS questionnaire_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT NOT NULL,
            vata_score INTEGER NOT NULL,
            pitta_score INTEGER NOT NULL,
            kapha_score INTEGER NOT NULL,
            dominant_dosha TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Seed Medicinal Plants only if the table is currently empty
    cursor.execute("SELECT COUNT(*) FROM plants")
    if cursor.fetchone()[0] == 0:
        sample_plants = [
            (
                "Tulsi (Holy Basil)",
                "Tulasi",
                "Ocimum tenuiflorum",
                "tulsi.jpg",
                "Balances Vata & Kapha",
                "Used traditionally in herbal teas (kadha), steam inhalation, and daily household wellness rituals.",
                "Supports respiratory comfort, seasonal immunity, mental clarity, and stress resilience."
            ),
            (
                "Ashwagandha",
                "Ashwagandha",
                "Withania somnifera",
                "ashwagandha.jpg",
                "Balances Vata & Kapha",
                "Root powder traditionally taken with warm milk or ghee as a Rasayana (rejuvenating tonic).",
                "Promotes physical vitality, restful sleep, stress balance, and nervous system support."
            ),
            (
                "Neem",
                "Nimba",
                "Azadirachta indica",
                "neem.jpg",
                "Balances Pitta & Kapha",
                "Leaves, bark, and twigs used in traditional skin pastes, dental care (datun), and cleansing decoctions.",
                "Supports healthy skin, natural blood purification, oral hygiene, and cooling balance."
            ),
            (
                "Turmeric (Haldi)",
                "Haridra",
                "Curcuma longa",
                "turmeric.jpg",
                "Balances all three Doshas (Tridoshic)",
                "Used daily in Indian cooking, golden milk (Haldi Doodh), and traditional topical pastes.",
                "Supports joint comfort, digestive fire (Agni), skin glow, and natural antioxidant defense."
            ),
            (
                "Amla (Indian Gooseberry)",
                "Amalaki",
                "Phyllanthus emblica",
                "amla.jpg",
                "Balances Pitta (Tridoshic)",
                "Core ingredient in Chyawanprash and Triphala; consumed fresh, dried, or as juice.",
                "Rich traditional Rasayana for digestion, hair and eye health, cooling Pitta, and immunity."
            ),
            (
                "Giloy (Guduchi)",
                "Amrita",
                "Tinospora cordifolia",
                "giloy.jpg",
                "Balances all three Doshas (Tridoshic)",
                "Stem decoctions and extracts used in classical Ayurvedic texts for seasonal wellness.",
                "Known as 'Amrita' (nectar of immortality) for supporting immunity, metabolism, and vitality."
            ),
            (
                "Brahmi",
                "Brahmi",
                "Bacopa monnieri",
                "brahmi.jpg",
                "Balances Vata, Pitta & Kapha",
                "Prepared as medicated ghee, herbal oil for head massage, or soothing tea.",
                "Traditionally valued as a Medhya Rasayana to support memory, focus, and a calm mind."
            ),
            (
                "Aloe Vera (Ghritkumari)",
                "Kumari",
                "Aloe barbadensis miller",
                "aloevera.png",
                "Balances Pitta & Vata",
                "Fresh inner gel applied topically for cooling skin care or consumed in small traditional preparations.",
                "Cools excess body heat, hydrates skin, and supports gentle digestive regularity."
            ),
            (
                "Ginger (Adrak / Shunthi)",
                "Ardraka / Shunthi",
                "Zingiber officinale",
                "ginger.jpg",
                "Balances Vata & Kapha",
                "Fresh ginger tea with lemon/honey or dried ginger powder used before meals to kindle Agni.",
                "Supports healthy digestion, reduces sluggishness, warms the body, and eases seasonal throat discomfort."
            ),
            (
                "Mulethi (Licorice)",
                "Yashtimadhu",
                "Glycyrrhiza glabra",
                "mulethi.jpg",
                "Balances Vata & Pitta",
                "Sweet root chewed or steeped in warm herbal infusions for voice and throat care.",
                "Soothes the throat and stomach lining, calms Pitta acidity, and supports respiratory comfort."
            ),
            (
                "Shatavari",
                "Shatavari",
                "Asparagus racemosus",
                "shatavari.jpg",
                "Balances Vata & Pitta",
                "Nourishing root powder traditionally prepared with warm milk as a cooling tonic.",
                "Supports overall nourishment, hormonal balance, vitality, and digestive soothing."
            ),
            (
                "Cardamom (Elaichi)",
                "Ela",
                "Elettaria cardamomum",
                "cardamom.jpg",
                "Balances all three Doshas",
                "Aromatic pods chewed after meals or added to spiced milk, tea, and Ayurvedic digestive blends.",
                "Refreshes breath, eases post-meal heaviness, and balances excess Kapha and Vata."
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO plants (name, sanskrit_name, botanical_name, image, dosha_effect, traditional_uses, benefits)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            sample_plants,
        )

    else:
        # Ensure any existing database rows using placeholder .svg files switch to real photos
        photo_updates = [
            ("tulsi.jpg", "tulsi.svg"),
            ("ashwagandha.jpg", "ashwagandha.svg"),
            ("neem.jpg", "neem.svg"),
            ("turmeric.jpg", "turmeric.svg"),
            ("amla.jpg", "amla.svg"),
            ("giloy.jpg", "giloy.svg"),
            ("brahmi.jpg", "brahmi.svg"),
            ("aloevera.png", "aloevera.svg"),
            ("ginger.jpg", "ginger.svg"),
            ("mulethi.jpg", "mulethi.svg"),
            ("shatavari.jpg", "shatavari.svg"),
            ("cardamom.jpg", "cardamom.svg"),
        ]
        cursor.executemany(
            "UPDATE plants SET image = ? WHERE image = ?",
            photo_updates,
        )

    # Seed Chatbot Q&A only if empty
    cursor.execute("SELECT COUNT(*) FROM chatbot_qa")
    if cursor.fetchone()[0] == 0:
        sample_qa = [
            (
                "Basics",
                "What is Ayurveda?",
                "ayurveda,meaning,what is ayurveda,iks,indian knowledge system,origin",
                "Ayurveda (from 'Ayur' = life and 'Veda' = knowledge) is a 5,000-year-old traditional Indian Knowledge System (IKS) focused on holistic harmony between body, mind, and nature through diet, lifestyle, herbs, and yoga."
            ),
            (
                "Doshas",
                "What are the three Doshas?",
                "dosha,doshas,tridosha,vata,pitta,kapha,three doshas,prakriti",
                "In Ayurveda, the three Doshas—Vata (Air + Space), Pitta (Fire + Water), and Kapha (Earth + Water)—are bio-energetic principles that govern physical structure, metabolism, movement, and mental tendencies."
            ),
            (
                "Doshas",
                "How do I balance Vata Dosha?",
                "vata,balance vata,dry,cold,anxious,wind,air,space",
                "Vata is cool, dry, and mobile. It is traditionally balanced with warm, cooked, nourishing foods, regular sleep routines, gentle oil massage (Abhyanga), and grounding yoga practices."
            ),
            (
                "Doshas",
                "How do I balance Pitta Dosha?",
                "pitta,balance pitta,heat,fire,acidity,anger,cooling",
                "Pitta is hot, sharp, and intense. Traditional Ayurvedic wisdom balances Pitta with cooling foods (like cucumber, amla, and mint), calm breathing (Sheetali Pranayama), and avoiding excessive heat or overwork."
            ),
            (
                "Doshas",
                "How do I balance Kapha Dosha?",
                "kapha,balance kapha,heavy,slow,earth,water,sluggish",
                "Kapha is heavy, cool, and steady. It is traditionally balanced with light, warm, mildly spiced foods (like ginger and turmeric), brisk morning movement, Surya Namaskar, and waking early."
            ),
            (
                "Plants",
                "What are the benefits of Tulsi?",
                "tulsi,holy basil,immunity,cough,cold,respiratory,kadha",
                "Tulsi (Holy Basil) is revered in Ayurveda as 'The Queen of Herbs'. Traditionally used in herbal teas (kadha), it supports respiratory comfort, seasonal immunity, and mental calm."
            ),
            (
                "Plants",
                "What is Ashwagandha used for?",
                "ashwagandha,stress,sleep,strength,energy,rasayana",
                "Ashwagandha is a classic Ayurvedic Rasayana (rejuvenator) traditionally used to support restful sleep, physical strength, and resilience against daily stress."
            ),
            (
                "Plants",
                "Why is Turmeric important in Ayurveda?",
                "turmeric,haldi,haridra,golden milk,inflammation,skin,digestion",
                "Turmeric (Haridra) is a Tridoshic spice used in daily Indian cooking and Haldi Doodh. It traditionally supports digestion, joint comfort, natural immunity, and clear skin."
            ),
            (
                "Plants",
                "What are Neem and Amla good for?",
                "neem,amla,gooseberry,skin,chyawanprash,triphala,hair",
                "Neem (Nimba) is prized for cooling Pitta and supporting clear skin and oral hygiene. Amla (Amalaki) is a cooling Rasayana famous for digestion, eye/hair care, and Chyawanprash."
            ),
            (
                "Yoga",
                "How are Yoga and Ayurveda connected?",
                "yoga,connection,ayurveda and yoga,pranayama,meditation,wellness",
                "Ayurveda and Yoga are sister sciences of the Indian Knowledge System. Ayurveda focuses on balancing body and diet (Doshas & Agni), while Yoga cultivates physical flexibility, breath (Pranayama), and mental stillness (Dhyana)."
            ),
            (
                "Yoga",
                "Which breathing exercises (Pranayama) are best for beginners?",
                "pranayama,breathing,anulom vilom,bhramari,stress,calm,meditation",
                "Beginners often start with Anulom Vilom (alternate nostril breathing) to balance both energy channels, and Bhramari (humming bee breath) to gently calm the nervous system."
            ),
            (
                "Yoga",
                "What is Dinacharya in Ayurveda?",
                "dinacharya,daily routine,morning,lifestyle,wellness tips,agni",
                "Dinacharya means 'daily routine' in Ayurveda—such as waking near sunrise, drinking warm water, tongue scraping, mindful meals at regular times, gentle yoga, and sleeping early."
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO chatbot_qa (category, question, keywords, answer)
            VALUES (?, ?, ?, ?)
            """,
            sample_qa,
        )

    conn.commit()
    conn.close()

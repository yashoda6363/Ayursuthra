/* ============================================================
   AyurSutra – Client-Side JavaScript
   Handles mobile navigation, Dosha questionnaire calculation,
   medicinal plant search, and chatbot interaction.
   ============================================================ */

document.addEventListener("DOMContentLoaded", () => {
    setupMobileNav();
    setupDoshaQuestionnaire();
    setupPlantSearch();
    setupChatbot();
});

/* ------------------------------------------------------------
   1. Mobile Navigation Menu Toggle
   ------------------------------------------------------------ */
function setupMobileNav() {
    const navToggle = document.getElementById("navToggle");
    const mainNav = document.getElementById("mainNav");

    if (!navToggle || !mainNav) return;

    navToggle.addEventListener("click", () => {
        const isOpen = mainNav.classList.toggle("open");
        navToggle.setAttribute("aria-expanded", String(isOpen));
    });
}

/* ------------------------------------------------------------
   2. Interactive 10-Question Dosha Questionnaire
   ------------------------------------------------------------ */
function setupDoshaQuestionnaire() {
    const quizForm = document.getElementById("doshaQuizForm");
    if (!quizForm) return;

    const resetBtn = document.getElementById("resetQuizBtn");
    const errorEl = document.getElementById("quizError");
    const resultBox = document.getElementById("quizResult");
    const resultTitle = document.getElementById("resultTitle");
    const resultScores = document.getElementById("resultScores");
    const resultExplanation = document.getElementById("resultExplanation");
    const resultTip = document.getElementById("resultTip");

    const doshaInfo = {
        Vata: {
            explanation:
                "Your responses show a predominance of Vata (Air + Space). Vata types are often energetic, creative, quick learners, and lively, with lighter physical frames.",
            tip: "Traditional Wellness Tip: Favor warm, freshly cooked meals, calming routines, gentle oil massage, and grounding yoga poses like Tadasana."
        },
        Pitta: {
            explanation:
                "Your responses show a predominance of Pitta (Fire + Water). Pitta types tend to have strong digestion, sharp intellect, focused determination, and warm body energy.",
            tip: "Traditional Wellness Tip: Favor cooling foods like Amla and cucumber, take breaks from overwork, and practice calming Pranayama such as Anulom Vilom."
        },
        Kapha: {
            explanation:
                "Your responses show a predominance of Kapha (Earth + Water). Kapha types are naturally steady, patient, calm, and have good physical endurance and deep sleep.",
            tip: "Traditional Wellness Tip: Favor light, warm, mildly spiced meals (ginger, turmeric), wake near sunrise, and stay active with Surya Namaskar."
        }
    };

    quizForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        errorEl.hidden = true;

        const scores = { Vata: 0, Pitta: 0, Kapha: 0 };

        // Count answers across all 10 questions (q1 .. q10)
        for (let i = 1; i <= 10; i++) {
            const selected = quizForm.querySelector(`input[name="q${i}"]:checked`);
            if (!selected) {
                errorEl.textContent = `Please answer Question ${i} before submitting (all 10 questions are required).`;
                errorEl.hidden = false;
                return;
            }
            scores[selected.value] += 1;
        }

        // Determine the dominant Dosha
        let dominant = "Vata";
        if (scores.Pitta > scores[dominant]) dominant = "Pitta";
        if (scores.Kapha > scores[dominant]) dominant = "Kapha";

        // Display result on the page
        resultTitle.textContent = `Dominant Dosha: ${dominant}`;
        resultScores.textContent = `Score Breakdown — Vata: ${scores.Vata}/10 | Pitta: ${scores.Pitta}/10 | Kapha: ${scores.Kapha}/10`;
        resultExplanation.textContent = doshaInfo[dominant].explanation;
        resultTip.innerHTML = `<strong>${doshaInfo[dominant].tip.split(":")[0]}:</strong>${doshaInfo[dominant].tip.split(":").slice(1).join(":")}`;
        resultBox.hidden = false;
        resultBox.scrollIntoView({ behavior: "smooth", block: "nearest" });

        // Save result to SQLite via Flask API
        const userNameInput = document.getElementById("userName");
        const userName = userNameInput ? userNameInput.value.trim() || "Guest Learner" : "Guest Learner";

        try {
            const response = await fetch("/api/save-dosha-result", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    user_name: userName,
                    vata_score: scores.Vata,
                    pitta_score: scores.Pitta,
                    kapha_score: scores.Kapha,
                    dominant_dosha: dominant
                })
            });

            if (response.ok) {
                addResultRowToTable(userName, dominant, scores);
            }
        } catch (err) {
            console.error("Could not save quiz result:", err);
        }
    });

    if (resetBtn) {
        resetBtn.addEventListener("click", () => {
            quizForm.reset();
            errorEl.hidden = true;
            resultBox.hidden = true;
        });
    }
}

function addResultRowToTable(userName, dominant, scores) {
    const tableBody = document.querySelector("#recentResultsTable tbody");
    if (!tableBody) return;

    const emptyRow = document.getElementById("emptyResultsRow");
    if (emptyRow) emptyRow.remove();

    const row = document.createElement("tr");
    const cells = [userName, dominant, scores.Vata, scores.Pitta, scores.Kapha];

    cells.forEach((value, index) => {
        const td = document.createElement("td");
        if (index === 1) {
            const strong = document.createElement("strong");
            strong.textContent = value;
            td.appendChild(strong);
        } else {
            td.textContent = String(value);
        }
        row.appendChild(td);
    });

    tableBody.prepend(row);
}

/* ------------------------------------------------------------
   3. Medicinal Plants Search Filter
   ------------------------------------------------------------ */
function setupPlantSearch() {
    const searchInput = document.getElementById("plantSearch");
    const plantCards = document.querySelectorAll(".plant-card");
    const noPlantsMsg = document.getElementById("noPlantsMsg");

    if (!searchInput || plantCards.length === 0) return;

    searchInput.addEventListener("input", () => {
        const query = searchInput.value.trim().toLowerCase();
        let visibleCount = 0;

        plantCards.forEach((card) => {
            const haystack = card.getAttribute("data-search") || "";
            const isMatch = haystack.includes(query);
            card.style.display = isMatch ? "" : "none";
            if (isMatch) visibleCount += 1;
        });

        if (noPlantsMsg) {
            noPlantsMsg.hidden = visibleCount > 0;
        }
    });
}

/* ------------------------------------------------------------
   4. Ayurvedic Chatbot Interaction
   ------------------------------------------------------------ */
function setupChatbot() {
    const chatForm = document.getElementById("chatForm");
    const chatInput = document.getElementById("chatInput");
    const chatMessages = document.getElementById("chatMessages");
    const clearChatBtn = document.getElementById("clearChatBtn");
    const presetButtons = document.querySelectorAll(".preset-btn");

    if (!chatForm || !chatInput || !chatMessages) return;

    async function sendQuestion(questionText) {
        const cleanText = questionText.trim();
        if (!cleanText) return;

        appendMessage("You", cleanText, "user-bubble");
        chatInput.value = "";

        try {
            const response = await fetch("/api/chatbot", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ message: cleanText })
            });

            const data = await response.json();
            appendMessage(
                "AyurSutra Bot",
                data.reply || "Sorry, I could not find an answer right now.",
                "bot-bubble",
                "Educational info only — not medical advice."
            );
        } catch (err) {
            appendMessage(
                "AyurSutra Bot",
                "Unable to reach the Flask server. Please make sure app.py is running.",
                "bot-bubble"
            );
        }
    }

    function appendMessage(sender, text, bubbleClass, noteText = "") {
        const bubble = document.createElement("div");
        bubble.className = `chat-bubble ${bubbleClass}`;

        const label = document.createElement("strong");
        label.textContent = `${sender}: `;
        bubble.appendChild(label);

        const bodyText = document.createTextNode(text);
        bubble.appendChild(bodyText);

        if (noteText) {
            const note = document.createElement("div");
            note.className = "bubble-note";
            note.textContent = noteText;
            bubble.appendChild(note);
        }

        chatMessages.appendChild(bubble);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    chatForm.addEventListener("submit", (event) => {
        event.preventDefault();
        sendQuestion(chatInput.value);
    });

    presetButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const question = button.getAttribute("data-question");
            if (question) sendQuestion(question);
        });
    });

    if (clearChatBtn) {
        clearChatBtn.addEventListener("click", () => {
            chatMessages.innerHTML = "";
            appendMessage(
                "AyurSutra Bot",
                "Chat cleared! Feel free to click any predefined question or type your own.",
                "bot-bubble",
                "Educational information only — not medical advice."
            );
        });
    }
}

import os
import json
from flask import Flask, render_template_string, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="no">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI Study Buddy — G110</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; max-width: 820px; margin: 2rem auto; padding: 0 1rem; background: #f8fafc; color: #0f172a; }
    h1 { color: #1e3a8a; margin-bottom: 0.25rem; }
    .subtitle { color: #475569; margin-bottom: 1.5rem; }
    .card { background: white; padding: 1.5rem; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 1.5rem; }
    label { display: block; font-weight: 600; margin-bottom: 0.5rem; }
    textarea { width: 100%; min-height: 160px; padding: 0.75rem; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 1rem; box-sizing: border-box; }
    .controls { display: flex; gap: 1rem; flex-wrap: wrap; margin-top: 1rem; align-items: center; }
    select, button { padding: 0.65rem 1rem; font-size: 1rem; border-radius: 8px; }
    select { border: 1px solid #cbd5e1; background: white; }
    button { background: #1d4ed8; color: white; border: none; cursor: pointer; font-weight: 600; }
    button:hover { background: #1e40af; }
    .badge { display: inline-block; padding: 0.25rem 0.6rem; border-radius: 999px; font-size: 0.85rem; background: #e0e7ff; color: #1e3a8a; }
    .error { background: #fee2e2; color: #991b1b; padding: 0.85rem; border-radius: 8px; margin-top: 1rem; }
    .result-section { margin-top: 1rem; }
    .flashcard { border: 1px solid #e2e8f0; border-radius: 8px; padding: 0.85rem; margin-bottom: 0.75rem; background: #f8fafc; }
    .quiz-item { border-left: 4px solid #1d4ed8; padding-left: 0.85rem; margin-bottom: 1rem; }
  </style>
</head>
<body>
  <h1>AI Study Buddy</h1>
  <p class="subtitle">Gjør forelesningsnotater og pensumtekst om til sammendrag, flashcards og quiz-spørsmål.</p>

  <div class="card">
    <label for="notes">Lim inn forelesningsnotater eller pensumtekst:</label>
    <textarea id="notes" placeholder="Skriv eller lim inn tekst fra forelesning her..."></textarea>

    <div class="controls">
      <div>
        <label for="detail">Detaljnivå:</label>
        <select id="detail">
          <option value="kort">Kort</option>
          <option value="middels" selected>Middels</option>
          <option value="utdypende">Utdypende</option>
        </select>
      </div>
      <div style="align-self: flex-end;">
        <button id="generateBtn" onclick="generateStudyMaterial()">Generer studiemateriell</button>
      </div>
    </div>
    <div id="status" style="margin-top: 0.75rem;"></div>
    <div id="errorBox" class="error" style="display:none;"></div>
  </div>

  <div id="output" class="card" style="display:none;">
    <span id="modeBadge" class="badge"></span>
    <div class="result-section">
      <h2>Sammendrag</h2>
      <p id="summaryText"></p>
    </div>
    <div class="result-section">
      <h2>Nøkkelbegreper</h2>
      <ul id="conceptsList"></ul>
    </div>
    <div class="result-section">
      <h2>Flashcards</h2>
      <div id="flashcardsContainer"></div>
    </div>
    <div class="result-section">
      <h2>Quiz-spørsmål</h2>
      <div id="quizContainer"></div>
    </div>
  </div>

  <script>
    async function generateStudyMaterial() {
      const notes = document.getElementById("notes").value;
      const detail = document.getElementById("detail").value;
      const errorBox = document.getElementById("errorBox");
      const output = document.getElementById("output");
      const status = document.getElementById("status");

      errorBox.style.display = "none";
      output.style.display = "none";
      status.textContent = "Behandler tekst...";

      try {
        const res = await fetch("/api/generate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: notes, detail_level: detail })
        });
        const data = await res.json();
        status.textContent = "";

        if (!res.ok) {
          errorBox.textContent = data.error || "Noe gikk galt.";
          errorBox.style.display = "block";
          return;
        }

        document.getElementById("modeBadge").textContent = "Modus: " + data.mode;
        document.getElementById("summaryText").textContent = data.summary;

        const conceptsList = document.getElementById("conceptsList");
        conceptsList.innerHTML = "";
        data.key_concepts.forEach(c => {
          const li = document.createElement("li");
          li.textContent = c;
          conceptsList.appendChild(li);
        });

        const fcContainer = document.getElementById("flashcardsContainer");
        fcContainer.innerHTML = "";
        data.flashcards.forEach(fc => {
          const div = document.createElement("div");
          div.className = "flashcard";
          div.innerHTML = "<strong>Spørsmål:</strong> " + fc.front + "<br/><strong>Svar:</strong> " + fc.back;
          fcContainer.appendChild(div);
        });

        const quizContainer = document.getElementById("quizContainer");
        quizContainer.innerHTML = "";
        data.quiz.forEach((q, idx) => {
          const div = document.createElement("div");
          div.className = "quiz-item";
          div.innerHTML = "<p><strong>" + (idx + 1) + ". " + q.question + "</strong></p>" +
            "<p>Alternativer: " + q.options.join(" | ") + "</p>" +
            "<p><em>Riktig svar: " + q.answer + "</em></p>";
          quizContainer.appendChild(div);
        });

        output.style.display = "block";
      } catch (err) {
        status.textContent = "";
        errorBox.textContent = "Nettverksfeil ved kontakt med serveren.";
        errorBox.style.display = "block";
      }
    }
  </script>
</body>
</html>
"""


def generate_fallback_study_material(text: str, detail_level: str = "middels") -> dict:
    """Lokal reservemodus som fungerer uten ekstern API-nøkkel."""
    sentences = [s.strip() for s in text.replace("\n", " ").split(".") if len(s.strip()) > 10]
    if not sentences:
        sentences = [text.strip()]

    limit = 1 if detail_level == "kort" else (3 if detail_level == "utdypende" else 2)
    summary = ". ".join(sentences[:limit]) + "."

    words = [w.strip(".,!?:;()[]\"'") for w in text.split()]
    keywords = []
    for w in words:
        if len(w) >= 6 and w.lower() not in [k.lower() for k in keywords]:
            keywords.append(w)
        if len(keywords) >= 5:
            break
    if not keywords:
        keywords = ["Hovedtema", "Pensum"]

    flashcards = [
        {
            "front": f"Hva betyr eller innebærer begrepet '{kw}' i denne teksten?",
            "back": f"'{kw}' er et sentralt begrep nevnt i notatene: {sentences[0]}."
        }
        for kw in keywords[:3]
    ]

    quiz = [
        {
            "question": f"Hvilket av følgende begreper omtales i teksten?",
            "options": [keywords[0], "Urelatert tema A", "Urelatert tema B"],
            "answer": keywords[0]
        },
        {
            "question": "Hva er hovedpoenget i første del av notatene?",
            "options": [sentences[0], "Ingen sammenheng med pensum", "Kun bakgrunnsstøy"],
            "answer": sentences[0]
        }
    ]

    return {
        "mode": "Lokal demomodus (ingen OPENAI_API_KEY satt)",
        "summary": summary,
        "key_concepts": keywords,
        "flashcards": flashcards,
        "quiz": quiz
    }


def generate_with_openai(text: str, detail_level: str, api_key: str) -> dict:
    """Kaller OpenAI API dersom OPENAI_API_KEY er konfigurert i .env."""
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    prompt = (
        f"Lag studiemateriell på norsk med detaljnivå '{detail_level}' basert på følgende tekst. "
        "Svar kun med gyldig JSON med nøklene: "
        "summary (string), key_concepts (liste av strenger), "
        "flashcards (liste av objekter med front og back), "
        "quiz (liste av objekter med question, options (liste) og answer).\n\n"
        f"Tekst:\n{text}"
    )

    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": "Du er en hjelpsom studieassistent som svarer i ren JSON."},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.3
    )
    parsed = json.loads(response.choices[0].message.content)
    parsed["mode"] = f"OpenAI API ({os.getenv('OPENAI_MODEL', 'gpt-4o-mini')})"
    return parsed


def build_study_material(text: str, detail_level: str = "middels") -> dict:
    cleaned = (text or "").strip()
    if len(cleaned) < 15:
        raise ValueError("Skriv inn minst 15 tegn med notater før du genererer studiemateriell.")

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if api_key and not api_key.startswith("din_"):
        return generate_with_openai(cleaned, detail_level, api_key)
    return generate_fallback_study_material(cleaned, detail_level)


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    detail_level = data.get("detail_level", "middels")

    try:
        result = build_study_material(text, detail_level)
        return jsonify(result), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Feil ved generering: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)

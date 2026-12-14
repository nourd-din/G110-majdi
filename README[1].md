# AI Study Buddy — Gruppe G110 (IBE160)

AI Study Buddy er en webapplikasjon som hjelper studenter med å bearbeide forelesningsnotater og pensumtekst ved å generere sammendrag, nøkkelbegreper, flashcards og quiz-spørsmål.

## Funksjoner
- Lim inn forelesningsnotater eller fagtekst og velg detaljnivå (`kort`, `middels`, `utdypende`).
- Genererer strukturert sammendrag, nøkkelbegreper, flashcards og quiz-spørsmål med fasit.
- Støtter **OpenAI API** når `OPENAI_API_KEY` er satt i `.env`, samt en innebygd lokal demomodus dersom API-nøkkel ikke er konfigurert.

## Forutsetninger
- Python 3.10 eller nyere
- `pip` (pakkebehandler for Python)
- Valgfritt: En gyldig `OPENAI_API_KEY` for KI-generering via OpenAI

## Installasjon og lokal oppstart

1. **Klon repositoriet og gå inn i prosjektmappen:**
   ```bash
   git clone https://github.com/IBE160-2026/G110-majdi.git
   cd G110-majdi
   ```

2. **Opprett og aktiver virtuelt miljø (anbefalt):**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

3. **Installer avhengigheter:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Konfigurer miljøvariabler (API-nøkkel):**
   Kopier `.env.example` til `.env` og legg inn din egen API-nøkkel:
   ```bash
   cp .env.example .env
   ```
   Rediger `.env`:
   ```env
   OPENAI_API_KEY=sk-...
   OPENAI_MODEL=gpt-4o-mini
   ```
   *(Merk: Ikke last opp `.env` til GitHub. Uten nøkkel kjører appen i lokal demomodus.)*

5. **Start applikasjonen:**
   ```bash
   python app.py
   ```
   Åpne nettleseren og gå til `http://127.0.0.1:5000`.

## Kjøre tester
Kjør automatiserte tester med `pytest`:
```bash
pytest
```

## Mappestruktur
```text
├── app.py                  # Hovedapplikasjon (Flask backend + brukergrensesnitt)
├── requirements.txt        # Python-avhengigheter
├── .env.example            # Mal for nødvendige miljøvariabler
├── .gitignore              # Filer som ikke skal versjoneres i Git
├── tests/
│   └── test_app.py         # Enhets- og API-tester
└── docs/
    └── ai-log.md           # Dokumentasjon av KI-bruk, prompts og endringer
```

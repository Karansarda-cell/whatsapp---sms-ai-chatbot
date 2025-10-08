# WhatsApp Multilingual Medical Assistant (Prototype)

## What this is
A runnable prototype (Flask) for a multilingual WhatsApp medical assistant:
- Receives WhatsApp messages via webhook (WhatsApp Cloud API)
- Auto-detects language, translates (via googletrans), sends to OpenAI for medical-safe reasoning
- Merges AI result with a mocked Government Health API response (services/gov_api.py)
- Translates reply back to user's language and sends reply via WhatsApp API

**Important:** This is a prototype for educational purposes only. It must NOT be used as a replacement for professional medical care.

## Files & structure
```
whatsapp-medical-bot/
├─ app.py
├─ config.py
├─ .env.example
├─ requirements.txt
├─ README.md
└─ services/
   ├─ ai_service.py
   ├─ translate.py
   └─ gov_api.py
```

## Quick start (local testing)
1. Copy `.env.example` to `.env` and fill your keys.
2. Create virtualenv, install deps:
   ```
   python -m venv venv
   source venv/bin/activate   # on Windows use venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Run the app:
   ```
   python app.py
   ```
4. Expose to the internet (for webhook) using ngrok:
   ```
   ngrok http 5000
   ```
   Set webhook in Meta dev console to `https://<your-ngrok>/webhook`

## Notes & next steps
- `services/gov_api.py` currently contains a mock helper. Replace it with real government API endpoints (and proper auth).
- `services/translate.py` uses `googletrans` (may be rate-limited). You can replace translations with paid APIs (Google Cloud Translate, DeepL) for production.
- Add robust logging, error handling, authentication, consent, PHI storage rules, and legal/compliance review before production use.

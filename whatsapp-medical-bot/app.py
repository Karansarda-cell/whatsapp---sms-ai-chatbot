import os
import re
import json
import requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()
from config import WHATSAPP_API_VERSION, WHATSAPP_PHONE_ID, WHATSAPP_TOKEN, VERIFY_TOKEN
from services.translate import detect_and_translate, translate_back
from services.ai_service import get_medical_reasoning_structured
from services.gov_api import get_gov_health_info

app = Flask(__name__)

WHATSAPP_API_URL = f"https://graph.facebook.com/{WHATSAPP_API_VERSION}/{WHATSAPP_PHONE_ID}/messages"

# Very simple emergency detection (adjust/extend)
EMERGENCY_KEYWORDS = [
    r"\b(chest pain|shortness of breath|severe bleeding|unconscious|loss of consciousness|stroke|sudden weakness|severe burn|difficulty breathing)\b",
    r"\b(call|contact)\s+(emergency|ambulance|911|112)\b"
]

def contains_emergency(text):
    text = (text or "").lower()
    for kw in EMERGENCY_KEYWORDS:
        if re.search(kw, text):
            return True
    return False

@app.route('/webhook', methods=['GET','POST'])
def webhook():
    if request.method == 'GET':
        mode = request.args.get('hub.mode')
        token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        if mode == 'subscribe' and token == VERIFY_TOKEN:
            return challenge, 200
        return 'Verification token mismatch', 403

    payload = request.get_json(force=True, silent=True)
    # Basic handling for WhatsApp Cloud webhook structure; adjust as necessary
    try:
        for entry in payload.get('entry', []):
            for change in entry.get('changes', []):
                value = change.get('value', {})
                messages = value.get('messages', []) or []
                for msg in messages:
                    phone = msg.get('from')
                    msg_type = msg.get('type')
                    if msg_type == 'text':
                        text = msg['text']['body']
                        # emergency quick check
                        if contains_emergency(text):
                            reply = ('It looks like you may be experiencing severe symptoms. '
                                     'Please call your local emergency number immediately.')
                            send_whatsapp_text(phone, reply)
                            continue

                        # multilingual handling
                        translated_text, detected_lang = detect_and_translate(text, target_lang='en')

                        # AI reasoning -> structured JSON
                        structured = get_medical_reasoning_structured(translated_text)

                        # gov data (mock or real)
                        # in a real app, you should determine user's location (consent) to fetch localized advisories
                        gov = get_gov_health_info(location='global')

                        # merge responses
                        human_reply = build_human_reply(structured, gov)

                        # translate back to user's language if needed
                        final_reply = translate_back(human_reply, detected_lang)

                        # send back
                        send_whatsapp_text(phone, final_reply)
                    else:
                        send_whatsapp_text(msg.get('from'), 'Sorry, I can only process text messages right now.')
    except Exception as e:
        print('Error handling webhook:', e)

    return jsonify(status='received'), 200

def build_human_reply(structured, gov_info):
    parts = []
    parts.append(f"Summary: {structured.get('summary','')}")
    pcs = structured.get('possible_conditions') or []
    if pcs:
        parts.append('\nPossible (non-definitive) causes:\n- ' + '\n- '.join(pcs))
    parts.append(f"\nTriage level: {structured.get('triage','')}")
    ra = structured.get('recommended_actions') or []
    if ra:
        parts.append('\n\nRecommended actions:\n- ' + '\n- '.join(ra))
    parts.append(f"\n\nWhen to see a doctor: {structured.get('when_to_see_doctor','')}")
    # append gov advisory if exists
    advisory = gov_info.get('advisory')
    if advisory:
        parts.append(f"\n\nGovernment advisory: {advisory}")
    parts.append(f"\n\n{structured.get('disclaimer','This is not medical advice.')}")
    return '\n'.join(parts)

def send_whatsapp_text(to_number, text):
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "text",
        "text": {"preview_url": False, "body": text}
    }
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    try:
        resp = requests.post(WHATSAPP_API_URL, headers=headers, json=payload, timeout=10)
        print('sent message status', resp.status_code)
        return resp
    except Exception as e:
        print('error sending whatsapp message', e)
        return None

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)

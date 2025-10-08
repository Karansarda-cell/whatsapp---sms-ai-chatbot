import os
import re
import json
import openai
from config import OPENAI_API_KEY, OPENAI_MODEL

openai.api_key = OPENAI_API_KEY

SYSTEM_PROMPT = """You are a medical assistant helper used by a triage chatbot.
You must NOT give a medical diagnosis. Instead:
- Provide a short list of possible causes (non-definitive).
- Provide urgency level: one of: low, moderate, high, emergency.
- Provide immediate next-steps (when to see doctor, red flags).
- Provide general non-prescriptive advice (hydration, rest, OTC if appropriate).
- ALWAYS include a disclaimer field.
Output must be valid JSON with fields:
{
  "summary": "...",
  "possible_conditions": ["..."],
  "triage": "low|moderate|high|emergency",
  "recommended_actions": ["..."],
  "when_to_see_doctor": "...",
  "disclaimer": "..."
}
Keep each field concise.
"""

def extract_json_from_text(text):
    # try to extract JSON block from model output
    try:
        # remove code fences
        text = re.sub(r"^```json|```$|^```", "", text).strip()
        # find first { ... } substring
        start = text.find('{')
        end = text.rfind('}')
        if start != -1 and end != -1:
            jtext = text[start:end+1]
            return json.loads(jtext)
    except Exception:
        pass
    return None

def get_medical_reasoning_structured(user_text):
    prompt_user = f"User message: {user_text}\n\nPlease respond with the JSON described."
    try:
        resp = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt_user}
            ],
            temperature=0.0,
            max_tokens=400
        )
        assistant_text = resp['choices'][0]['message']['content']
        parsed = extract_json_from_text(assistant_text)
        if parsed:
            return parsed
        # fallback: place assistant text into summary field
        return {
            'summary': assistant_text[:300],
            'possible_conditions': [],
            'triage': 'moderate',
            'recommended_actions': [],
            'when_to_see_doctor': 'If symptoms persist, see a physician.',
            'disclaimer': 'This is not medical advice.'
        }
    except Exception as e:
        print('AI service error:', e)
        return {
            'summary': 'Sorry, the medical reasoning service is unavailable.',
            'possible_conditions': [],
            'triage': 'moderate',
            'recommended_actions': [],
            'when_to_see_doctor': 'If symptoms persist, see a physician.',
            'disclaimer': 'This is not medical advice.'
        }

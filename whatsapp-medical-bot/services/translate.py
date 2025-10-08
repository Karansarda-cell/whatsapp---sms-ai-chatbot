# Multilingual helper using googletrans (free, but rate-limited and not for production)
from googletrans import Translator
from langdetect import detect, DetectorFactory
DetectorFactory.seed = 0

translator = Translator()

def detect_and_translate(text, target_lang='en'):
    try:
        detected_lang = detect(text)
    except Exception:
        detected_lang = 'en'
    if detected_lang == target_lang:
        return text, detected_lang
    try:
        translated = translator.translate(text, dest=target_lang).text
    except Exception:
        # fallback: send original
        translated = text
    return translated, detected_lang

def translate_back(text, target_lang):
    try:
        if target_lang == 'en':
            return text
        return translator.translate(text, dest=target_lang).text
    except Exception:
        return text

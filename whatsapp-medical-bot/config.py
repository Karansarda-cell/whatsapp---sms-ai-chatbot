import os
from dotenv import load_dotenv

load_dotenv()

WHATSAPP_API_VERSION = os.getenv("WHATSAPP_API_VERSION", "v18.0")
WHATSAPP_PHONE_ID = os.getenv("WHATSAPP_PHONE_ID")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "verify_token_here")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Mock gov API URL - replace with real endpoint & auth when available
GOV_API_URL = os.getenv("GOV_API_URL", "https://mock-gov-api.example.com/diseases")

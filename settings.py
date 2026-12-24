import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("Не знайдено BOT_TOKEN у файлі .env!")

MINIAPP_URL = os.getenv("MINIAPP_URL", "")
USERS_DATA_FILE = os.getenv("USERS_DATA_FILE", "users_data.json")
BOT_MODE = os.getenv("BOT_MODE", "dev")

def mask_token(token: str) -> str:
    if len(token) <= 8:
        return "***"
    return f"{token[:4]}...{token[-4:]}"
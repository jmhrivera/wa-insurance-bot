from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseModel):
    whatsapp_token: str = os.getenv("WHATSAPP_TOKEN", "")
    whatsapp_phone_number_id: str = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
    whatsapp_default_language: str = os.getenv("WHATSAPP_DEFAULT_LANGUAGE", "es_MX")

    default_timezone: str = os.getenv("DEFAULT_TIMEZONE", "America/Merida")

    google_sheets_id: str = os.getenv("GOOGLE_SHEETS_ID", "")
    google_service_account_json: str = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "./secrets/service_account.json")

    google_calendar_id: str = os.getenv("GOOGLE_CALENDAR_ID", "primary")
    poll_lookahead_hours: int = int(os.getenv("POLL_LOOKAHEAD_HOURS", "72"))

settings = Settings()

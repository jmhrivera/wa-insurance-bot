from __future__ import annotations
from typing import Optional, Dict
from google.oauth2 import service_account
from googleapiclient.discovery import build
from loguru import logger
from .config import settings

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

class ContactsSheet:
    def __init__(self):
        self._svc = None
        self._cache: Dict[str, dict] = {}
        self._load_service()

    def _load_service(self):
        creds = service_account.Credentials.from_service_account_file(
            settings.google_service_account_json, scopes=SCOPES
        )
        self._svc = build("sheets", "v4", credentials=creds, cache_discovery=False)

    def refresh(self):
        # Expects sheet named 'contacts' with header row
        logger.info("Refreshing contacts from Google Sheets...")
        sheet = self._svc.spreadsheets()
        result = sheet.values().get(spreadsheetId=settings.google_sheets_id, range="contacts!A1:D10000").execute()
        values = result.get("values", [])
        if not values:
            logger.warning("No contacts data found in sheet")
            return
        headers = [h.strip() for h in values[0]]
        idx_map = {h: i for i, h in enumerate(headers)}
        self._cache.clear()
        for row in values[1:]:
            full_name = row[idx_map.get("full_name", -1)] if idx_map.get("full_name", -1) < len(row) else ""
            phone = row[idx_map.get("wa_phone_e164", -1)] if idx_map.get("wa_phone_e164", -1) < len(row) else ""
            tz = row[idx_map.get("timezone", -1)] if idx_map.get("timezone", -1) < len(row) else ""
            consent = row[idx_map.get("consent_whatsapp", -1)] if idx_map.get("consent_whatsapp", -1) < len(row) else ""
            if full_name and phone:
                key = full_name.strip().lower()
                self._cache[key] = {"name": full_name.strip(), "phone": phone.strip(), "timezone": tz or "", "consent": consent}
        logger.info(f"Loaded {len(self._cache)} contacts from sheet")

    def find_by_name(self, name: str) -> Optional[dict]:
        if not self._cache:
            self.refresh()
        return self._cache.get(name.strip().lower())

contacts_sheet = ContactsSheet()

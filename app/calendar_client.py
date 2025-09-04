from __future__ import annotations
from datetime import datetime, timedelta, timezone
from typing import List, Dict
from google.oauth2 import service_account
from googleapiclient.discovery import build
from loguru import logger
from .config import settings

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


class CalendarClient:
    def __init__(self):
        creds = service_account.Credentials.from_service_account_file(
            settings.google_service_account_json, scopes=SCOPES
        )
        self._svc = build("calendar", "v3", credentials=creds,
                          cache_discovery=False)

    def list_upcoming(self, lookahead_hours: int = 72) -> List[Dict]:
        now = datetime.now(timezone.utc)
        time_min = now.isoformat()
        time_max = (now + timedelta(hours=lookahead_hours)).isoformat()
        logger.info(f"Fetching events from {time_min} to {time_max}")
        events_result = self._svc.events().list(
            calendarId=settings.google_calendar_id,
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True,
            orderBy="startTime"
        ).execute()
        return events_result.get("items", [])


calendar_client = CalendarClient()

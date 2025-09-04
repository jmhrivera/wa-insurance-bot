from __future__ import annotations
from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from loguru import logger
from contextlib import asynccontextmanager

from app.config import settings
from app.wa_client import send_template
from app.sheets_adapter import contacts_sheet
from app.calendar_client import calendar_client
from app.scheduler_local import scheduler, schedule_once
from app.utils import fmt_human, minutes_before, one_day_before, extract_name_from_summary


class SendWARequest(BaseModel):
    to: str
    template_name: str
    params: List[str] = Field(default_factory=list)
    lang_code: Optional[str] = None

class PollResponse(BaseModel):
    scheduled: int
    events_seen: int

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    logger.info("Starting scheduler (lifespan)...")
    scheduler.start()
    try:
        contacts_sheet.refresh()
    except Exception as e:
        logger.warning(f"Contacts refresh failed on startup: {e}")

    yield

    # Shutdown logic
    logger.info("Shutting down app (lifespan)...")
    scheduler.shutdown()

app = FastAPI(title="WA Calendar Reminders (Python)", lifespan=lifespan)

@app.get("/health")
async def health():
    return {"ok": True, "tz": settings.default_timezone}

@app.post("/tasks/send-wa")
async def task_send_wa(body: SendWARequest):
    res = await send_template(body.to, body.template_name, body.params, body.lang_code)
    if res.get("status_code", 500) >= 300:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=res)
    return res

@app.post("/poll/calendar", response_model=PollResponse)
async def poll_calendar():
    """Poll upcoming events and schedule T-1d and T-30m reminders."""
    events = calendar_client.list_upcoming(settings.poll_lookahead_hours)
    scheduled = 0
    for ev in events:
        status = ev.get("status", "confirmed")
        if status != "confirmed":
            continue
        summary = ev.get("summary", "").strip()
        start = ev.get("start", {})
        start_dt_str = start.get("dateTime") or start.get("date")
        if not start_dt_str:
            continue
        try:
            start_dt = datetime.fromisoformat(start_dt_str.replace("Z", "+00:00"))
        except Exception:
            logger.warning(f"Cannot parse event start: {start_dt_str}")
            continue

        ct = contacts_sheet.find_by_name(summary)
        if not ct:
            logger.info(f"No contact in sheet for '{summary}', skipping WA scheduling")
            continue
        if not ct.get("consent"):
            logger.info(f"Contact '{summary}' has no consent_whatsapp, skipping")
            continue

        phone = ct["phone"]
        tz = ct.get("timezone") or settings.default_timezone
        human = fmt_human(start_dt, tz)

        t1 = one_day_before(start_dt)
        t2 = minutes_before(start_dt, 30)

        async def send_1d():
            await send_template(phone, "recordatorio_1d", [ct["name"], human, ev.get("hangoutLink", ev.get("location", ""))])

        async def send_30m():
            await send_template(phone, "recordatorio_30m", [ct["name"], human, ev.get("hangoutLink", ev.get("location", ""))])

        schedule_once(t1, send_1d)
        schedule_once(t2, send_30m)
        scheduled += 2

    return PollResponse(scheduled=scheduled, events_seen=len(events))

from fastapi import Query

@app.get("/calendar/events")
async def list_calendar_events(hours: int = Query(72, ge=1, le=720)):
    """Devuelve los eventos crudos que ve el service account en las próximas `hours` horas."""
    items = calendar_client.list_upcoming(hours)
    out = []
    for ev in items:
        out.append({
            "id": ev.get("id"),
            "status": ev.get("status"),
            "summary": ev.get("summary"),
            "start": ev.get("start"),
            "end": ev.get("end"),
            "hangoutLink": ev.get("hangoutLink"),
            "updated": ev.get("updated"),
        })
    return {"count": len(out), "items": out}

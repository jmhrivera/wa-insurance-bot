
# Project structure

.
├── .env
├── .gitignore
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── wa_client.py
│   ├── calendar_client.py
│   ├── ...
└── secrets/
    └── service_account.json



# WhatsApp Calendar Reminders (Python / FastAPI)

Minimal service that:
- Reads contacts from **Google Sheets** (only phone + name; no message storage).
- Detects Calendar events (via **polling endpoint** you can hook to a scheduler).
- Sends **WhatsApp Cloud API** template messages for: created/updated/canceled and reminders (T-1d, T-30m).

> MVP-friendly: No DB. Uses Google Sheet as the contact book. No message content is persisted.

## Quick start

### 1) Requirements
- Python 3.10+
- A WhatsApp Cloud API number + a **permanent token**.
- A published **template** (e.g. `cita_recordatorio`) in Spanish.
- A Google Sheet named `contacts` (columns: `full_name | wa_phone_e164 | timezone | consent_whatsapp`).
- Google API credentials (service account JSON) with access to that sheet (shared with the SA email).
- A Google Calendar ID (the owner’s calendar).

### 2) Setup
Create `.env` in project root:

```
WHATSAPP_TOKEN=YOUR_LONG_LIVED_TOKEN
WHATSAPP_PHONE_NUMBER_ID=123456789012345
WHATSAPP_DEFAULT_LANGUAGE=es
DEFAULT_TIMEZONE=America/Merida

# Google
GOOGLE_SHEETS_ID=YOUR_SHEETS_ID
GOOGLE_SERVICE_ACCOUNT_JSON=./secrets/service_account.json

# Calendar
GOOGLE_CALENDAR_ID=primary
POLL_LOOKAHEAD_HOURS=72
```

Put your Google service account JSON at `./secrets/service_account.json` (you can change the path).

### 3) Install & run
```
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

uvicorn app.main:app --reload --port 8000
```

### 4) Test sending a template
```
curl -X POST http://localhost:8000/tasks/send-wa   -H "Content-Type: application/json"   -d '{
    "to": "+5215555555555",
    "template_name": "cita_recordatorio",
    "params": ["Juan", "vie 12-sep 10:00", "https://meet.google.com/xyz"]
  }'
```

You should see a 200 and a JSON response from WhatsApp Graph API.

### 5) Poll calendar and schedule reminders
Locally we include a simple **in-process scheduler** (APScheduler) and a `/poll/calendar` endpoint.

- Call `/poll/calendar` (manually or by a cron/Scheduler) to fetch events in the next N hours (`POLL_LOOKAHEAD_HOURS`) and schedule reminders:
  - T-1 day (client)
  - T-30 minutes (client; optionally owner)

In production, you should replace in-process scheduling with **Cloud Scheduler/Tasks** (see comments in code).

---

## Project structure

```
app/
  main.py                 # FastAPI app + routes
  config.py               # env vars
  wa_client.py            # WhatsApp Cloud API client
  sheets_adapter.py       # Google Sheets reader (contacts)
  calendar_client.py      # Google Calendar polling client
  scheduler_local.py      # APScheduler helper (local dev)
  utils.py                # time formatting, helpers
requirements.txt
README.md
```

---

## Notes
- No message content is stored; only minimal logs to stdout.
- Contacts are looked up by name or you can adapt it to emails. Keep the sheet tidy.
- Templates must exist and be approved in your WhatsApp Business Manager.
- For prod, prefer: Cloud Run + Cloud Scheduler calling `/poll/calendar`, and Cloud Tasks calling `/tasks/send-wa` at exact times.

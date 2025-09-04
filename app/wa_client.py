import httpx
from loguru import logger
from .config import settings

GRAPH_URL = "https://graph.facebook.com/v20.0"

async def send_template(to: str, template_name: str, params: list[str], lang_code: str | None = None) -> dict:
    """Send a WhatsApp template message using Cloud API.
    params: ordered list for template body placeholders
    """
    lang = lang_code or settings.whatsapp_default_language
    url = f"{GRAPH_URL}/{settings.whatsapp_phone_number_id}/messages"
    headers = {
        "Authorization": f"Bearer {settings.whatsapp_token}",
        "Content-Type": "application/json"
    }
    body = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "template",
        "template": {
            "name": template_name,
            "language": {"code": lang},
            "components": [
                {"type": "body", "parameters": [{"type": "text", "text": p} for p in params]}
            ]
        },
    }
    logger.info(f"Sending WA template '{template_name}' to {to} params={params}")
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(url, headers=headers, json=body)
        try:
            data = r.json()
        except Exception:
            data = {"status_code": r.status_code, "text": r.text}
        if r.status_code >= 300:
            logger.error(f"WA send failed: {r.status_code} {data}")
        return {"status_code": r.status_code, "data": data}

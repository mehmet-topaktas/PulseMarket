import httpx
from app.core.config import get_settings

settings = get_settings()

async def send_telegram_message(text: str) -> bool:
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        print("Telegram ayarları eksik")
        return False
    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
    payload = {
        "chat_id": settings.telegram_chat_id,
        "text": text,
        "parse_mode": "HTML",
    }
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json=payload, timeout=10)
            print(f"Telegram status: {resp.status_code}")
            return resp.status_code == 200
    except Exception as e:
        print(f"Telegram error: {e}")
        return False
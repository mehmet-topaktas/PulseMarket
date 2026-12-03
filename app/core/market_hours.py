from datetime import datetime
from zoneinfo import ZoneInfo

def is_market_open(market: str) -> bool:
    market = market.lower()
    now_utc = datetime.now(ZoneInfo("UTC"))

    if market == "crypto":
        return True

    if market == "bist":
        now = now_utc.astimezone(ZoneInfo("Europe/Istanbul"))
        if now.weekday() >= 5:
            return False
        open_time = now.replace(hour=10, minute=0, second=0, microsecond=0)
        close_time = now.replace(hour=18, minute=0, second=0, microsecond=0)
        return open_time <= now <= close_time

    if market == "us":
        now = now_utc.astimezone(ZoneInfo("America/New_York"))
        if now.weekday() >= 5:
            return False
        open_time = now.replace(hour=9, minute=30, second=0, microsecond=0)
        close_time = now.replace(hour=16, minute=0, second=0, microsecond=0)
        return open_time <= now <= close_time

    return True
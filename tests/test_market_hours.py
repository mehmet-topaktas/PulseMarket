from datetime import datetime
from zoneinfo import ZoneInfo
from unittest.mock import patch
from app.core.market_hours import is_market_open

def test_crypto_always_open():
    assert is_market_open("crypto") is True

def test_bist_weekday_open():
    # Pazartesi 12:00 Istanbul
    fake_now = datetime(2026, 12, 7, 12, 0, tzinfo=ZoneInfo("Europe/Istanbul"))
    with patch("app.core.market_hours.datetime") as mock_dt:
        mock_dt.now.return_value = fake_now
        mock_dt.side_effect = lambda *args, **kw: datetime(*args, **kw)
        assert is_market_open("bist") is True

def test_bist_weekend_closed():
    # Cumartesi
    fake_now = datetime(2026, 12, 5, 12, 0, tzinfo=ZoneInfo("Europe/Istanbul"))
    with patch("app.core.market_hours.datetime") as mock_dt:
        mock_dt.now.return_value = fake_now
        mock_dt.side_effect = lambda *args, **kw: datetime(*args, **kw)
        assert is_market_open("bist") is False
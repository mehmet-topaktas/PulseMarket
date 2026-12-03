from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_alert_mocked():
    fake_alert = {
        "id": 1,
        "symbol": "BTCUSDT",
        "market": "crypto",
        "condition": "above",
        "target_value": 100000,
        "is_active": True,
        "message": "test"
    }

    with patch("app.services.alert_service.alert_service.create_alert", new_callable=AsyncMock) as mock_create:
        mock_create.return_value = type("Alert", (), fake_alert)()
        payload = {
            "symbol": "BTCUSDT",
            "market": "crypto",
            "condition": "above",
            "target_value": 100000,
            "message": "test"
        }
        res = client.post("/alerts/", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["symbol"] == "BTCUSDT"
from datetime import datetime, timezone
import httpx
from app.providers.base import BaseMarketProvider
from app.schemas.market import MarketType, StandardCandle, Quote
from app.core.config import get_settings

class TwelveDataProvider(BaseMarketProvider):
    def __init__(self):
        super().__init__(MarketType.US)
        self.settings = get_settings()
        self.base_url = "https://api.twelvedata.com"

    def _interval_map(self, interval: str) -> str:
        mapping = {
            "1m": "1min",
            "5m": "5min",
            "15m": "15min",
            "30m": "30min",
            "1h": "1h",
            "4h": "4h",
            "1d": "1day",
            "1w": "1week",
        }
        return mapping.get(interval, "1day")

    async def get_ohlcv(
        self,
        symbol: str,
        interval: str = "1d",
        limit: int = 100,
    ) -> list[StandardCandle]:
        if not self.settings.twelve_data_api_key:
            return []

        params = {
            "symbol": symbol.upper(),
            "interval": self._interval_map(interval),
            "outputsize": min(limit, 5000),
            "apikey": self.settings.twelve_data_api_key,
            "format": "JSON",
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(f"{self.base_url}/time_series", params=params)
            response.raise_for_status()
            data = response.json()

        values = data.get("values", [])
        candles = []
        for item in reversed(values):
            ts = datetime.fromisoformat(item["datetime"].replace(" ", "T"))
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            candles.append(
                StandardCandle(
                    timestamp=ts,
                    open=float(item["open"]),
                    high=float(item["high"]),
                    low=float(item["low"]),
                    close=float(item["close"]),
                    volume=float(item.get("volume", 0)),
                )
            )
        return candles[-limit:]

    async def get_quote(self, symbol: str) -> Quote:
        if not self.settings.twelve_data_api_key:
            return Quote(
                symbol=symbol.upper(),
                market=self.market_type,
                price=0.0,
                timestamp=datetime.now(timezone.utc),
            )

        params = {
            "symbol": symbol.upper(),
            "apikey": self.settings.twelve_data_api_key,
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{self.base_url}/quote", params=params)
            response.raise_for_status()
            data = response.json()

        return Quote(
            symbol=symbol.upper(),
            market=self.market_type,
            price=float(data.get("close", 0)),
            change=float(data.get("change", 0)) if data.get("change") else None,
            change_percent=float(data.get("percent_change", 0)) if data.get("percent_change") else None,
            timestamp=datetime.now(timezone.utc),
        )

    async def get_symbols(self) -> list[str]:
        return ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "NFLX"]

    def is_market_open(self) -> bool:
        from app.core.market_hours import is_market_open
        return is_market_open(self.market_type)
from datetime import datetime, timezone
import httpx
from app.providers.base import BaseMarketProvider
from app.schemas.market import MarketType, StandardCandle, Quote

class BinanceProvider(BaseMarketProvider):
    def __init__(self):
        super().__init__(MarketType.CRYPTO)
        self.base_url = "https://api.binance.com"

    def _interval_map(self, interval: str) -> str:
        mapping = {
            "1m": "1m",
            "5m": "5m",
            "15m": "15m",
            "30m": "30m",
            "1h": "1h",
            "4h": "4h",
            "1d": "1d",
            "1w": "1w",
        }
        return mapping.get(interval, "1d")

    async def get_ohlcv(
        self,
        symbol: str,
        interval: str = "1d",
        limit: int = 100,
    ) -> list[StandardCandle]:
        params = {
            "symbol": symbol.upper(),
            "interval": self._interval_map(interval),
            "limit": min(limit, 1000),
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{self.base_url}/api/v3/klines", params=params)
            response.raise_for_status()
            data = response.json()

        candles = []
        for item in data:
            candles.append(
                StandardCandle(
                    timestamp=datetime.fromtimestamp(item[0] / 1000, tz=timezone.utc),
                    open=float(item[1]),
                    high=float(item[2]),
                    low=float(item[3]),
                    close=float(item[4]),
                    volume=float(item[5]),
                )
            )
        return candles

    async def get_quote(self, symbol: str) -> Quote:
        params = {"symbol": symbol.upper()}
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{self.base_url}/api/v3/ticker/price", params=params)
            response.raise_for_status()
            data = response.json()

        return Quote(
            symbol=symbol.upper(),
            market=self.market_type,
            price=float(data["price"]),
            timestamp=datetime.now(timezone.utc),
        )

    async def get_symbols(self) -> list[str]:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{self.base_url}/api/v3/exchangeInfo")
            response.raise_for_status()
            data = response.json()

        return [
            s["symbol"]
            for s in data.get("symbols", [])
            if s.get("status") == "TRADING" and s.get("quoteAsset") == "USDT"
        ]

    def is_market_open(self) -> bool:
        return True
from datetime import datetime, timezone
from app.providers.base import BaseMarketProvider
from app.schemas.market import MarketType, StandardCandle, Quote

class BistProvider(BaseMarketProvider):
    def __init__(self):
        super().__init__(MarketType.BIST)

    async def get_ohlcv(
        self,
        symbol: str,
        interval: str = "1d",
        limit: int = 100,
    ) -> list[StandardCandle]:
        try:
            import borsapy as bp
        except ImportError:
            return []

        try:
            ticker = bp.Ticker(symbol.upper())
            df = ticker.history(period="1y" if limit > 200 else "6mo")
            if df is None or df.empty:
                return []

            df = df.tail(limit)
            candles = []
            for idx, row in df.iterrows():
                ts = idx.to_pydatetime()
                if ts.tzinfo is None:
                    ts = ts.replace(tzinfo=timezone.utc)
                else:
                    ts = ts.astimezone(timezone.utc)
                candles.append(
                    StandardCandle(
                        timestamp=ts,
                        open=float(row["Open"]),
                        high=float(row["High"]),
                        low=float(row["Low"]),
                        close=float(row["Close"]),
                        volume=float(row["Volume"]),
                    )
                )
            return candles
        except Exception:
            return []

    async def get_quote(self, symbol: str) -> Quote:
        try:
            import borsapy as bp
            ticker = bp.Ticker(symbol.upper())
            info = ticker.info
            price = float(info.get("regularMarketPrice") or info.get("currentPrice") or 0)
        except Exception:
            price = 0.0

        return Quote(
            symbol=symbol.upper(),
            market=self.market_type,
            price=price,
            timestamp=datetime.now(timezone.utc),
        )

    async def get_symbols(self) -> list[str]:
        return ["THYAO", "GARAN", "AKBNK", "ISCTR", "YKBNK", "SAHOL", "KCHOL", "ASELS", "EREGL", "SISE"]

    def is_market_open(self) -> bool:
        from app.core.market_hours import is_market_open
        return is_market_open(self.market_type)
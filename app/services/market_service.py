from app.schemas.market import MarketType, StandardCandle, Quote
from app.providers.binance import BinanceProvider
from app.providers.bist import BistProvider
from app.providers.twelvedata import TwelveDataProvider
from app.providers.base import BaseMarketProvider

class MarketService:
    def __init__(self):
        self._providers: dict[MarketType, BaseMarketProvider] = {
            MarketType.CRYPTO: BinanceProvider(),
            MarketType.BIST: BistProvider(),
            MarketType.US: TwelveDataProvider(),
        }

    def get_provider(self, market: MarketType) -> BaseMarketProvider:
        provider = self._providers.get(market)
        if not provider:
            raise ValueError(f"Desteklenmeyen piyasa: {market}")
        return provider

    async def get_ohlcv(
        self,
        market: MarketType,
        symbol: str,
        interval: str = "1d",
        limit: int = 100,
    ) -> list[StandardCandle]:
        provider = self.get_provider(market)
        return await provider.get_ohlcv(symbol=symbol, interval=interval, limit=limit)

    async def get_quote(self, market: MarketType, symbol: str) -> Quote:
        provider = self.get_provider(market)
        return await provider.get_quote(symbol)

    async def get_symbols(self, market: MarketType) -> list[str]:
        provider = self.get_provider(market)
        return await provider.get_symbols()

market_service = MarketService()
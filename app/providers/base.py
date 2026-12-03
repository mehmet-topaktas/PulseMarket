from abc import ABC, abstractmethod
from app.schemas.market import MarketType, StandardCandle, Quote

class BaseMarketProvider(ABC):
    def __init__(self, market_type: MarketType):
        self.market_type = market_type


@abstractmethod
async def get_ohlcv(
    self,
    symbol: str,
    interval: str = "1d",
    limit: int = 100,
) -> list[StandardCandle]:
    pass

@abstractmethod
async def get_quote(self, symbol: str) -> Quote:
    pass

@abstractmethod
async def get_symbols(self) -> list[str]:
    pass

def is_market_open(self) -> bool:
    return True

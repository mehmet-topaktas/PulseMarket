from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field

class MarketType(str, Enum):
    BIST = "bist"
    US = "us"
    CRYPTO = "crypto"

class StandardCandle(BaseModel):
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float

class Quote(BaseModel):
    symbol: str
    market: MarketType
    price: float
    change: float | None = None
    change_percent: float | None = None
    timestamp: datetime

class IndicatorRequest(BaseModel):
    symbol: str
    market: MarketType
    interval: str = "1d"
    limit: int = 100
    indicators: list[str] = Field(default_factory=list)

class IndicatorResponse(BaseModel):
    symbol: str
    market: MarketType
    candles: list[StandardCandle]
    indicators: dict[str, list[float | None]]

class OHLCVRequest(BaseModel):
    symbol: str
    market: MarketType
    interval: str = "1d"
    limit: int = 100

class BatchOHLCVRequest(BaseModel):
    symbols: list[str]
    market: MarketType
    interval: str = "1d"
    limit: int = 100
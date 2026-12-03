import json
from typing import Any
import redis.asyncio as redis
from app.core.config import get_settings
from app.schemas.market import MarketType
from app.core.market_hours import is_market_open

settings = get_settings()

class CacheService:
    def __init__(self):
        self.redis: redis.Redis | None = None

    async def connect(self):
        try:
            self.redis = redis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True,
            )
            await self.redis.ping()
        except Exception:
            self.redis = None

    async def close(self):
        if self.redis:
            await self.redis.close()

    def _get_ttl(self, market: MarketType) -> int:
        if not is_market_open(market):
            return 60 * 60 * 12
        if market == MarketType.CRYPTO:
            return 15
        if market == MarketType.BIST:
            return 300
        if market == MarketType.US:
            return 180
        return 60

    async def get(self, key: str) -> Any | None:
        if not self.redis:
            return None
        try:
            data = await self.redis.get(key)
            if data:
                return json.loads(data)
        except Exception:
            return None
        return None

    async def set(self, key: str, value: Any, market: MarketType) -> None:
        if not self.redis:
            return
        try:
            ttl = self._get_ttl(market)
            await self.redis.setex(key, ttl, json.dumps(value, default=str))
        except Exception:
            pass

    async def delete(self, key: str) -> None:
        if self.redis:
            try:
                await self.redis.delete(key)
            except Exception:
                pass

cache_service = CacheService()
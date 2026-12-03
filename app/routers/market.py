import asyncio
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone
from app.schemas.market import (
    MarketType,
    OHLCVRequest,
    BatchOHLCVRequest,
    IndicatorRequest,
    Quote,
    StandardCandle,
    IndicatorResponse,
)
from app.core.config import get_settings, Settings
from app.services.cache import cache_service
from app.services.market_service import market_service

router = APIRouter(prefix="/market", tags=["market"])

def get_settings_dep() -> Settings:
    return get_settings()

@router.get("/health")
async def market_health():
    return {"status": "market router ok"}

@router.post("/ohlcv", response_model=list[StandardCandle])
async def get_ohlcv(request: OHLCVRequest, settings: Settings = Depends(get_settings_dep)):
    cache_key = f"ohlcv:{request.market.value}:{request.symbol}:{request.interval}:{request.limit}"
    cached = await cache_service.get(cache_key)
    if cached:
        return [StandardCandle(**c) for c in cached]

    try:
        result = await market_service.get_ohlcv(
            market=request.market,
            symbol=request.symbol,
            interval=request.interval,
            limit=request.limit,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Veri çekilemedi: {str(e)}")

    await cache_service.set(cache_key, [c.model_dump() for c in result], request.market)
    return result

@router.post("/ohlcv/batch", response_model=dict[str, list[StandardCandle]])
async def get_ohlcv_batch(request: BatchOHLCVRequest, settings: Settings = Depends(get_settings_dep)):
    async def fetch_one(symbol: str) -> tuple[str, list[StandardCandle]]:
        cache_key = f"ohlcv:{request.market.value}:{symbol}:{request.interval}:{request.limit}"
        cached = await cache_service.get(cache_key)
        if cached:
            return symbol, [StandardCandle(**c) for c in cached]

        try:
            candles = await market_service.get_ohlcv(
                market=request.market,
                symbol=symbol,
                interval=request.interval,
                limit=request.limit,
            )
        except Exception:
            candles = []

        await cache_service.set(cache_key, [c.model_dump() for c in candles], request.market)
        return symbol, candles

    tasks = [fetch_one(symbol) for symbol in request.symbols]
    results = await asyncio.gather(*tasks, return_exceptions=False)

    return {symbol: candles for symbol, candles in results}

@router.get("/quote/{market}/{symbol}", response_model=Quote)
async def get_quote(market: MarketType, symbol: str, settings: Settings = Depends(get_settings_dep)):
    cache_key = f"quote:{market.value}:{symbol}"
    cached = await cache_service.get(cache_key)
    if cached:
        return Quote(**cached)

    try:
        quote = await market_service.get_quote(market, symbol)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Quote alınamadı: {str(e)}")

    await cache_service.set(cache_key, quote.model_dump(), market)
    return quote

@router.get("/symbols/{market}", response_model=list[str])
async def get_symbols(market: MarketType):
    try:
        return await market_service.get_symbols(market)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

@router.post("/indicators", response_model=IndicatorResponse)
async def get_indicators(request: IndicatorRequest, settings: Settings = Depends(get_settings_dep)):
    candles = await get_ohlcv(
        OHLCVRequest(
            symbol=request.symbol,
            market=request.market,
            interval=request.interval,
            limit=request.limit,
        )
    )
    return IndicatorResponse(
        symbol=request.symbol,
        market=request.market,
        candles=candles,
        indicators={},
    )

from app.services.indicators import sma, rsi, ema, macd

@router.get("/indicators/{symbol}")
async def get_indicators(
    symbol: str,
    market: str = "crypto",
    interval: str = "1d",
    sma_period: int = 20,
    ema_period: int = 20,
    rsi_period: int = 14,
):
    candles = await market_service.get_ohlcv(
        market=MarketType(market),
        symbol=symbol,
        interval=interval,
        limit=60,
    )
    closes = [c.close for c in candles]

    return {
        "symbol": symbol.upper(),
        "market": market,
        "interval": interval,
        "last_close": closes[-1] if closes else None,
        "sma": sma(closes, sma_period),
        "sma_period": sma_period,
        "ema": ema(closes, ema_period),
        "ema_period": ema_period,
        "rsi": rsi(closes, rsi_period),
        "rsi_period": rsi_period,
        "macd": macd(closes),
    }
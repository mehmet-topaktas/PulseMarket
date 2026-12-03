from app.services.alert_service import alert_service
from app.services.market_service import market_service
from app.services.telegram import send_telegram_message
from app.services.indicators import sma, rsi, ema, macd
from app.schemas.market import MarketType
from app.core.market_hours import is_market_open

async def check_alerts():
    print("Scheduler çalıştı")
    alerts = await alert_service.get_active_alerts()
    print(f"Aktif alert sayısı: {len(alerts)}")
    for alert in alerts:
        try:
            print(f"Koşul: {alert.condition} | Sembol: {alert.symbol}")
            if not is_market_open(alert.market):
                print(f"{alert.symbol} için piyasa kapalı, atlanıyor")
                continue

            print(f"Kontrol ediliyor: {alert.symbol} {alert.condition} {alert.target_value}")
            market = MarketType(alert.market)
            quote = await market_service.get_quote(market, alert.symbol)
            price = quote.price
            print(f"Güncel fiyat: {price}")

            triggered = False

            if alert.condition == "above" and price >= alert.target_value:
                triggered = True
            elif alert.condition == "below" and price <= alert.target_value:
                triggered = True
            elif alert.condition in ("sma_above", "sma_below"):
                candles = await market_service.get_ohlcv(market=market, symbol=alert.symbol, interval="1d", limit=30)
                closes = [c.close for c in candles]
                sma_value = sma(closes, 20)
                if sma_value is not None:
                    print(f"SMA20: {sma_value}")
                    if alert.condition == "sma_above" and price > sma_value:
                        triggered = True
                    elif alert.condition == "sma_below" and price < sma_value:
                        triggered = True
            elif alert.condition in ("ema_above", "ema_below"):
                candles = await market_service.get_ohlcv(market=market, symbol=alert.symbol, interval="1d", limit=40)
                closes = [c.close for c in candles]
                ema_value = ema(closes, 20)
                if ema_value is not None:
                    print(f"EMA20: {ema_value}")
                    if alert.condition == "ema_above" and price > ema_value:
                        triggered = True
                    elif alert.condition == "ema_below" and price < ema_value:
                        triggered = True
            elif alert.condition in ("rsi_above", "rsi_below"):
                candles = await market_service.get_ohlcv(market=market, symbol=alert.symbol, interval="1d", limit=30)
                closes = [c.close for c in candles]
                rsi_value = rsi(closes, 14)
                if rsi_value is not None:
                    print(f"RSI14: {rsi_value}")
                    if alert.condition == "rsi_above" and rsi_value >= alert.target_value:
                        triggered = True
                    elif alert.condition == "rsi_below" and rsi_value <= alert.target_value:
                        triggered = True
            elif alert.condition in ("pct_up", "pct_down"):
                candles = await market_service.get_ohlcv(market=market, symbol=alert.symbol, interval="1d", limit=2)
                if len(candles) >= 2:
                    prev_close = candles[-2].close
                    change_pct = ((price - prev_close) / prev_close) * 100
                    print(f"Değişim %: {change_pct:.2f}")
                    if alert.condition == "pct_up" and change_pct >= alert.target_value:
                        triggered = True
                    elif alert.condition == "pct_down" and change_pct <= -alert.target_value:
                        triggered = True
            elif alert.condition in ("macd_cross_up", "macd_cross_down"):
                candles = await market_service.get_ohlcv(market=market, symbol=alert.symbol, interval="1d", limit=60)
                closes = [c.close for c in candles]
                macd_data = macd(closes)
                if macd_data and macd_data["histogram"] is not None:
                    hist = macd_data["histogram"]
                    print(f"MACD histogram: {hist}")
                    if alert.condition == "macd_cross_up" and hist > 0:
                        triggered = True
                    elif alert.condition == "macd_cross_down" and hist < 0:
                        triggered = True

            if triggered:
                print("Tetiklendi, Telegram gönderiliyor...")
                await alert_service.mark_triggered(alert.id, price)
                msg = (
                    f"<b>PulseMarket Alert</b>\n"
                    f"{alert.symbol} {alert.condition} {alert.target_value}\n"
                    f"Güncel fiyat: {price}"
                )
                if alert.message:
                    msg += f"\n{alert.message}"
                result = await send_telegram_message(msg)
                print(f"Telegram sonucu: {result}")
                print(f"ALERT: {alert.symbol} {alert.condition} {alert.target_value} (current: {price})")
        except Exception as e:
            print(f"Alert check error: {e}")
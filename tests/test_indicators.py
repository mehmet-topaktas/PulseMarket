from app.services.indicators import sma, ema, rsi

def test_sma():
    values = [1, 2, 3, 4, 5]
    assert sma(values, 5) == 3.0
    assert sma(values, 3) == 4.0
    assert sma(values, 10) is None

def test_ema():
    values = [1, 2, 3, 4, 5]
    result = ema(values, 3)
    assert result is not None
    assert round(result, 2) > 0

def test_rsi():
    values = [44, 44.5, 45, 44.8, 45.2, 45.5, 46, 45.8, 46.2, 46.5, 47, 46.8, 47.2, 47.5, 48]
    result = rsi(values, 14)
    assert result is not None
    assert 0 <= result <= 100
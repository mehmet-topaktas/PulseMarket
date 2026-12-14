# PulseMarket

**PulseMarket** — Unified Multi-Market Financial Data Gateway  
**PulseMarket** — Çoklu Piyasa Finansal Veri Ağ Geçidi (BIST & Kripto)

Unified FastAPI backend gateway that aggregates and normalizes historical OHLCV, quote, technical indicator, and price alert data across **Borsa İstanbul (BIST)** and **Cryptocurrencies** using [borsapy](https://github.com/saidsurucu/borsapy) and [Binance Public API](https://developers.binance.com/).

**Borsa İstanbul (BIST)** ve **Kripto Paralar** için geçmiş OHLCV, anlık/gecikmeli fiyat, teknik gösterge ve fiyat alarmı verilerini tek bir standart formatta birleştiren FastAPI tabanlı backend servisidir. Veri kaynağı olarak [borsapy](https://github.com/saidsurucu/borsapy) ve [Binance Public API](https://developers.binance.com/) entegrasyonlarını kullanır.

---

## Features / Özellikler

### English

- Unified multi-market OHLCV data across BIST and Crypto `POST /market/ohlcv`)
- Real-time & delayed quote summary `GET /market/quote/{market}/{symbol}`)
- Technical indicators including **SMA, EMA, RSI, and MACD** `GET /market/indicators/{symbol}`)
- Persistent price alert management & trigger history backed by PostgreSQL `/alerts/`, `/alerts/history`)
- Background alert evaluation scheduler with Telegram notification support
- Distributed caching layer with Redis `cached` status)
- Built-in web interface `app/static/`) and CORS enabled for desktop (Qt) integrations
- Full containerization with Docker & Docker Compose

### Türkçe

- BIST ve Kripto piyasaları için tek formatta birleştirilmiş OHLCV verisi `POST /market/ohlcv`)
- Anlık ve gecikmeli fiyat özeti `GET /market/quote/{market}/{symbol}`)
- **SMA, EMA, RSI ve MACD** teknik göstergeleri `GET /market/indicators/{symbol}`)
- PostgreSQL destekli kalıcı fiyat alarmı yönetimi ve tetiklenme geçmişi `/alerts/`, `/alerts/history`)
- Arka plan alarm kontrol zamanlayıcısı (scheduler) ve Telegram bildirim desteği
- Redis tabanlı dağıtık önbellekleme katmanı `cached` bilgisi)
- Dahili web arayüzü `app/static/`) ve masaüstü (Qt) entegrasyonları için CORS desteği
- Docker ve Docker Compose ile tek komutla kurulum ve çalıştırma

---

## Installation / Kurulum

### English

#### Option 1: Docker Compose (Recommended)

```bash
# Clone the repository
git clone [https://github.com/mehmet-topaktas/PulseMarket.git](https://github.com/mehmet-topaktas/PulseMarket.git)
cd PulseMarket

# Create environment file (if needed)
cp .env.example .env

# Build and start API, Redis, and PostgreSQL containers
docker compose up -d --build
```

#### Option 2: Local Python Environment

```bash
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Linux / macOS
# venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt
```

### Türkçe

#### Seçenek 1: Docker Compose (Önerilen)

```bash
# Repoyu klonlayın
git clone [https://github.com/mehmet-topaktas/PulseMarket.git](https://github.com/mehmet-topaktas/PulseMarket.git)
cd PulseMarket

# Ortam değişkenleri dosyasını oluşturun (gerekliyse)
cp .env.example .env

# API, Redis ve PostgreSQL servislerini derleyip ayağa kaldırın
docker compose up -d --build
```

#### Seçenek 2: Yerel Python Ortamı

```bash
# Sanal ortam oluşturup aktif edin
python -m venv venv
source venv/bin/activate        # Linux / macOS
# venv\Scripts\activate         # Windows

# Bağımlılıkları yükleyin
pip install -r requirements.txt
```

---

## Running the API / API’yi Çalıştırma

### English

```bash
# With Docker Compose
docker compose up -d

# Or locally (development auto-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open the interactive documentation at:  
http://localhost:8000/docs

### Türkçe

```bash
# Docker Compose ile
docker compose up -d

# Veya yerel ortamda (otomatik yeniden yükleme)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Etkileşimli dokümantasyon:  
http://localhost:8000/docs

---

## API Endpoints / API Uç Noktaları

| Method | Endpoint                         | Description / Açıklama                                  |
|--------|----------------------------------|---------------------------------------------------------|
| GET    | `/`                              | Service info / Web UI entry                             |
| GET    | `/health`                        | Health check (API, Redis, PostgreSQL & data providers)  |
| POST   | `/market/ohlcv`                  | Unified historical OHLCV data `bist`, `crypto`)        |
| GET    | `/market/quote/{market}/{symbol}`| Latest / delayed price & quote summary                  |
| GET    | `/market/indicators/{symbol}`    | OHLCV + technical indicators (SMA, EMA, RSI, MACD)      |
| GET    | `/alerts/`                       | List active price alerts                                |
| POST   | `/alerts/`                       | Create a new price alert rule                           |
| GET    | `/alerts/history`                | List triggered price alert history                      |
| DELETE | `/alerts/{alert_id}`             | Delete an existing price alert                          |

### Parameters / Parametreler

*`POST /market/ohlcv` (JSON Request Body)**

| Field      | Default  | Allowed values / Description                                   |
|------------|----------|----------------------------------------------------------------|
| `market`   | —        | `bist` (Borsa İstanbul), `crypto` (Binance)                    |
| `symbol`   | —        | Ticker symbol (e.g. `THYAO`, `XU100`, `BTCUSDT`)               |
| `period`   | `3mo`    | `1d`, `5d`, `1mo`, `3mo`, `6mo`, `1y`, `2y`, `5y`, `ytd`, `max` |
| `interval` | `1d`     | `1m`, `5m`, `15m`, `30m`, `1h`, `4h`, `1d`, `1wk`, `1mo`       |

*`GET /market/quote/{market}/{symbol}` (Path Parameters)**

| Parameter | Allowed values / Description                         |
|-----------|------------------------------------------------------|
| `market`  | `bist` (Borsa İstanbul), `crypto` (Binance)          |
| `symbol`  | Ticker symbol (e.g. `GARAN`, `BTCUSDT`)              |

*`GET /market/indicators/{symbol}` (Query Parameters)**

| Parameter    | Default | Description                  |
|--------------|---------|------------------------------|
| `market`     | `bist`  | `bist` or `crypto`           |
| `period`     | `6mo`   | History period               |
| `interval`   | `1d`    | Candle interval              |
| `sma_period` | `20`    | SMA window period            |
| `ema_period` | `20`    | EMA window period            |
| `rsi_period` | `14`    | RSI window period            |

---

## Examples / Örnekler

### English

```bash
# BIST stock daily OHLCV data for last 3 months
curl -X POST "http://localhost:8000/market/ohlcv" \
  -H "Content-Type: application/json" \
  -d '{"market": "bist", "symbol": "THYAO", "period": "3mo", "interval": "1d"}'

# Crypto 1-hour candles from Binance
curl -X POST "http://localhost:8000/market/ohlcv" \
  -H "Content-Type: application/json" \
  -d '{"market": "crypto", "symbol": "BTCUSDT", "period": "1mo", "interval": "1h"}'

# BIST delayed quote
curl "http://localhost:8000/market/quote/bist/GARAN"

# Technical indicators (SMA, EMA, RSI, MACD)
curl "http://localhost:8000/market/indicators/EREGL?market=bist&sma_period=20&ema_period=20&rsi_period=14"

# Create a price alert
curl -X POST "http://localhost:8000/alerts/" \
  -H "Content-Type: application/json" \
  -d '{"market": "crypto", "symbol": "BTCUSDT", "condition": "above", "target_value": 100000}'

# View triggered alert history
curl "http://localhost:8000/alerts/history"
```

### Türkçe

```bash
# Son 3 ay günlük THYAO (BIST) verisi
curl -X POST "http://localhost:8000/market/ohlcv" \
  -H "Content-Type: application/json" \
  -d '{"market": "bist", "symbol": "THYAO", "period": "3mo", "interval": "1d"}'

# Binance üzerinden saatlik BTCUSDT mum verisi
curl -X POST "http://localhost:8000/market/ohlcv" \
  -H "Content-Type: application/json" \
  -d '{"market": "crypto", "symbol": "BTCUSDT", "period": "1mo", "interval": "1h"}'

# Gecikmeli GARAN fiyat özeti
curl "http://localhost:8000/market/quote/bist/GARAN"

# EREGL için teknik göstergeler (SMA, EMA, RSI, MACD)
curl "http://localhost:8000/market/indicators/EREGL?market=bist&sma_period=20&ema_period=20&rsi_period=14"

# Yeni fiyat alarmı oluşturma
curl -X POST "http://localhost:8000/alerts/" \
  -H "Content-Type: application/json" \
  -d '{"market": "crypto", "symbol": "BTCUSDT", "condition": "above", "target_value": 100000}'

# Tetiklenen alarm geçmişini görüntüleme
curl "http://localhost:8000/alerts/history"
```

---

## Response Format / Yanıt Formatı

Typical unified OHLCV response:

```json
{
  "market": "bist",
  "symbol": "THYAO",
  "interval": "1d",
  "count": 62,
  "cached": true,
  "data": [
    {
      "datetime": "2026-11-01T00:00:00",
      "open": 280.5,
      "high": 285.0,
      "low": 278.25,
      "close": 283.75,
      "volume": 15234000
    }
  ]
}
```

---

## Configuration / Yapılandırma

Configured via `.env` file (see `.env.example`):

| Variable       | Default / Example                                        | Description                                  |
|----------------|----------------------------------------------------------|----------------------------------------------|
| `REDIS_URL`    | `redis://redis:6379/0`                                   | Redis connection string for response caching |
| `DATABASE_URL` | `postgresql+asyncpg://user:pass@db:5432/pulsemarket`     | PostgreSQL connection URL                    |

- **CORS:** Enabled `*`) for local desktop and frontend development.

---

## Important Notes / Önemli Notlar

### English

- **BIST Data:** Sourced via `borsapy` and delayed (~15 minutes). Use uppercase ticker names without the `.IS` suffix (e.g. `THYAO`, `XU100`).
- **Crypto Data:** Sourced via Binance public market endpoints using standard trading pairs (e.g. `BTCUSDT`, `ETHUSDT`). No API key is required for public market data.
- **US Equities:** Twelve Data integration is not active in the current release.
- **Licensing:** This gateway is intended for personal, educational, and research purposes. Commercial redistribution of market data requires appropriate licenses from Borsa İstanbul and Binance.

### Türkçe

- **BIST Verileri:** `borsapy` üzerinden sağlanır ve gecikmelidir (~15 dakika). Sembol isimleri `.IS` uzantısı olmadan büyük harfle yazılmalıdır (ör. `THYAO`, `XU100`).
- **Kripto Verileri:** Binance herkese açık piyasa uç noktalarından standart işlem çiftleriyle (ör. `BTCUSDT`, `ETHUSDT`) çekilir; piyasa verisi için API anahtarı gerekmez.
- **ABD Hisseleri:** Twelve Data entegrasyonu mevcut sürümde aktif değildir.
- **Lisanslama:** Bu proje kişisel, eğitimsel ve araştırma amaçlı kullanım için geliştirilmiştir. Finansal verilerin ticari dağıtımı için Borsa İstanbul ve Binance koşullarının incelenmesi ve uygun lisansların alınması gerekir.

---

## Project Structure / Proje Yapısı

```
.
├── app/
│   ├── core/            # Application settings & Redis cache configuration
│   ├── db/              # PostgreSQL connection, session & database models
│   ├── providers/       # Market data adapters (borsapy, Binance)
│   ├── routers/         # API route handlers (market, alerts, health)
│   ├── services/        # Business logic (indicators, scheduler, telegram)
│   ├── static/          # Web interface assets (HTML/CSS/JS)
│   └── main.py          # FastAPI application entrypoint
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

## Official Desktop Client: PiyasaRadar

**PulseMarket** serves as the core backend data gateway for **[PiyasaRadar](https://github.com/mehmet-topaktas/PiyasaRadar)**, a cross-market desktop technical analysis and scanner application built with **Python** and **PyQt5**.

* **Real-Time Market Scanning:** Consumes PulseMarket's REST endpoints to monitor **BIST**, **US Equities**, and **Cryptocurrency** pairs.
* **Technical Indicator Engine:** Computes and visualizes **SMA**, **RSI**, and **MACD** signals on top of cached OHLCV market data.
* **End-to-End Architecture:** Demonstrates decoupled client-server communication between a FastAPI/Redis gateway and a native desktop UI.

## Masaüstü İstemci Uygulaması: PiyasaRadar

**PulseMarket**, **Python** ve **PyQt5** ile geliştirilen çoklu piyasa teknik analiz ve tarama uygulaması **[PiyasaRadar](https://github.com/mehmet-topaktas/PiyasaRadar)** için ana veri ağ geçidi (backend gateway) olarak çalışır.

* **Çoklu Piyasa Taraması:** **BIST**, **ABD Borsaları** ve **Kripto** paritelerini izlemek için doğrudan PulseMarket REST uç noktalarını tüketir.
* **Teknik İndikatör Analizi:** Redis önbellekli OHLCV verileri üzerinden **SMA**, **RSI** ve **MACD** sinyallerini hesaplayıp arayüzde görselleştirir.
* **Uçtan Uca Mimari:** FastAPI/Redis tabanlı veri katmanı ile masaüstü istemci arasındaki ayrık (decoupled) mimariyi örnekler.

---

## License / Lisans

This project is provided as-is for educational and personal use.  
Bu proje eğitim ve kişisel kullanım amacıyla olduğu gibi sunulmaktadır.

Data usage is subject to the terms of [borsapy](https://github.com/saidsurucu/borsapy), Borsa İstanbul, and Binance.

---

**Made with FastAPI + Redis + PostgreSQL + Docker**

## Developer / Geliştirici

**Mehmet Topaktaş**


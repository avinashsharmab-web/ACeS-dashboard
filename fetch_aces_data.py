import json
from datetime import datetime, timezone
import yfinance as yf

# Tickers on Yahoo Finance (free, no API key needed)
TICKERS = {
    "gold_usd": "GC=F",      # Gold Futures ($/oz)
    "usd_inr": "INR=X",      # USD/INR spot
    "dxy": "DX-Y.NYB",       # US Dollar Index (ICE DXY)
}

def fetch_monthly_series(ticker, period="5y"):
    """Fetch 5 years of monthly closing prices."""
    df = yf.download(ticker, period=period, interval="1mo", progress=False, auto_adjust=True)
    if df.empty:
        return {}
    close_col = df["Close"].squeeze()
    out = {}
    for dt, val in close_col.items():
        if val is not None and not (val != val):  # skip NaN
            out[dt.strftime("%Y-%m")] = round(float(val), 2)
    return out

def fetch_latest_spot(ticker):
    """Fetch the most recent available daily price."""
    df = yf.download(ticker, period="5d", interval="1d", progress=False, auto_adjust=True)
    if df.empty:
        return None
    val = df["Close"].squeeze().dropna().iloc[-1]
    return round(float(val), 2)

def main():
    payload = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "latest": {},
        "monthly": {}
    }

    for key, symbol in TICKERS.items():
        payload["latest"][key] = fetch_latest_spot(symbol)
        payload["monthly"][key] = fetch_monthly_series(symbol, period="5y")

    with open("aces_data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print("Saved aces_data.json:", payload["latest"])

if __name__ == "__main__":
    main()

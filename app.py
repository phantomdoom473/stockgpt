from flask import Flask, render_template, request
import yfinance as yf
import pandas as pd

app = Flask(__name__)

# Simple stock picker
def get_top_stocks():
    tickers = ["AAPL", "MSFT", "TSLA", "NVDA"]
    results = []

    for ticker in tickers:
        data = yf.download(ticker, period="6mo", interval="1d")
        if len(data) == 0:
            continue

        close_price = data['Close'].iloc[-1]
        sma_50 = data['Close'].rolling(window=50).mean().iloc[-1]
        rsi = calc_rsi(data['Close'], 14)

        if close_price > sma_50 and 40 < rsi < 70:
            info = yf.Ticker(ticker).info
            results.append({
                "name": info.get("longName", ticker),
                "symbol": ticker,
                "price": round(close_price, 2),
                "market_cap": format_market_cap(info.get("marketCap", 0))
            })

    return results

# RSI Calculation
def calc_rsi(series, period=14):
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs)) if loss.mean() != 0 else 100

# Market Cap Formatting
def format_market_cap(value):
    if value >= 1_000_000_000_000:
        return f"{value/1_000_000_000_000:.2f}T"
    elif value >= 1_000_000_000:
        return f"{value/1_000_000_000:.2f}B"
    elif value >= 1_000_000:
        return f"{value/1_000_000:.2f}M"
    else:
        return str(value)

@app.route("/", methods=["GET", "POST"])
def index():
    top_stocks = get_top_stocks()
    return render_template("index.html", stocks=top_stocks)

if __name__ == "__main__":
    app.run(debug=True)

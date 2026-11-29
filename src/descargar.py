import yfinance as yf

tickers = ["NVDA", "SPY", "QQQ"]
for t in tickers:
    df = yf.download(t, start="2021-01-01", auto_adjust=True)
    df.columns = df.columns.get_level_values(0)
    df.to_csv(f"data/raw/{t.lower()}.csv")
    print(t, len(df), df.index.max())

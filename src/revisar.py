from pathlib import Path

import pandas as pd

meta = pd.read_csv("data/tickers.csv")
filas = []
for t in meta["ticker"]:
    ruta = Path(f"data/raw/{t.lower()}.csv")
    if not ruta.exists():
        print(f"{t}: sin archivo")
        continue
    d = pd.read_csv(ruta, index_col="Date", parse_dates=True)
    r = d["Close"].pct_change()
    filas.append({
        "ticker": t, "filas": len(d),
        "desde": d.index.min().date(), "hasta": d.index.max().date(),
        "nulos": int(d.isna().sum().sum()),
        "duplicadas": int(d.index.duplicated().sum()),
        "mayor_alza": round(r.max(), 4), "mayor_caida": round(r.min(), 4),
    })
print(pd.DataFrame(filas).to_string(index=False))

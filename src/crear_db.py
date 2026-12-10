import sqlite3
from pathlib import Path

import pandas as pd

meta = pd.read_csv("data/tickers.csv")
frames = []
for t in meta["ticker"]:
    ruta = Path(f"data/raw/{t.lower()}.csv")
    if not ruta.exists():
        print(f"{t}: sin archivo, se omite")
        continue
    d = pd.read_csv(ruta, parse_dates=["Date"])
    d["ticker"] = t
    frames.append(d)

p = pd.concat(frames, ignore_index=True)
p = p.rename(columns={"Date": "fecha", "Close": "cierre", "High": "maximo",
                      "Low": "minimo", "Open": "apertura", "Volume": "volumen"})
p["fecha"] = p["fecha"].dt.strftime("%Y-%m-%d")
p = p[["ticker", "fecha", "apertura", "maximo", "minimo", "cierre", "volumen"]]

with sqlite3.connect("data/mercado.db") as con:
    p.to_sql("precios", con, if_exists="replace", index=False)
    meta.to_sql("empresas", con, if_exists="replace", index=False)
    print(con.execute(
        "SELECT ticker, COUNT(*), MIN(fecha), MAX(fecha) FROM precios GROUP BY ticker"
    ).fetchall())

import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import yfinance as yf

INICIO = "2021-01-01"
DATA = Path("data/raw")
completo = "--completo" in sys.argv
hoy = date.today()

tickers = pd.read_csv("data/tickers.csv")["ticker"].str.strip().tolist()

for t in tickers:
    ruta = DATA / f"{t.lower()}.csv"
    if ruta.exists() and not completo:
        previo = pd.read_csv(ruta, index_col="Date", parse_dates=True)
        inicio = previo.index.max().date() + timedelta(days=1)
    else:
        previo = None
        inicio = pd.Timestamp(INICIO).date()

    if inicio >= hoy:
        print(f"{t}: ya está al día ({inicio - timedelta(days=1)})")
        continue

    nuevo = yf.download(t, start=inicio, end=hoy, auto_adjust=True, progress=False)
    if nuevo.empty:
        print(f"{t}: sin datos nuevos (o revisa que el ticker esté bien escrito)")
        continue
    nuevo.columns = nuevo.columns.get_level_values(0)
    nuevo.index.name = "Date"

    total = nuevo if previo is None else pd.concat([previo, nuevo])
    total = total[~total.index.duplicated(keep="last")].sort_index()
    total.to_csv(ruta)
    print(f"{t}: +{len(nuevo)} filas, última fecha {total.index.max().date()}")

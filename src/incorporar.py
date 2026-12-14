import subprocess
import sys
from pathlib import Path

import pandas as pd
import yfinance as yf

RUTA = Path("data/tickers.csv")

PLANTILLA = """# Ficha: {t}

## Qué hace la empresa

## De qué depende (clientes, proveedores, ciclo del negocio)

## Riesgos principales (sección de factores de riesgo del reporte anual)

## Una noticia reciente y por qué importa

## Qué espero antes de ver los números

## Qué mostraron los números

## Decisión y por qué (entra al portafolio o sigue en estudio)
"""


def correr(script):
    subprocess.run([sys.executable, f"src/{script}"], check=False)


def metricas(r):
    acum = (1 + r).cumprod()
    años = len(r) / 252
    return pd.DataFrame({
        "retorno_anual": acum.iloc[-1] ** (1 / años) - 1,
        "volatilidad": r.std() * 252 ** 0.5,
        "drawdown_max": (acum / acum.cummax() - 1).min(),
        "sharpe": (r.mean() * 252) / (r.std() * 252 ** 0.5),
    }).round(3)


def datos_empresa(t):
    try:
        info = yf.Ticker(t).info
        return {
            "nombre": info.get("shortName", t),
            "tipo": "etf" if info.get("quoteType") == "ETF" else "accion",
            "sector": info.get("sector") or info.get("category") or "?",
            "pais": info.get("country") or "?",
            "moneda": info.get("currency", "USD"),
        }
    except Exception:
        return {"nombre": t, "tipo": "?", "sector": "?", "pais": "?", "moneda": "USD"}


args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args:
    sys.exit("Uso: python src/incorporar.py TICKER [--entrar]")
t = args[0].strip().upper()
entrar = "--entrar" in sys.argv

meta = pd.read_csv(RUTA)
if t not in meta["ticker"].values:
    fila = {"ticker": t, **datos_empresa(t), "en_portafolio": 0}
    meta = pd.concat([meta, pd.DataFrame([fila])], ignore_index=True)
    meta.to_csv(RUTA, index=False)
    print(f"{t} agregada a la lista: {fila}")
else:
    print(f"{t} ya estaba en la lista")

correr("descargar.py")
correr("crear_db.py")
correr("revisar.py")

if not Path(f"data/raw/{t.lower()}.csv").exists():
    sys.exit(f"No hay datos de {t}: revisa que el ticker esté bien escrito.")

ficha = Path(f"docs/fichas/{t}.md")
if not ficha.exists():
    ficha.parent.mkdir(parents=True, exist_ok=True)
    ficha.write_text(PLANTILLA.format(t=t))
    print(f"\nFicha creada para que la llenes: {ficha}")

base = meta.loc[(meta["en_portafolio"] == 1) & (meta["ticker"] != t), "ticker"].tolist()
if base:
    cols = base + [t]
    precios = pd.DataFrame({
        x: pd.read_csv(f"data/raw/{x.lower()}.csv", index_col="Date", parse_dates=True)["Close"]
        for x in cols
    }).dropna()
    r = precios.pct_change().dropna()
    print(f"\nPeríodo común: {r.index.min().date()} a {r.index.max().date()} ({len(r)} días)")
    comp = pd.DataFrame({
        t: r[t],
        "portafolio_actual": r[base].mean(axis=1),
        f"portafolio_con_{t}": r[cols].mean(axis=1),
    })
    print("\nMétricas (tasa libre de riesgo en 0, rebalanceo diario simplificado):")
    print(metricas(comp).to_string())
    print(f"\nCorrelación de {t} con cada activo del portafolio:")
    print(r[base].corrwith(r[t]).round(2).to_string())
    if "SPY" in r.columns and t != "SPY":
        print(f"\nBeta de {t} vs SPY: {r[t].cov(r['SPY']) / r['SPY'].var():.2f}")
else:
    print("\nNo hay activos en el portafolio con los que comparar.")

if entrar:
    meta.loc[meta["ticker"] == t, "en_portafolio"] = 1
    meta.to_csv(RUTA, index=False)
    activos = meta.loc[meta["en_portafolio"] == 1, "ticker"].tolist()
    print(f"\n{t} ahora está en el portafolio: {activos} ({1 / len(activos):.1%} cada uno)")
else:
    print(f"\n{t} queda en estudio. Para meterla al portafolio: nvda-add {t} --entrar")

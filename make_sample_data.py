"""Generuje syntetické e-commerce dáta v schéme Online Retail II (na testovanie a demo).
Slúži na overenie pipeline-u bez sťahovania a na demo dashboard. Pre reálne výsledky
spusti pipeline na skutočnom datasete."""
import numpy as np, pandas as pd

_COUNTRIES = [("United Kingdom", 0.86), ("EIRE", 0.03), ("Germany", 0.03), ("France", 0.025),
              ("Netherlands", 0.015), ("Spain", 0.012), ("Belgium", 0.01),
              ("Australia", 0.008), ("Portugal", 0.005), ("Sweden", 0.005)]
_ADJ = ["VINTAGE", "RETRO", "CERAMIC", "GLASS", "WOODEN", "METAL", "PAPER", "FELT", "ENAMEL", "FLORAL"]
_NOUN = ["HEART", "LANTERN", "MUG", "CANDLE HOLDER", "NOTEBOOK", "DECORATION", "GIFT BAG",
         "BUNTING", "CLOCK", "TRINKET BOX", "COASTER", "CUSHION COVER", "DOORMAT", "JAR", "KEY RING"]

def _products(n, rng):
    combos = [f"{a} {b}" for a in _ADJ for b in _NOUN]
    combos = list(rng.permutation(combos))
    while len(combos) < n: combos.append(f"{combos[len(combos) % 150]} {len(combos)}")
    descs = [str(x) for x in combos[:n]]
    codes = [str(rng.integers(10000, 99999)) for _ in range(n)]
    prices = np.round(rng.gamma(2.0, 1.6, n) + 0.4, 2)
    return pd.DataFrame({"StockCode": codes, "Description": descs, "Price": prices})

def generate(n_customers=800, seed=42):
    rng = np.random.default_rng(seed)
    prods = _products(160, rng)
    countries = [c for c, _ in _COUNTRIES]; cw = np.array([w for _, w in _COUNTRIES]); cw = cw / cw.sum()
    cust_country = {cid: rng.choice(countries, p=cw) for cid in range(12346, 12346 + n_customers)}
    n_orders = {cid: int(max(1, rng.gamma(1.4, 1.9))) for cid in cust_country}  # veľa jednorazových, dlhý chvost verných
    month_w = np.array([0.6, 0.6, 0.7, 0.7, 0.8, 0.85, 0.9, 0.95, 1.1, 1.4, 1.8, 1.6])  # Q4 sezónnosť
    months = pd.period_range("2009-12", "2011-12", freq="M")
    mw = np.array([month_w[m.month - 1] for m in months]); mw = mw / mw.sum()
    rows = []; inv = 536365
    for cid, k in n_orders.items():
        for _ in range(k):
            per = rng.choice(months, p=mw)
            dt = pd.Timestamp(per.year, per.month, int(rng.integers(1, 28)), int(rng.integers(7, 20)), int(rng.integers(0, 60)))
            inv += 1; picks = prods.sample(int(max(1, rng.poisson(3))), random_state=int(rng.integers(0, 1_000_000_000)))
            for _, p in picks.iterrows():
                q = int(max(1, rng.gamma(2.0, 4.0)))
                rows.append([str(inv), p.StockCode, p.Description, q, dt, p.Price, cid, cust_country[cid]])
    df = pd.DataFrame(rows, columns=["Invoice", "StockCode", "Description", "Quantity",
                                     "InvoiceDate", "Price", "Customer ID", "Country"])
    miss = df.sample(frac=0.08, random_state=seed + 1).index  # časť bez Customer ID (ako v realite)
    df.loc[miss, "Customer ID"] = np.nan
    canc = df.dropna(subset=["Customer ID"]).sample(frac=0.02, random_state=seed).copy()  # ~2 % storná
    canc["Invoice"] = "C" + canc["Invoice"].astype(str); canc["Quantity"] = -canc["Quantity"]
    canc["InvoiceDate"] = canc["InvoiceDate"] + pd.to_timedelta(rng.integers(1, 20, len(canc)), unit="D")
    return pd.concat([df, canc], ignore_index=True).sample(frac=1, random_state=seed).reset_index(drop=True)

if __name__ == "__main__":
    from pathlib import Path
    d = generate(); Path("outputs").mkdir(exist_ok=True)
    d.to_csv("outputs/sample_online_retail.csv", index=False)
    print(f"Wrote {len(d):,} rows -> outputs/sample_online_retail.csv")

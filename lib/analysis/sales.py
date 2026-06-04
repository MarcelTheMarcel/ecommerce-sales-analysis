"""E-commerce analytické moduly. Vstup = vyčistený 'sales' DataFrame."""
import pandas as pd

def revenue_by_period(df, date_col="invoice_date", amount_col="amount", freq="ME"):
    """Tržby agregované po období (D/W/ME)."""
    s = df.set_index(date_col)[amount_col].resample(freq).sum()
    return s.rename("revenue").reset_index()

def aov(df, order_col="invoice", amount_col="amount"):
    """Priemerná hodnota objednávky."""
    return df.groupby(order_col)[amount_col].sum().mean()

def aov_by_period(df, date_col="invoice_date", order_col="invoice", amount_col="amount", freq="ME"):
    """AOV po období = tržby / počet objednávok v období."""
    g = df.set_index(date_col)
    rev = g[amount_col].resample(freq).sum()
    orders = g[order_col].resample(freq).nunique()
    return (rev / orders).rename("aov").reset_index()

def top_products(df, product_col="description", amount_col="amount", n=10):
    """Top produkty podľa tržieb."""
    s = df.groupby(product_col)[amount_col].sum().sort_values(ascending=False).head(n)
    return s.rename("revenue").reset_index()

def revenue_by_country(df, country_col="country", amount_col="amount", n=10):
    """Tržby podľa krajiny."""
    s = df.groupby(country_col)[amount_col].sum().sort_values(ascending=False).head(n)
    return s.rename("revenue").reset_index()

def new_vs_returning(df, customer_col="customer_id", order_col="invoice", amount_col="amount"):
    """Rozdelenie zákazníkov a tržieb na jednorazových vs. vracajúcich sa."""
    d = df.dropna(subset=[customer_col])
    orders = d.groupby(customer_col)[order_col].nunique()
    rev = d.groupby(customer_col)[amount_col].sum()
    repeat = orders[orders > 1].index
    n_total = len(orders); n_repeat = len(repeat)
    return {"customers_total": int(n_total), "customers_repeat": int(n_repeat),
            "customers_onetime": int(n_total - n_repeat),
            "repeat_rate": float(n_repeat / n_total) if n_total else 0.0,
            "revenue_repeat": float(rev[rev.index.isin(repeat)].sum()),
            "revenue_onetime": float(rev[~rev.index.isin(repeat)].sum())}

def rfm(df, customer_col="customer_id", date_col="invoice_date", order_col="invoice", amount_col="amount", snapshot=None):
    """RFM tabuľka (Recency / Frequency / Monetary) na zákazníka."""
    d = df.dropna(subset=[customer_col])
    snapshot = snapshot or d[date_col].max()
    g = d.groupby(customer_col).agg(
        recency=(date_col, lambda x: (snapshot - x.max()).days),
        frequency=(order_col, "nunique"),
        monetary=(amount_col, "sum"))
    return g.reset_index()

def rfm_segments(rfm_df):
    """Priradí RFM skóre (kvartily) a segmentové štítky."""
    d = rfm_df.copy()
    d["r"] = pd.qcut(d["recency"].rank(method="first"), 4, labels=[4, 3, 2, 1]).astype(int)
    d["f"] = pd.qcut(d["frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    d["m"] = pd.qcut(d["monetary"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    def seg(row):
        r = row["r"]; fm = (row["f"] + row["m"]) / 2
        if r >= 4 and fm >= 3: return "Champions"
        if r >= 3 and fm >= 3: return "Loyal"
        if r >= 3: return "Potential / New"
        if r == 2: return "At Risk"
        return "Hibernating"
    d["segment"] = d.apply(seg, axis=1)
    return d

def segment_summary(seg_df):
    """Zhrnutie segmentov: počet zákazníkov a ich hodnota."""
    g = seg_df.groupby("segment").agg(customers=("segment", "size"),
                                      monetary=("monetary", "sum")).sort_values("monetary", ascending=False)
    return g.reset_index()

def cancellation_stats(sales, cancellations, amount_col="amount"):
    """Miera vrátení/storien podľa hodnoty."""
    gross = sales[amount_col].sum()
    returned = -cancellations[amount_col].sum() if len(cancellations) else 0.0
    rate = returned / (gross + returned) if (gross + returned) else 0.0
    return {"gross_revenue": float(gross), "returned_value": float(returned), "return_rate": float(rate)}

def kpis(sales, nvr, canc, date_col="invoice_date", order_col="invoice", customer_col="customer_id", amount_col="amount"):
    """Súhrnné KPI pre hlavičku dashboardu."""
    return {"total_revenue": float(sales[amount_col].sum()),
            "n_orders": int(sales[order_col].nunique()),
            "n_customers": int(sales[customer_col].dropna().nunique()),
            "aov": float(aov(sales, order_col, amount_col)),
            "period_start": sales[date_col].min(), "period_end": sales[date_col].max(),
            "repeat_rate": nvr["repeat_rate"], "return_rate": canc["return_rate"]}

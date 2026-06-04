"""Opakovateľné čistenie pre e-commerce transakčné dáta (Online Retail a podobné)."""
import pandas as pd

# kanonické názvy stĺpcov -> aliasy z rôznych verzií datasetu
_ALIASES = {
    "invoice": ["invoice", "invoiceno", "invoice_no"],
    "stock_code": ["stockcode", "stock_code"],
    "description": ["description"],
    "quantity": ["quantity"],
    "invoice_date": ["invoicedate", "invoice_date"],
    "unit_price": ["unitprice", "unit_price", "price"],
    "customer_id": ["customerid", "customer_id", "customer"],
    "country": ["country"],
}

def standardize_columns(df):
    """Názvy stĺpcov na lowercase, strip, snake_case."""
    df = df.copy()
    df.columns = (df.columns.str.strip().str.lower()
                  .str.replace(r"[^\w]+", "_", regex=True).str.strip("_"))
    return df

def normalize_retail_columns(df):
    """Zjednotí názvy stĺpcov naprieč verziami Online Retail na kanonické."""
    df = standardize_columns(df); rename = {}
    for canon, aliases in _ALIASES.items():
        for a in aliases:
            if a in df.columns: rename[a] = canon; break
    return df.rename(columns=rename)

def parse_dates(df, cols):
    """Skonvertuje zadané stĺpce na datetime."""
    df = df.copy()
    for c in cols: df[c] = pd.to_datetime(df[c], errors="coerce")
    return df

def add_amount(df, qty="quantity", price="unit_price", out="amount"):
    """Dorobí stĺpec hodnoty riadku = množstvo × jednotková cena."""
    df = df.copy(); df[out] = df[qty] * df[price]; return df

def drop_dupes(df, subset=None):
    return df.drop_duplicates(subset=subset).reset_index(drop=True)

def prepare_retail(df):
    """Plné čistenie: normalizuje stĺpce, parsuje dátum, dorobí amount a rozdelí dáta
    na predaje (valid, kladné) a storná (faktúry s prefixom 'C'). Vracia (sales, cancellations)."""
    df = normalize_retail_columns(df)
    df = parse_dates(df, ["invoice_date"])
    df = add_amount(df)
    inv = df["invoice"].astype(str).str.upper()
    is_cancel = inv.str.startswith("C")
    cancellations = df[is_cancel].copy()
    sales = df[~is_cancel & (df["quantity"] > 0) & (df["unit_price"] > 0)].copy()
    sales = sales.dropna(subset=["invoice_date"])
    return sales.reset_index(drop=True), cancellations.reset_index(drop=True)

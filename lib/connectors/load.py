"""Znovupoužiteľné načítanie dát. Začni súbormi; Shopify/GA4 atď. dopĺňaj podľa potreby."""
import pandas as pd
from pathlib import Path

def load_file(path):
    """Načíta CSV alebo Excel do DataFrame. Pri XLSX spojí všetky listy
    (Online Retail II býva v dvoch listoch po rokoch)."""
    p = Path(path); ext = p.suffix.lower()
    if ext == ".csv": return pd.read_csv(p, encoding_errors="ignore")
    if ext in (".xlsx", ".xls"):
        sheets = pd.read_excel(p, sheet_name=None)
        return pd.concat(sheets.values(), ignore_index=True)
    raise ValueError(f"Nepodporovaný typ súboru: {ext}")

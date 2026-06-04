# E-commerce Sales & Customer Analysis — Online Retail II

A client-style performance review that turns two years of online-retail transactions into
**business decisions**, not just charts. Built from a clean, reusable Python pipeline that any
similar transactional dataset can be plugged into.

> **Live dashboard:** _add your GitHub Pages link here_ → `https://<user>.github.io/<repo>/dashboard.html`

![dashboard](outputs/dashboard.html)

---

## What this answers

- How are **revenue and average order value** trending, and where is the seasonality?
- Which **products and countries** drive the business?
- How much revenue comes from **repeat vs one-time** customers?
- Which **customer segments** (RFM) hold the most value — and which are slipping away?
- How much is lost to **returns / cancellations**?

Each section ends in a concrete, money-quantified recommendation (win-back, returns, international growth).

## What's inside

```
run_analysis.py        # end-to-end pipeline: load → clean → analyse → dashboard + CSV exports
make_sample_data.py    # synthetic data in the Online Retail II schema (for the demo)
lib/
  connectors/load.py   # load CSV / multi-sheet XLSX
  cleaning/clean.py    # column normalisation, amount, split sales vs cancellations
  analysis/sales.py    # revenue, AOV, top products, country, new-vs-returning, RFM, KPIs
  utils/viz.py         # shared editorial Plotly theme
  utils/dashboard.py   # reusable standalone-HTML dashboard builder
outputs/
  dashboard.html       # the deliverable (self-contained, hostable)
  *.csv                # tidy exports (ready for Looker / Data Studio)
```

## Run it

```bash
pip install -r requirements.txt

# 1) demo on synthetic data (no download needed)
python run_analysis.py

# 2) the real dataset — download Online Retail II, then:
python run_analysis.py path/to/online_retail_II.csv
```

Get the real data via the [UCI ML Repository (id 502)](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
or `pip install ucimlrepo` → `fetch_ucirepo(id=502)`. The CSV/XLSX column names are handled automatically.

## Host the dashboard for free

`dashboard.html` is a single self-contained file. Push the repo, enable **GitHub Pages** (Settings → Pages
→ deploy from `main`), and share the link to `dashboard.html`.

## Tech

Python · pandas · Plotly. Editorial design system (Fraunces / Schibsted Grotesk / IBM Plex Mono).

## Data & license

Online Retail II — UCI Machine Learning Repository, **CC BY 4.0**. A real, anonymised UK online gift
retailer (Dec 2009 – Dec 2011). The figures in the committed demo use **synthetic data** for layout;
re-run on the real dataset for actual numbers.

"""Hlavný pipeline: načíta -> vyčistí -> spočíta metriky -> postaví dashboard + CSV exporty.

Spustenie:
    python run_analysis.py                  # syntetické demo dáta
    python run_analysis.py data/online.csv  # reálny dataset (CSV alebo XLSX)
"""
import sys
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go

from lib.connectors.load import load_file
from lib.cleaning.clean import prepare_retail
from lib.analysis import sales as A
from lib.utils.viz import apply_theme, PALETTE
from lib.utils.dashboard import build_dashboard, kpi_card, finding_card, chart_block
from make_sample_data import generate

OUT = Path("outputs"); OUT.mkdir(exist_ok=True)
apply_theme()
money = lambda x: f"£{x:,.0f}"
pct = lambda x: f"{x*100:.1f}%"
short = lambda s, n=30: s if len(str(s)) <= n else str(s)[:n - 1] + "…"

# --- 1. načítanie ---
if len(sys.argv) > 1 and Path(sys.argv[1]).exists():
    raw = load_file(sys.argv[1]); source = "real"
    print(f"Loaded real data: {sys.argv[1]} ({len(raw):,} rows)")
else:
    raw = generate(); source = "sample"
    print(f"No data file given -> using synthetic demo data ({len(raw):,} rows)")

# --- 2. čistenie ---
sales, canc = prepare_retail(raw)
print(f"Clean sales rows: {len(sales):,} | cancellations: {len(canc):,}")

# --- 3. metriky ---
rev_m = A.revenue_by_period(sales)
aov_m = A.aov_by_period(sales)
topp = A.top_products(sales, n=10)
ctry = A.revenue_by_country(sales, n=8)
nvr = A.new_vs_returning(sales)
seg_df = A.rfm_segments(A.rfm(sales))
seg_sum = A.segment_summary(seg_df)
cstats = A.cancellation_stats(sales, canc)
k = A.kpis(sales, nvr, cstats)

at_risk = seg_sum[seg_sum["segment"].isin(["At Risk", "Hibernating"])]["monetary"].sum()
total_rev = k["total_revenue"]
dom = sales[sales["country"].str.contains("United Kingdom", case=False, na=False)]["amount"].sum()
intl_share = (total_rev - dom) / total_rev if total_rev else 0.0

# --- 4. grafy ---
fig_rev = px.area(rev_m, x="invoice_date", y="revenue")
fig_rev.update_traces(line_color=PALETTE[0], fillcolor="rgba(31,111,92,.12)")
fig_rev.update_layout(height=360, yaxis_title="Revenue (£)", xaxis_title=None)

fig_aov = px.line(aov_m, x="invoice_date", y="aov", markers=True)
fig_aov.update_traces(line_color=PALETTE[2]); fig_aov.update_layout(height=300, yaxis_title="AOV (£)", xaxis_title=None)

tp = topp.iloc[::-1].copy(); tp["label"] = tp["description"].map(lambda s: short(s, 40))
fig_top = px.bar(tp, x="revenue", y="label", orientation="h")
fig_top.update_traces(marker_color=PALETTE[0])
fig_top.update_layout(height=300, yaxis_title=None, xaxis_title="Revenue (£)",
                      yaxis=dict(categoryorder="array", categoryarray=tp["label"].tolist(), automargin=True))

cc = ctry.iloc[::-1]
fig_ctry = px.bar(cc, x="revenue", y="country", orientation="h")
fig_ctry.update_traces(marker_color=PALETTE[3])
fig_ctry.update_layout(height=300, yaxis_title=None, xaxis_title="Revenue (£)",
                       yaxis=dict(categoryorder="array", categoryarray=cc["country"].tolist(), automargin=True))

seg_order = ["Champions", "Loyal", "Potential / New", "At Risk", "Hibernating"]
seg_plot = seg_sum.set_index("segment").reindex(seg_order).dropna().reset_index()
fig_seg = px.bar(seg_plot, x="segment", y="customers")
fig_seg.update_traces(marker_color=PALETTE[0])
fig_seg.update_layout(height=300, yaxis_title="Customers", xaxis_title=None,
                      xaxis=dict(categoryorder="array", categoryarray=seg_plot["segment"].tolist()))

fig_nvr = go.Figure(go.Pie(values=[nvr["revenue_onetime"], nvr["revenue_repeat"]],
                           labels=["One-time customers", "Repeat customers"], hole=.62,
                           marker_colors=[PALETTE[4], PALETTE[0]], sort=False))
fig_nvr.update_layout(height=300)

# --- 5. KPI karty ---
kpis_html = [
    kpi_card("Total revenue", money(k["total_revenue"]), f'{k["period_start"]:%b %Y} – {k["period_end"]:%b %Y}'),
    kpi_card("Orders", f'{k["n_orders"]:,}'),
    kpi_card("Customers", f'{k["n_customers"]:,}'),
    kpi_card("Avg. order value", money(k["aov"])),
    kpi_card("Repeat rate", pct(k["repeat_rate"]), "customers who reorder"),
    kpi_card("Return rate", pct(k["return_rate"]), "by value (cancellations)"),
]

# --- 6. grafové bloky ---
charts_html = [
    chart_block("Monthly revenue", fig_rev, "Strong seasonal build-up into Q4.", wide=True),
    chart_block("Average order value over time", fig_aov),
    chart_block("Top products by revenue", fig_top),
    chart_block("Revenue by country", fig_ctry, "Domestic-heavy; international is an untapped lever."),
    chart_block("Customer segments (RFM)", fig_seg, "Where value sits across the customer base."),
    chart_block("Revenue: one-time vs repeat", fig_nvr),
]

# --- 7. odporúčania (decision layer) ---
findings_html = [
    finding_card(1, "Win back high-value lapsed customers",
        f'Even with a healthy {pct(k["repeat_rate"])} repeat rate, the "At Risk" and "Hibernating" '
        f'segments still hold about {money(at_risk)} in historical value that is slipping away. A targeted '
        f'win-back campaign (email + incentive) to these segments is the cheapest revenue available.',
        f'Recovering 20% ≈ {money(0.2 * at_risk)}'),
    finding_card(2, "Cut revenue lost to returns",
        f'Cancellations represent {pct(k["return_rate"])} of revenue ({money(cstats["returned_value"])}). '
        f'Reviewing the most-returned products and their listings / quality control directly protects margin.',
        f'Reducing returns 25% ≈ {money(0.25 * cstats["returned_value"])}'),
    finding_card(3, "Grow underexploited international demand",
        f'International orders make up only {pct(intl_share)} of revenue today. Expanding shipping and '
        f'targeted marketing to the strongest non-UK countries is a clear, low-competition growth lever.',
        f'+3pp international share ≈ {money(0.03 * total_rev)}'),
]

# --- 8. zostavenie ---
footer = ("Data source: Online Retail II — UCI Machine Learning Repository, CC BY 4.0. "
          + ("<strong>Figures shown use synthetic demo data</strong> for layout; re-run on the real dataset for actual numbers. "
             if source == "sample" else "Analysis of the real anonymised dataset. ")
          + "Prepared by Marcel Durza.")
meta = {"kicker": "E-COMMERCE PERFORMANCE REVIEW",
        "title": "Sales & Customer Performance Review",
        "subtitle": f'{k["period_start"]:%b %Y} – {k["period_end"]:%b %Y} · UK-based online gift retailer',
        "prepared": "Prepared by Marcel Durza · Data analyst"}

out_html = build_dashboard(OUT / "dashboard.html", meta, kpis_html, charts_html, findings_html, footer)

# CSV exporty pre Data Studio
rev_m.to_csv(OUT / "monthly_revenue.csv", index=False)
aov_m.to_csv(OUT / "aov_monthly.csv", index=False)
topp.to_csv(OUT / "top_products.csv", index=False)
ctry.to_csv(OUT / "country_revenue.csv", index=False)
seg_df.to_csv(OUT / "rfm_segments.csv", index=False)
seg_sum.to_csv(OUT / "segment_summary.csv", index=False)

print("\n=== KPI SUMMARY ===")
print(f"Revenue {money(k['total_revenue'])} | Orders {k['n_orders']:,} | Customers {k['n_customers']:,}")
print(f"AOV {money(k['aov'])} | Repeat {pct(k['repeat_rate'])} | Returns {pct(k['return_rate'])}")
print(f"At-risk value {money(at_risk)} | Intl share {pct(intl_share)}")
print(f"\nDashboard -> {out_html}")
print(f"CSV exports -> {OUT}/")

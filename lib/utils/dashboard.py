"""Znovupoužiteľný staviteľ samostatného HTML dashboardu z metrík a grafov."""
from pathlib import Path

_PLOTLY_CDN = "https://cdn.plot.ly/plotly-2.35.2.min.js"

def fig_div(fig):
    """HTML <div> pre plotly figúru (plotly.js sa načíta raz cez CDN v stránke)."""
    return fig.to_html(full_html=False, include_plotlyjs=False, default_width="100%",
                       config={"displayModeBar": False, "responsive": True})

def kpi_card(label, value, sub=""):
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    return (f'<div class="kpi"><div class="kpi-label">{label}</div>'
            f'<div class="kpi-value">{value}</div>{sub_html}</div>')

def finding_card(idx, title, body, impact):
    return (f'<div class="finding"><div class="finding-num">{idx:02d}</div>'
            f'<div class="finding-body"><h4>{title}</h4><p>{body}</p>'
            f'<div class="impact">{impact}</div></div></div>')

def chart_block(title, fig, note="", wide=False):
    cls = "chart wide" if wide else "chart"
    note_html = f'<p class="chart-note">{note}</p>' if note else ""
    return f'<section class="{cls}"><h3>{title}</h3>{note_html}{fig_div(fig)}</section>'

def build_dashboard(out_path, meta, kpi_cards, chart_blocks, finding_cards, footer=""):
    """Poskladá a zapíše samostatný HTML dashboard."""
    html = (_TEMPLATE
            .replace("__PLOTLY_CDN__", _PLOTLY_CDN)
            .replace("__KICKER__", meta.get("kicker", ""))
            .replace("__TITLE__", meta.get("title", "Performance Review"))
            .replace("__SUBTITLE__", meta.get("subtitle", ""))
            .replace("__PREPARED__", meta.get("prepared", ""))
            .replace("__KPIS__", "\n".join(kpi_cards))
            .replace("__CHARTS__", "\n".join(chart_blocks))
            .replace("__FINDINGS__", "\n".join(finding_cards))
            .replace("__FOOTER__", footer))
    Path(out_path).write_text(html, encoding="utf-8")
    return str(out_path)

_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=IBM+Plex+Mono:wght@400;500;600&family=Schibsted+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
<script src="__PLOTLY_CDN__"></script>
<style>
:root{
  --bg:#F4F0E8; --surface:#FFFFFF; --ink:#16130F; --muted:#6E675E;
  --accent:#1F6F5C; --accent-2:#C8643C; --border:#E2DACB; --radius:14px;
}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font-family:'Schibsted Grotesk',sans-serif;
  line-height:1.5;-webkit-font-smoothing:antialiased;padding:52px 22px}
.wrap{max-width:1180px;margin:0 auto}
.kicker{font-family:'IBM Plex Mono',monospace;font-size:12px;letter-spacing:.2em;
  text-transform:uppercase;color:var(--accent);margin-bottom:16px}
h1{font-family:'Fraunces',serif;font-weight:600;font-size:clamp(34px,5.2vw,54px);
  line-height:1.04;letter-spacing:-.01em;max-width:20ch}
.sub{color:var(--muted);margin-top:16px;font-size:17px;max-width:60ch}
.prepared{font-family:'IBM Plex Mono',monospace;font-size:12px;color:var(--muted);margin-top:10px;letter-spacing:.02em}
hr.rule{border:0;border-top:1px solid var(--border);margin:34px 0}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(166px,1fr));gap:14px}
.kpi{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:18px 16px 16px}
.kpi-label{font-size:11.5px;letter-spacing:.04em;text-transform:uppercase;color:var(--muted);line-height:1.3;min-height:2.6em}
.kpi-value{font-family:'IBM Plex Mono',monospace;font-size:22px;font-weight:600;margin-top:8px;letter-spacing:-.02em;white-space:nowrap}
.kpi-sub{font-size:12px;color:var(--muted);margin-top:5px}
.section-title{font-family:'IBM Plex Mono',monospace;font-size:12px;letter-spacing:.2em;
  text-transform:uppercase;color:var(--muted);margin:42px 0 16px}
.charts{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.chart{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:20px 22px}
.chart.wide{grid-column:1/-1}
.chart h3{font-family:'Fraunces',serif;font-weight:600;font-size:20px;letter-spacing:-.01em}
.chart-note{color:var(--muted);font-size:13px;margin:2px 0 12px}
.findings{display:grid;gap:14px}
.finding{display:grid;grid-template-columns:auto 1fr;gap:22px;background:var(--surface);
  border:1px solid var(--border);border-left:3px solid var(--accent);border-radius:var(--radius);padding:22px 26px}
.finding-num{font-family:'Fraunces',serif;font-size:42px;font-weight:600;color:var(--accent);line-height:.9}
.finding h4{font-family:'Schibsted Grotesk',sans-serif;font-weight:700;font-size:18px;margin-bottom:7px}
.finding p{color:var(--muted);font-size:15px;max-width:74ch}
.impact{display:inline-block;margin-top:13px;background:var(--accent);color:#fff;
  font-family:'IBM Plex Mono',monospace;font-size:12.5px;font-weight:500;padding:6px 13px;border-radius:999px}
footer{margin-top:46px;color:var(--muted);font-size:12.5px;border-top:1px solid var(--border);padding-top:18px;line-height:1.6}
footer a{color:var(--accent)}
@keyframes rise{to{opacity:1;transform:none}}
.kpi,.chart,.finding{opacity:0;transform:translateY(12px);animation:rise .55s cubic-bezier(.2,.7,.2,1) forwards}
.kpi:nth-child(1){animation-delay:.04s}.kpi:nth-child(2){animation-delay:.09s}
.kpi:nth-child(3){animation-delay:.14s}.kpi:nth-child(4){animation-delay:.19s}
.kpi:nth-child(5){animation-delay:.24s}.kpi:nth-child(6){animation-delay:.29s}
.charts .chart:nth-child(1){animation-delay:.12s}.charts .chart:nth-child(2){animation-delay:.18s}
.charts .chart:nth-child(3){animation-delay:.24s}.charts .chart:nth-child(4){animation-delay:.3s}
.charts .chart:nth-child(5){animation-delay:.36s}.charts .chart:nth-child(6){animation-delay:.42s}
@media(max-width:760px){.charts{grid-template-columns:1fr}.finding{grid-template-columns:1fr;gap:8px}}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="kicker">__KICKER__</div>
    <h1>__TITLE__</h1>
    <p class="sub">__SUBTITLE__</p>
    <p class="prepared">__PREPARED__</p>
  </header>
  <hr class="rule">
  <div class="kpis">__KPIS__</div>
  <div class="section-title">Performance</div>
  <div class="charts">__CHARTS__</div>
  <div class="section-title">Key findings &amp; recommendations</div>
  <div class="findings">__FINDINGS__</div>
  <footer>__FOOTER__</footer>
</div>
</body>
</html>"""

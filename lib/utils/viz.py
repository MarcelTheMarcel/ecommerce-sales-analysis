"""Jednotný vizuálny štýl grafov — editorial/premium paleta pre klientske dashboardy."""
import plotly.io as pio
import plotly.graph_objects as go

PALETTE = ["#1F6F5C", "#C8643C", "#3A7D8C", "#D9A441", "#7A746E", "#9C3B2E"]
INK = "#16130F"; MUTED = "#6E675E"; GRID = "#E7E1D6"; FONT = "Schibsted Grotesk, sans-serif"

def apply_theme():
    """Zaregistruje a nastaví čistú editorial plotly tému 'ecom'."""
    pio.templates["ecom"] = go.layout.Template(layout=dict(
        font=dict(family=FONT, size=13, color=INK), colorway=PALETTE,
        plot_bgcolor="white", paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(gridcolor=GRID, linecolor=GRID, zeroline=False, tickcolor=GRID),
        yaxis=dict(gridcolor=GRID, linecolor=GRID, zeroline=False, tickcolor=GRID),
        margin=dict(l=54, r=20, t=18, b=40), hoverlabel=dict(font_size=12),
        legend=dict(font_size=12)))
    pio.templates.default = "ecom"
    return "ecom"

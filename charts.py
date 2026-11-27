"""Plotly figure builders. One function per chart; every title states the takeaway.

Design rules used everywhere
  * one highlight colour per chart (blue = the problem, grey = reference, black = your state), everything else in neutral sand (preattentive attribute: colour)
  * values labelled directly on the marks, no legends to decode
  * fonts >= 15 px so it reads from the back of a room
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.colors import sample_colorscale

from analysis import MONTHS, mercator_y
from theme import BLUES, FONT, GREYS, PAL

HILITE = PAL["ink"]
GREY = "#8A8A8A"


# ---------------------------------------------------------------- shared styling
def style(fig: go.Figure, title: str, subtitle: str | None = None, height: int = 460,
          margin: dict | None = None) -> go.Figure:
    sub = f"<br><span style='font-size:15px;color:{PAL['muted']};font-weight:400'>{subtitle}</span>" if subtitle else ""
    fig.update_layout(
        template="none", height=height, showlegend=False,
        font=dict(family=FONT, size=16, color=PAL["ink"]),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        title=dict(text=f"<b>{title}</b>{sub}", x=0.01, xanchor="left", y=0.94, yanchor="top",
                   font=dict(size=22, color=PAL["ink"])),
        margin=margin or dict(l=30, r=30, t=105 if subtitle else 80, b=30),
        hoverlabel=dict(font_size=15, bgcolor="white", font_family=FONT),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=PAL["sand"], tickfont=dict(size=15), automargin=True)
    fig.update_yaxes(gridcolor="#E6E6E6", zeroline=False, tickfont=dict(size=15), automargin=True)
    return fig


def _fmt_date(ts: pd.Timestamp) -> str:
    return f"{MONTHS[ts.month - 1]} {ts.year}"


# ---------------------------------------------------------------- ACT 1
def annual_inflation(d: pd.DataFrame) -> go.Figure:
    """Annual inflation, red where it breaks above Banxico's 2-4% range."""
    d = d.dropna(subset=["var_a"])
    hi = np.maximum(d["var_a"], 4)
    fig = go.Figure()
    fig.add_hrect(y0=2, y1=4, fillcolor=PAL["sand"], opacity=0.35, line_width=0)
    fig.add_trace(go.Scatter(x=d["date"], y=[4] * len(d), mode="lines", line=dict(width=0), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=d["date"], y=hi, mode="lines", line=dict(width=0), fill="tonexty",
                             fillcolor="rgba(36,87,197,0.30)", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=d["date"], y=d["var_a"], mode="lines", line=dict(color=PAL["ink"], width=4),
                             hovertemplate="%{x|%b %Y}: <b>%{y:.2f}%</b><extra></extra>"))
    peak = d.loc[d["var_a"].idxmax()]
    last = d.iloc[-1]
    fig.add_annotation(x=peak["date"], y=peak["var_a"], text=f"<b>Peak {peak['var_a']:.1f}%</b><br>{_fmt_date(peak['date'])}",
                       showarrow=True, arrowhead=2, arrowcolor=PAL["accent"], arrowwidth=2, ax=70, ay=-5,
                       font=dict(size=17, color=PAL["accent_dk"]), align="left")
    fig.add_trace(go.Scatter(x=[last["date"]], y=[last["var_a"]], mode="markers",
                             marker=dict(size=15, color=PAL["dark"], line=dict(color="white", width=3)),
                             hoverinfo="skip"))
    fig.add_annotation(x=last["date"], y=last["var_a"], text=f"<b>{last['var_a']:.2f}%</b><br>{_fmt_date(last['date'])}",
                       showarrow=True, arrowhead=0, arrowcolor=PAL["dark"], ax=-10, ay=-60,
                       font=dict(size=17, color=PAL["ink"]))
    fig.add_annotation(x=d["date"].iloc[len(d) // 2], y=2.35, xanchor="center", showarrow=False,
                       text="<b>Banxico target range 2-4%</b>", font=dict(size=15, color=PAL["ink"]))
    style(fig, "Inflation spiked, then came back inside the target range",
          "Annual change in the INPC. Blue = months above the 4% ceiling", height=470)
    fig.update_yaxes(ticksuffix="%", rangemode="tozero")
    fig.update_xaxes(range=[d["date"].iloc[0] - pd.Timedelta(days=20), d["date"].iloc[-1] + pd.Timedelta(days=75)])
    return fig


def year_bars(y: pd.DataFrame) -> go.Figure:
    colors = [PAL["accent"] if v >= 7 else PAL["sand"] for v in y["pct"]]
    labels = [f"{r.year}*" if r.partial else str(r.year) for r in y.itertuples()]
    fig = go.Figure(go.Bar(
        x=labels, y=y["pct"], marker=dict(color=colors, pattern_shape=["/" if p else "" for p in y["partial"]],
                                         pattern_fgcolor="white"),
        text=[f"{v:.1f}%" for v in y["pct"]], textposition="outside", textfont=dict(size=18, color=PAL["ink"]),
        hovertemplate="%{x}: <b>%{y:.2f}%</b><extra></extra>", cliponaxis=False))
    style(fig, "Two years did most of the damage", "December vs December. * = year in progress", height=420)
    fig.update_yaxes(visible=False, range=[0, max(y["pct"]) * 1.25])
    fig.update_xaxes(type="category", tickfont=dict(size=16))
    return fig


def waffle(power: float, start_lbl: str) -> go.Figure:
    """10x10 squares: how many of the 100 pesos of the start date are still worth something."""
    n = int(round(power))
    z = np.zeros((10, 10))
    for i in range(n):
        z[i // 10, i % 10] = 1
    fig = go.Figure(go.Heatmap(
        z=z, xgap=5, ygap=5, showscale=False, hoverinfo="skip",
        colorscale=[[0, PAL["accent"]], [0.5, PAL["accent"]], [0.5, "#D0D0D0"], [1, "#D0D0D0"]]))
    fig.add_annotation(x=4.5, y=4.5, showarrow=False, text=f"<b>${n}</b>", font=dict(size=64, color="white"),
                       bgcolor="rgba(35,31,26,0.55)", borderpad=10)
    style(fig, f"Your $100 of {start_lbl} now buys ${n}",
          f"<span style='color:{PAL['accent']}'><b>■ ${100 - n}</b> lost to higher prices</span>   "
          f"<span style='color:{GREY}'><b>■ ${n}</b> still buys the same</span>", height=470,
          margin=dict(l=10, r=10, t=105, b=10))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x")
    return fig


def monthly_heatmap(d: pd.DataFrame) -> go.Figure:
    h = d.assign(y=d["date"].dt.year, m=d["date"].dt.month)
    p = h.pivot(index="y", columns="m", values="var_m").reindex(columns=range(1, 13))
    fig = go.Figure(go.Heatmap(
        z=p.values, x=MONTHS, y=[str(i) for i in p.index], colorscale=BLUES, xgap=3, ygap=3,
        text=np.where(np.isnan(p.values), "", (np.round(p.values, 1) + 0.0).astype(str)), texttemplate="%{text}",
        textfont=dict(size=14),
        colorbar=dict(title="% m/m", thickness=14), zmin=-0.3, zmax=1.4,
        hovertemplate="%{y} %{x}: <b>%{z:.2f}%</b> vs previous month<extra></extra>"))
    style(fig, "Explore: which months push prices up the most?", "Monthly change in the INPC (%)", height=430)
    fig.update_yaxes(autorange="reversed")
    return fig


# ---------------------------------------------------------------- ACT 2
def housing_vs_cpi(d: pd.DataFrame, start_lbl: str) -> go.Figure:
    last = d.iloc[-1]
    gh, gc = last["housing100"] - 100, last["cpi100"] - 100
    fig = go.Figure()
    fig.add_hline(y=100, line_dash="dot", line_color=PAL["sand"])
    fig.add_trace(go.Scatter(x=d["date"], y=d["cpi100"], mode="lines", line=dict(color=PAL["ink"], width=5),
                             hovertemplate="%{x|%Y} Q%{customdata}: <b>%{y:.1f}</b><extra>Consumer prices</extra>",
                             customdata=d["date"].dt.quarter))
    fig.add_trace(go.Scatter(x=d["date"], y=d["housing100"], mode="lines", line=dict(color=PAL["accent"], width=5),
                             fill="tonexty", fillcolor="rgba(36,87,197,0.12)",
                             hovertemplate="%{x|%Y} Q%{customdata}: <b>%{y:.1f}</b><extra>Home prices</extra>",
                             customdata=d["date"].dt.quarter))
    for y, txt, col in [(last["housing100"], f"<b>Home prices<br>+{gh:.0f}%</b>", PAL["accent"]),
                        (last["cpi100"], f"<b>Consumer prices<br>+{gc:.0f}%</b>", PAL["ink"])]:
        fig.add_annotation(x=last["date"], y=y, text=txt, showarrow=False, xanchor="left", xshift=12,
                           font=dict(size=18, color=col), align="left")
    mid = d.iloc[int(len(d) * 0.8)]
    fig.add_annotation(x=mid["date"], y=(mid["housing100"] + mid["cpi100"]) / 2,
                       text=f"<b>The gap: {gh - gc:.0f} points</b>", showarrow=False,
                       font=dict(size=17, color=PAL["accent_dk"]), bgcolor="rgba(255,255,255,0.8)", borderpad=4)
    style(fig, "Home prices ran away from everything else you buy",
          f"National indices, {start_lbl} = 100 (quarterly averages, so both lines use the same calendar)",
          height=500, margin=dict(l=15, r=165, t=95, b=15))
    fig.update_xaxes(range=[d["date"].iloc[0], d["date"].iloc[-1] + pd.Timedelta(days=30)])
    return fig


def growth_bars(df: pd.DataFrame, label: str, ref: float, title: str, subtitle: str, highlight: str | None = None,
                height: int = 420, ref_label: str = "Consumer prices") -> go.Figure:
    d = df.sort_values("growth")
    colors = [PAL["ink"] if (highlight and v == highlight) else
              (PAL["accent"] if i == len(d) - 1 else PAL["sand"]) for i, v in enumerate(d[label])]
    fig = go.Figure(go.Bar(
        y=d[label], x=d["growth"], orientation="h", marker=dict(color=colors),
        text=[f"+{v:.0f}%" for v in d["growth"]], textposition="outside", textfont=dict(size=16),
        hovertemplate="<b>%{y}</b><br>Home prices: +%{x:.1f}%<extra></extra>", cliponaxis=False))
    fig.add_vline(x=ref, line_dash="dash", line_color=PAL["ink"], line_width=3)
    fig.add_annotation(x=ref, y=1.0, yref="paper", yanchor="bottom", xanchor="left", showarrow=False,
                       text=f"<b>{ref_label} +{ref:.0f}%</b>", font=dict(size=15, color=PAL["ink"]))
    style(fig, title, subtitle, height=height, margin=dict(l=30, r=70, t=100, b=20))
    fig.update_xaxes(visible=False, range=[0, d["growth"].max() * 1.18])
    fig.update_yaxes(showgrid=False, tickfont=dict(size=16))
    return fig


# ---------------------------------------------------------------- ACT 3 / 4 (maps)
MAP_X = (-119.5, -85.5)
MAP_Y = (float(mercator_y(14.2)), float(mercator_y(33.6)))
SHORT = {"Ciudad de México": "CDMX", "Baja California Sur": "BCS", "Baja California": "BC",
         "Quintana Roo": "Q. Roo", "Nuevo León": "N. León", "San Luis Potosí": "SLP", "Estado de México": "Edomex"}


def _map_axes(fig: go.Figure) -> None:
    fig.update_xaxes(visible=False, range=list(MAP_X), showgrid=False, constrain="domain")
    fig.update_yaxes(visible=False, range=list(MAP_Y), showgrid=False, scaleanchor="x", scaleratio=1,
                     constrain="domain")


def state_map(polys: dict, df: pd.DataFrame, value: str, title: str, subtitle: str, colorscale,
              fmt: str = "{:.0f}%", highlight: str | None = None, label_n: int = 3,
              zmin: float | None = None, zmax: float | None = None, height: int = 560,
              cbar_suffix: str = "%") -> go.Figure:
    """Choropleth of the 32 states drawn as plain polygons; labels the extremes, outlines the highlighted state."""
    zmin = df[value].min() if zmin is None else zmin
    zmax = df[value].max() if zmax is None else zmax
    span = max(zmax - zmin, 1e-9)
    vals = df.set_index("state")[value]
    norm = ((vals - zmin) / span).clip(0, 1)
    colors = dict(zip(norm.index, sample_colorscale(colorscale, list(norm.values))))
    fig = go.Figure()
    for state, p in polys.items():
        if state not in vals.index:
            continue
        fig.add_trace(go.Scatter(
            x=p["x"], y=p["y"], mode="lines", fill="toself", fillcolor=colors[state],
            line=dict(color="white", width=1.3), hoveron="fills", hoverinfo="text",
            text=f"<b>{state}</b><br>{fmt.format(vals[state])}", showlegend=False))
    # colour bar (invisible dummy markers carry it)
    fig.add_trace(go.Scatter(
        x=[MAP_X[0] - 50] * 2, y=[MAP_Y[0]] * 2, mode="markers", hoverinfo="skip",
        marker=dict(size=0.01, color=[zmin, zmax], cmin=zmin, cmax=zmax, colorscale=colorscale, showscale=True,
                    colorbar=dict(thickness=16, len=0.7, x=1.0, tickfont=dict(size=14), ticksuffix=cbar_suffix,
                                  outlinewidth=0))))
    if highlight and highlight in polys and highlight in vals.index:
        p = polys[highlight]
        fig.add_trace(go.Scatter(x=p["x"], y=p["y"], mode="lines", line=dict(color=PAL["ink"], width=4.5),
                                 hoverinfo="skip"))
    order = vals.sort_values(ascending=False)
    pick = list(order.index[:label_n]) + [order.index[-1]]
    if highlight and highlight in vals.index and highlight not in pick:
        pick.append(highlight)
    slots = {"east": [(-90.5, 32.3), (-90.5, 29.9), (-90.5, 27.5), (-90.5, 25.1), (-90.5, 22.9)],
             "west": [(-113.8, 21.6), (-113.8, 19.4), (-113.8, 17.2), (-113.8, 15.0)]}
    side = {s: ("east" if polys[s]["cx"] > -101 else "west") for s in pick}
    dots_x, dots_y = [], []
    for sd in ("east", "west"):
        names = sorted([s for s in pick if side[s] == sd], key=lambda s: -polys[s]["cy"])
        for s, (sx, slat) in zip(names, slots[sd]):
            sy = float(mercator_y(slat))
            tx, ty = polys[s]["cx"], polys[s]["cy"]
            dots_x.append(tx)
            dots_y.append(ty)
            is_hl = s == highlight
            fig.add_annotation(
                x=tx, y=ty, ax=sx, ay=sy, xref="x", yref="y", axref="x", ayref="y", showarrow=True, arrowhead=0,
                arrowwidth=2, arrowcolor=PAL["ink"], text=f"<b>{SHORT.get(s, s)}</b> {fmt.format(vals[s])}",
                font=dict(size=16, color="white" if is_hl else PAL["ink"]), bgcolor=PAL["ink"] if is_hl else "white",
                bordercolor=PAL["ink"], borderwidth=1.5, borderpad=5)
    fig.add_trace(go.Scatter(x=dots_x, y=dots_y, mode="markers", hoverinfo="skip",
                             marker=dict(size=9, color=PAL["ink"], line=dict(color="white", width=2))))
    style(fig, title, subtitle, height=height, margin=dict(l=0, r=0, t=105, b=0))
    _map_axes(fig)
    return fig


def city_map(polys: dict, rent: pd.DataFrame, selected: str, adjusted_factor: float) -> go.Figure:
    fig = go.Figure()
    for p in polys.values():
        fig.add_trace(go.Scatter(x=p["x"], y=p["y"], mode="lines", fill="toself", fillcolor="#EEEEEE",
                                 line=dict(color="white", width=1.2), hoverinfo="skip"))
    x, y = rent["lon"], mercator_y(rent["lat"])
    fig.add_trace(go.Scatter(
        x=x, y=y, mode="markers",
        marker=dict(size=np.sqrt(rent["rent_jul_2018"]) * 0.42, color=rent["rent_jul_2018"], colorscale=BLUES,
                    line=dict(color="white", width=1.5), opacity=0.92,
                    colorbar=dict(title="MXN", thickness=14, len=0.6, x=1.0, outlinewidth=0)),
        customdata=np.c_[rent["city"], rent["rent_jul_2018"], rent["rent_jul_2018"] * adjusted_factor],
        hovertemplate="<b>%{customdata[0]}</b><br>Rent Jul 2018: $%{customdata[1]:,.0f}<br>"
                      "Following inflation today: $%{customdata[2]:,.0f}<extra></extra>"))
    s = rent[rent["city"] == selected]
    if not s.empty:
        fig.add_trace(go.Scatter(
            x=s["lon"], y=mercator_y(s["lat"]), mode="markers+text", hoverinfo="skip",
            marker=dict(size=np.sqrt(s["rent_jul_2018"]) * 0.42 + 14, color="rgba(0,0,0,0)",
                        line=dict(color=PAL["ink"], width=4)),
            text=[f"<b>{selected}</b>"], textposition="top right", textfont=dict(size=17, color=PAL["ink"])))
    style(fig, "Average rent in 46 cities, July 2018", "Bubble size and colour = monthly rent (MXN)",
          height=540, margin=dict(l=0, r=0, t=95, b=0))
    _map_axes(fig)
    return fig


def dumbbell(df: pd.DataFrame, ref: float, highlight: str | None = None) -> go.Figure:
    """Every state's home-price growth against the consumer-price line."""
    d = df.sort_values("growth")
    xs, ys = [], []
    for r in d.itertuples():
        xs += [ref, r.growth, None]
        ys += [r.state, r.state, None]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=PAL["sand"], width=4), hoverinfo="skip"))
    sizes = [20 if s == highlight else 12 for s in d["state"]]
    colors = [PAL["ink"] if s == highlight else PAL["accent"] for s in d["state"]]
    fig.add_trace(go.Scatter(
        x=d["growth"], y=d["state"], mode="markers",
        marker=dict(size=sizes, color=colors, line=dict(color=[PAL["ink"] if s == highlight else "white" for s in d["state"]],
                                                       width=[3 if s == highlight else 1.5 for s in d["state"]])),
        hovertemplate="<b>%{y}</b><br>Home prices +%{x:.1f}%<extra></extra>"))
    fig.add_vline(x=ref, line_color=PAL["ink"], line_width=4)
    fig.add_annotation(x=ref, y=1.0, yref="paper", yanchor="bottom", showarrow=False, xanchor="center",
                       text=f"<b>Consumer prices +{ref:.0f}%</b>", font=dict(size=15, color=PAL["ink"]))
    style(fig, "No state stayed below inflation", "Home-price growth by state vs. the consumer-price line",
          height=720, margin=dict(l=30, r=30, t=110, b=20))
    fig.update_yaxes(showgrid=True, gridcolor="#EEEEEE", tickfont=dict(size=12), tickmode="array",
                     tickvals=list(d["state"]), ticktext=list(d["state"]))
    fig.update_xaxes(ticksuffix="%", showgrid=False)
    return fig


def state_year_heatmap(m: pd.DataFrame) -> go.Figure:
    m = m.loc[m.iloc[:, -1].sort_values(ascending=False).index]
    fig = go.Figure(go.Heatmap(
        z=m.values, x=[str(c) for c in m.columns], y=m.index, colorscale=BLUES, xgap=2, ygap=2, zmin=0, zmax=16,
        text=np.round(m.values, 0), texttemplate="%{text:.0f}", textfont=dict(size=12),
        colorbar=dict(title="% y/y", thickness=14),
        hovertemplate="<b>%{y}</b>, %{x}: %{z:.1f}% vs a year earlier<extra></extra>"))
    style(fig, "Explore: when did each state heat up?", "Home-price growth vs the same quarter a year earlier (%)",
          height=860, margin=dict(l=10, r=10, t=95, b=10))
    fig.update_yaxes(autorange="reversed", tickfont=dict(size=13))
    return fig


# ---------------------------------------------------------------- ACT 4
def informality_scatter(df: pd.DataFrame, xs, ys, r: float, highlight: str | None) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=PAL["muted"], dash="dash", width=2),
                             hoverinfo="skip"))
    colors = [PAL["ink"] if s == highlight else PAL["accent"] for s in df["state"]]
    fig.add_trace(go.Scatter(
        x=df["informality_pct"], y=df["spending_share_pct"], mode="markers",
        marker=dict(size=[24 if s == highlight else 15 for s in df["state"]], color=colors, opacity=0.92,
                    line=dict(color=[PAL["ink"] if s == highlight else "white" for s in df["state"]],
                              width=[3 if s == highlight else 1.5 for s in df["state"]])),
        customdata=np.c_[df["state"], df["household_income"]],
        hovertemplate="<b>%{customdata[0]}</b><br>Informal jobs: %{x:.1f}%<br>Spent: %{y:.1f}% of income<br>"
                      "Household income: $%{customdata[1]:,.0f}<extra></extra>"))
    lab = pd.concat([df.nlargest(1, "spending_share_pct"), df.nsmallest(1, "spending_share_pct"),
                     df[df["state"] == highlight]]).drop_duplicates("state")
    for r_ in lab.itertuples():
        fig.add_annotation(x=r_.informality_pct, y=r_.spending_share_pct, text=f"<b>{r_.state}</b>", showarrow=False,
                           xanchor="left", xshift=16, font=dict(size=15, color=PAL["ink"]),
                           bgcolor="rgba(255,255,255,0.85)", borderpad=3)
    fig.add_annotation(x=0.02, y=0.98, xref="paper", yref="paper", showarrow=False, xanchor="left", yanchor="top",
                       text=f"<b>r = {r:.2f}</b>  more informality, less room", font=dict(size=17, color=PAL["accent_dk"]),
                       bgcolor="rgba(255,255,255,0.85)", borderpad=5)
    style(fig, "Informal jobs, tighter budgets", "Each dot is a state", height=520)
    fig.update_xaxes(title="Informal employment (% of workers)", ticksuffix="%", showgrid=True, gridcolor="#EEEEEE")
    fig.update_yaxes(title="Monetary spending (% of household income)", ticksuffix="%")
    return fig


def deciles(d: pd.DataFrame) -> go.Figure:
    d = d.reset_index(drop=True)
    colors = [PAL["accent"]] + [PAL["sand"]] * (len(d) - 2) + [PAL["dark"]]
    fig = go.Figure(go.Bar(
        x=d["segment"], y=d["monthly_income"], marker=dict(color=colors),
        text=[f"${v:,.0f}" for v in d["monthly_income"]], textposition="outside", textfont=dict(size=14),
        hovertemplate="Decile %{x}: <b>$%{y:,.0f}</b> per month<extra></extra>", cliponaxis=False))
    ratio = d["monthly_income"].iloc[-1] / d["monthly_income"].iloc[0]
    fig.add_annotation(x=0.5, y=0.93, xref="paper", yref="paper", showarrow=False, xanchor="center",
                       text=f"<b>Top 10% earn {ratio:.0f}x the bottom 10%</b>", font=dict(size=22, color=PAL["accent_dk"]),
                       bgcolor="rgba(255,255,255,0.85)", borderpad=6)
    style(fig, "The same inflation lands on very different incomes", "Average monthly household income by decile (ENIGH 2024)",
          height=470)
    fig.update_yaxes(visible=False, range=[0, d["monthly_income"].max() * 1.15])
    fig.update_xaxes(title="Income decile (I = poorest, X = richest)", tickfont=dict(size=14))
    return fig


def segment_bars(d: pd.DataFrame, category: str, national: float) -> go.Figure:
    d = d.sort_values("monthly_income")
    fig = go.Figure(go.Bar(
        y=d["segment"], x=d["monthly_income"], orientation="h",
        marker=dict(color=[PAL["accent"] if v < national else PAL["dark"] for v in d["monthly_income"]]),
        text=[f"${v:,.0f}" for v in d["monthly_income"]], textposition="outside", textfont=dict(size=16),
        hovertemplate="<b>%{y}</b>: $%{x:,.0f}<extra></extra>", cliponaxis=False))
    fig.add_vline(x=national, line_dash="dash", line_color=PAL["ink"], line_width=2)
    fig.add_annotation(x=national, y=1.0, yref="paper", yanchor="bottom", showarrow=False, xanchor="left",
                       text=f"<b>National avg ${national:,.0f}</b>", font=dict(size=14))
    style(fig, f"Monthly income by {category.lower()}", "Blue = below the national average, grey = above",
          height=max(300, 90 + 62 * len(d)), margin=dict(l=10, r=70, t=100, b=10))
    fig.update_xaxes(visible=False, range=[0, d["monthly_income"].max() * 1.2])
    fig.update_yaxes(showgrid=False, tickfont=dict(size=16))
    return fig


# ---------------------------------------------------------------- ACT 5
def pocket_bars(amount: float, cpi_amount: float, house_amount: float, start_lbl: str) -> go.Figure:
    items = [("Your pesos, untouched", amount, PAL["sand"]),
             ("Following consumer prices", cpi_amount, PAL["ink"]),
             ("Following home prices", house_amount, PAL["accent"])]
    fig = go.Figure(go.Bar(
        y=[i[0] for i in items], x=[i[1] for i in items], orientation="h", marker=dict(color=[i[2] for i in items]),
        text=[f"${i[1]:,.0f}" for i in items], textposition="outside", textfont=dict(size=22), cliponaxis=False,
        hovertemplate="%{y}: <b>$%{x:,.0f}</b><extra></extra>"))
    style(fig, f"What ${amount:,.0f} from {start_lbl} would be today", "Three ways your money could have moved",
          height=330, margin=dict(l=10, r=110, t=95, b=10))
    fig.update_xaxes(visible=False, range=[0, max(i[1] for i in items) * 1.25])
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(size=17))
    return fig

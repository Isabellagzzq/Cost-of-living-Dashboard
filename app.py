"""
The Real Cost of Living in Mexico
An explanatory data story: consumer prices (INEGI INPC), home prices (SHF), incomes (ENOE/ENIGH/IMSS)
and 2018 rents (INEGI average prices). One page, no filters; the only input is the pay calculator in Part 5.

Run locally:   streamlit run app.py
Deploy:        push this folder to GitHub, then point Streamlit Community Cloud at app.py
"""
import pandas as pd
import streamlit as st

import analysis as A
import charts as C
from theme import PAL, act_header, action_card, inject_css, insight, kpi, nav

st.set_page_config(page_title="The Real Cost of Living in Mexico", layout="wide", initial_sidebar_state="collapsed")
inject_css()

BASE = "2020 Q1"          # the story starts here
HIGHLIGHT = "Nuevo León"  # state outlined in black (set to None for no highlight)


def show(fig, key: str) -> None:
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False}, key=key)


def label(ts: pd.Timestamp) -> str:
    return f"{A.MONTHS[ts.month - 1]} {ts.year}"


# ------------------------------------------------------------------ data
inpc = A.load_inpc()
cpi_q = A.load_cpi_quarterly()
shf = A.load_shf_series()
shf_states = A.load_shf_states()
income = A.load_income_states()
segments = A.load_income_segments()
rent = A.load_rent()
polys = A.load_geo_polygons()

nat = shf[shf["series"] == "National"].sort_values("date").reset_index(drop=True)
cq = cpi_q.set_index("period")["cpi"]
periods = [p for p in nat["period"] if p in cq.index]
LAST = periods[-1]

# ------------------------------------------------------------------ core numbers
sel = inpc[inpc["date"] >= A.period_start_month(BASE)].reset_index(drop=True)
first, last = sel.iloc[0], sel.iloc[-1]
acc = A.pct(first["cpi"], last["cpi"])
power = 100 * first["cpi"] / last["cpi"]
peak = sel.dropna(subset=["var_a"]).loc[lambda d: d["var_a"].idxmax()]

hq = A.housing_vs_cpi(nat, cpi_q, BASE)
gh = hq["housing100"].iloc[-1] - 100
gc = hq["cpi100"].iloc[-1] - 100
ratio = gh / gc
real = ((1 + gh / 100) / (1 + gc / 100) - 1) * 100
prev_year = f"{int(LAST[:4]) - 1}{LAST[4:]}"
yoy_h = A.pct(nat.set_index("period").loc[prev_year, "index"], nat.set_index("period").loc[LAST, "index"])
yoy_c = A.pct(cq[prev_year], cq[LAST])

sg = A.growth_table(shf_states, "state", BASE, LAST)
n_above = int((sg["growth"] > gc).sum())
inc = income.merge(sg[["state", "growth"]], on="state")

# ------------------------------------------------------------------ header
st.markdown('<div class="hero"><div class="kicker">A data story about prices, homes and paychecks</div>'
            '<h1>The Real Cost of Living in Mexico</h1></div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="bigidea"><span class="tag">BIG IDEA</span>Even though annual inflation is back to '
    f'<b>{last["var_a"]:.2f}%</b>, home prices have risen <b>{ratio:.1f}× as fast</b> as consumer prices since {BASE} '
    f'(<b>+{gh:.0f}%</b> vs <b>+{gc:.0f}%</b>), in {n_above} of 32 states, and the households with the least income '
    f'and the most informal work have the least room to absorb it.</div>', unsafe_allow_html=True)
nav([("act-1", "1 The headline"), ("act-2", "2 The big bill"), ("act-3", "3 Where it hit"),
     ("act-4", "4 Who can absorb it"), ("act-5", "5 Your pocket"), ("data", "Data and method")])

# ================================================================== PART 1
act_header(1, "Inflation cooled. Prices did not come back down.")
insight(f"Prices are <b>{acc:.1f}% higher</b> than in {label(first['date'])}. Annual inflation is now "
        f"<b>{last['var_a']:.2f}%</b>, but a lower rate only slows the climb. It does not undo it.")
k = st.columns(4)
k[0].markdown(kpi(f"Prices since {label(first['date'])}", f"+{acc:.1f}%", f"{label(first['date'])} → {label(last['date'])}",
                  PAL["accent"]), unsafe_allow_html=True)
k[1].markdown(kpi("What $100 buy today", f"${power:.0f}", f"the same $100 bought $100 in {label(first['date'])}"),
              unsafe_allow_html=True)
k[2].markdown(kpi(f"Inflation now ({label(last['date'])})", f"{last['var_a']:.2f}%",
                  "annual rate" + (", inside Banxico's 2-4% range" if 2 <= last["var_a"] <= 4 else ", outside the 2-4% range")),
              unsafe_allow_html=True)
k[3].markdown(kpi("Worst moment", f"{peak['var_a']:.1f}%", f"annual rate in {label(peak['date'])}"), unsafe_allow_html=True)
st.write("")
c1, c2 = st.columns([3, 2])
with c1:
    show(C.annual_inflation(sel), "a1_annual")
with c2:
    show(C.waffle(power, label(first["date"])), "a1_waffle")

# ================================================================== PART 2
act_header(2, "The biggest bill grew the fastest")
insight(f"Since {BASE}, home prices rose <b>{gh:.0f}%</b> and consumer prices <b>{gc:.0f}%</b>. "
        f"Even after removing inflation, a home costs <b>{real:.0f}% more</b> in real terms.")
k = st.columns(4)
k[0].markdown(kpi("Home prices", f"+{gh:.0f}%", f"{BASE} → {LAST} · SHF national index", PAL["accent"]), unsafe_allow_html=True)
k[1].markdown(kpi("Consumer prices", f"+{gc:.0f}%", f"{BASE} → {LAST} · INPC quarterly average"), unsafe_allow_html=True)
k[2].markdown(kpi("Real home-price growth", f"+{real:.0f}%", "home prices after removing inflation"), unsafe_allow_html=True)
k[3].markdown(kpi("Last 12 months", f"{yoy_h:.1f}% vs {yoy_c:.1f}%", f"home vs consumer prices, {LAST}", size="2.3rem"),
              unsafe_allow_html=True)
st.write("")
show(C.housing_vs_cpi(hq, BASE), "a2_line")
seg_g = A.growth_table(shf[shf["dimension"].isin(["Price tier", "Condition", "Housing type"])], "series", BASE, LAST)
top_seg = seg_g.iloc[0]
insight(f"<b>{top_seg['series']}</b> homes rose the most (<b>+{top_seg['growth']:.0f}%</b>): "
        f"the entry-level market is where the squeeze is tightest.")
show(C.growth_bars(seg_g, "series", gc, "Entry-level homes rose the most",
                   f"Home-price growth by type of home, {BASE} → {LAST}", height=440), "a2_seg")
st.caption("Home prices come from SHF's index (appraisal-based, nominal). They measure the price of buying a home, not rents.")

# ================================================================== PART 3
act_header(3, "No state escaped")
gc_end = gc
top, bot = sg.iloc[0], sg.iloc[-1]
insight(f"Home prices beat inflation in <b>{n_above} of 32 states</b>. Fastest: <b>{top['state']} +{top['growth']:.0f}%</b>. "
        f"Slowest: <b>{bot['state']} +{bot['growth']:.0f}%</b>, still above the consumer-price rise of {gc_end:.0f}%.")
c1, c2 = st.columns([3, 2])
with c1:
    show(C.state_map(polys, sg, "growth", "Home prices rose most on the coasts and the border",
                     f"Home-price growth since {BASE}, by state", C.BLUES, fmt="+{:.0f}%", highlight=HIGHLIGHT,
                     height=560), "a3_map")
    k = st.columns(3)
    k[0].markdown(kpi("Fastest", f"+{top['growth']:.0f}%", top["state"], PAL["accent"], size="2.4rem"), unsafe_allow_html=True)
    k[1].markdown(kpi("Slowest", f"+{bot['growth']:.0f}%", bot["state"], size="2.4rem"), unsafe_allow_html=True)
    if HIGHLIGHT:
        mine = sg.set_index("state").loc[HIGHLIGHT, "growth"]
        rank = int((sg["growth"] > mine).sum()) + 1
        k[2].markdown(kpi(HIGHLIGHT, f"+{mine:.0f}%", f"#{rank} of 32 · vs +{gc_end:.0f}% consumer prices", size="2.4rem"),
                      unsafe_allow_html=True)
with c2:
    show(C.dumbbell(sg, gc_end, HIGHLIGHT), "a3_dumb")

# ================================================================== PART 4
act_header(4, "The same price rise does not hurt everyone equally")
hi, lo = inc.loc[inc["spending_share_pct"].idxmax()], inc.loc[inc["spending_share_pct"].idxmin()]
insight(f"In <b>{lo['state']}</b> households spend <b>{lo['spending_share_pct']:.0f}%</b> of their income. In "
        f"<b>{hi['state']}</b> it is <b>{hi['spending_share_pct']:.0f}%</b>. The tighter the budget, the less room a price shock leaves.")
xs, ys, r = A.trend_line(inc["informality_pct"], inc["spending_share_pct"])
c1, c2 = st.columns(2)
with c1:
    show(C.state_map(polys, inc, "spending_share_pct", "Share of income spent, by state",
                     "Black outline = highlighted state", C.BLUES, fmt="{:.0f}%", highlight=HIGHLIGHT, height=520,
                     label_n=3), "a4_map")
with c2:
    show(C.informality_scatter(inc, xs, ys, r, HIGHLIGHT), "a4_scatter")
show(C.deciles(segments[segments["category"] == "Household income decile"]), "a4_dec")
st.caption("Income figures are a single snapshot (ENOE 2Q 2026, ENIGH 2024, IMSS Sep 2026). They show how much "
           "room each state has today, not how incomes changed since 2020.")

# ================================================================== PART 5
act_header(5, "What this means for your pocket")
dates = list(inpc["date"].iloc[:-1])
left, right = st.columns([2, 3])
with left:
    st.markdown("#### Did your pay keep up?")
    start_d = st.selectbox("Since", dates, index=dates.index(first["date"]), format_func=label, key="pk_start")
    then = st.number_input("Monthly pay then (MXN)", min_value=1000, value=10000, step=500, key="pk_then")
    now = st.number_input("Monthly pay now (MXN)", min_value=1000, value=11500, step=500, key="pk_now")
c0, c1_ = float(inpc.loc[inpc["date"] == start_d, "cpi"].iloc[0]), float(last["cpi"])
pq = f"{start_d.year} Q{start_d.quarter}"
h0 = float(nat.set_index("period").loc[pq, "index"])
h1 = float(nat.set_index("period").loc[LAST, "index"])
need = then * c1_ / c0
real_chg = ((now / then) / (c1_ / c0) - 1) * 100
with right:
    k = st.columns(2)
    k[0].markdown(kpi("Pay needed to keep your buying power", A.money(need),
                      f"what {A.money(then)} of {label(start_d)} equals now"), unsafe_allow_html=True)
    k[1].markdown(kpi("Your pay vs inflation", f"{real_chg:+.1f}%",
                      "you are ahead of prices" if real_chg >= 0 else "you lost buying power",
                      PAL["ink"] if real_chg >= 0 else PAL["accent"]), unsafe_allow_html=True)
    st.write("")
    show(C.pocket_bars(then, need, then * h1 / h0, label(start_d)), "a5_bars")
st.caption("'Following home prices' applies the SHF national index from the quarter you picked: what you would "
           "need if your costs tracked housing instead of the average basket.")

factor = float(last["cpi"]) / 100.0
show(C.city_map(polys, rent, "", factor), "a5_map")
st.caption("Average rent in July 2018 (INEGI). Hover a city to see what that rent would be today if it followed inflation "
           f"(x{factor:.2f}). A floor, not a forecast; some cities rest on very few quotes.")

st.write("")
a = st.columns(3)
a[0].markdown(action_card("1", "Compare against the total, not the headline",
                          f"A {last['var_a']:.1f}% annual rate sounds small. Over {BASE[:4]}-{LAST[:4]} prices added up to "
                          f"+{gc:.0f}%."), unsafe_allow_html=True)
a[1].markdown(action_card("2", "Check your state's housing number",
                          f"Home prices beat inflation in {n_above} of 32 states. Before renting or buying, look at your "
                          f"state's growth and not the national average."), unsafe_allow_html=True)
a[2].markdown(action_card("3", "Protect the thin margin",
                          f"Households spend from {lo['spending_share_pct']:.0f}% to {hi['spending_share_pct']:.0f}% of their "
                          f"income depending on the state. Where the margin is thinner, a price shock bites sooner."),
              unsafe_allow_html=True)

# ================================================================== DATA & METHOD
act_header(0, "Data and method", anchor="data")
st.markdown(
    """
| Dataset | What it is | Coverage | Used for |
|---|---|---|---|
| **INPC general** (INEGI) | National consumer price index, base 2nd half of Jul 2018 = 100 | Jan 2019 – Oct 2026, monthly | Parts 1, 2, 5 |
| **SHF house price index** | Appraisal-based home price index: national, by type, price tier, metro areas, 32 states | 2005 Q1 – 2026 Q3, quarterly | Parts 2, 3 |
| **Income workbook** | Informality, household income and spending by state, plus national segments and deciles (ENOE 2Q 2026, ENIGH 2024, IMSS Sep 2026) | One snapshot | Part 4 |
| **INEGI average prices (DOF)** | Average prices of housing-related items in 46 cities | May-Jul 2018 only | Part 5 (rent map) |
    """)
st.markdown(
    f"""
**How the numbers are built.** Cumulative inflation is last index / first index − 1. Home vs consumer prices use *quarterly
averages* of the monthly INPC so both series cover the same calendar, which is why Part 1 (monthly, to {label(last['date'])})
and Part 2 (quarterly, to {LAST}) differ by a point or two. Real home-price growth is (1 + home growth) / (1 + consumer-price
growth) − 1. Share of income spent is monthly household monetary spending / monthly household current income.

**Limits.**
- SHF measures **home purchase prices**, not rents, and values come from mortgage appraisals.
- Income data are a **single snapshot with mixed vintages**: they cannot say whether pay kept up with prices since 2020, only how much room each state has today.
- The INPC series in the repo was transcribed from a table that reproduces INEGI's series (see `data/raw/README_datos_original.md`); refresh it with `descargar_inegi.py`.
- The 2018 rent file covers three months and some cities have very few quotes (for example Puebla).
    """)
files = {"INPC monthly": "inpc_general_mensual.csv", "SHF national, types and metros": "shf_series.csv",
         "SHF by state": "shf_states.csv", "Income by state": "income_states.csv",
         "Income by segment": "income_segments.csv", "Rent 2018 by city": "rent_2018_cities.csv"}
cols = st.columns(3)
for i, (name, fn) in enumerate(files.items()):
    cols[i % 3].download_button(name, (A.DATA / fn).read_bytes(), fn, "text/csv", key=f"dl_{fn}")

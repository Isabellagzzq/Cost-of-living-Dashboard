"""Visual identity: as plain as possible. White page, black text, greys and ONE accent colour.

Colour rules: accent (blue) = the problem (home prices, burden), dark grey = reference / consumer prices,
light grey = everything else, black = highlighted state. No other hues, no gradients, no shadows.
"""
import streamlit as st

PAL = {
    "bg": "#FFFFFF",
    "accent": "#2457C5",     # the one colour: the problem
    "accent_dk": "#17397F",
    "ink": "#111111",        # text, highlighted state
    "dark": "#4A4A4A",       # reference lines, consumer prices
    "muted": "#707070",
    "sand": "#C4C4C4",       # neutral "everything else"
    "sand_lt": "#F3F3F3",
}

BLUES = [[0, "#EEF2FA"], [0.5, "#8FA8DB"], [1, "#1B3F8F"]]   # single-hue scale
GREYS = [[0, "#F2F2F2"], [1, "#2B2B2B"]]

FONT = "Inter, 'Segoe UI', Helvetica, Arial, sans-serif"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
html, body, [class*="css"], .stApp {{ font-family: {FONT}; color: {PAL['ink']}; }}
.stApp {{ background: {PAL['bg']}; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {{ display: none; }}
.stAppDeployButton, [data-testid="stToolbar"] {{ display: none !important; }}
.block-container {{ max-width: 1300px; padding-top: 2rem; padding-bottom: 4rem; }}
html {{ scroll-behavior: smooth; }}

.hero .kicker {{ text-transform: uppercase; letter-spacing: 2px; font-weight: 600; font-size: 0.85rem; color: {PAL['muted']}; }}
.hero h1 {{ font-weight: 800; font-size: 3.2rem; line-height: 1.05; margin: 4px 0 0 0; padding: 0; letter-spacing: -1.2px; }}
.bigidea {{ font-size: 1.5rem; line-height: 1.45; max-width: 1100px; margin: 18px 0 14px 0; }}
.bigidea .tag {{ display:block; color:{PAL['muted']}; font-weight:600; font-size:.8rem; letter-spacing:2px; margin-bottom:4px; }}
.bigidea b {{ color: {PAL['accent']}; }}

.nav {{ display:flex; flex-wrap:wrap; gap: 8px 26px; margin: 0; }}
.nav a {{ color:{PAL['ink']} !important; text-decoration:none !important; font-weight:600; font-size:.95rem; }}
.nav a:hover {{ text-decoration: underline !important; }}

.act {{ margin: 4rem 0 1rem 0; padding-top: 12px; border-top: 1px solid {PAL['ink']}; scroll-margin-top: 20px; }}
.act .meta {{ text-transform: uppercase; letter-spacing: 2px; font-weight: 600; font-size: .8rem; color: {PAL['muted']}; }}
.act .ttl {{ font-weight: 800; font-size: 2.1rem; line-height: 1.12; letter-spacing: -0.6px; margin-top: 4px; }}

.kpi {{ border-top: 1px solid {PAL['sand']}; padding: 10px 4px 6px 0; height:100%; min-height:130px; }}
.kpi .lbl {{ text-transform:uppercase; font-size:.78rem; letter-spacing:1px; font-weight:600; color:{PAL['muted']}; }}
.kpi .val {{ font-size:var(--s, 3rem); font-weight:800; line-height:1.1; color:var(--c); letter-spacing:-1px; margin-top:4px; }}
.kpi .sub {{ font-size:1rem; color:{PAL['muted']}; margin-top:2px; }}

.insight {{ font-size:1.3rem; line-height:1.45; margin:6px 0 18px 0; max-width:1100px; }}
.insight b {{ color:{PAL['accent']}; font-weight:800; }}

.action {{ border-top: 1px solid {PAL['ink']}; padding: 12px 6px 6px 0; height:100%; min-height:150px; }}
.action .n {{ font-size:1.6rem; font-weight:800; color:{PAL['accent']}; line-height:1; }}
.action .t {{ font-weight:800; font-size:1.2rem; margin:6px 0 6px 0; }}
.action .d {{ font-size:1.05rem; }}

div[data-testid="stPlotlyChart"] {{ background: transparent; padding:0; overflow:hidden; }}
[data-testid="stNumberInput"] label p, [data-testid="stSelectbox"] label p {{ font-size: 1.05rem !important; font-weight: 600; }}
.stDownloadButton button {{ border-radius: 4px; font-weight: 600; }}
h4, h3 {{ letter-spacing: -0.4px; font-weight: 800 !important; }}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def kpi(label: str, value: str, sub: str = "", color: str = PAL["ink"], size: str = "3rem") -> str:
    return (f'<div class="kpi" style="--c:{color};--s:{size}"><div class="lbl">{label}</div>'
            f'<div class="val">{value}</div><div class="sub">{sub}</div></div>')


def insight(html: str) -> None:
    st.markdown(f'<div class="insight">{html}</div>', unsafe_allow_html=True)


def nav(items: list[tuple[str, str]]) -> None:
    links = "".join(f'<a href="#{a}" target="_self">{t}</a>' for a, t in items)
    st.markdown(f'<div class="nav">{links}</div>', unsafe_allow_html=True)


def act_header(num: int, title: str, anchor: str | None = None) -> None:
    meta = f"Part {num}" if num else "Reference"
    st.markdown(
        f'<div class="act" id="{anchor or f"act-{num}"}"><div class="meta">{meta}</div>'
        f'<div class="ttl">{title}</div></div>', unsafe_allow_html=True)


def action_card(n: str, title: str, text: str) -> str:
    return (f'<div class="action"><div class="n">{n}</div><div class="t">{title}</div><div class="d">{text}</div></div>')

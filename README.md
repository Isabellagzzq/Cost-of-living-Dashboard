# The Real Cost of Living in Mexico

An explanatory data story (Streamlit + Plotly) about consumer prices, home prices and household budgets in Mexico.

**Big idea:** even though annual inflation is back to 3.75%, home prices have risen almost twice as fast as consumer prices since 2020 Q1 (+70% vs +36%), in all 32 states, and the households with the least income and the most informal work have the least room to absorb it.

## Story in five acts (7-8 min)
| Act | Message | Main visuals |
|---|---|---|
| 1 Headline | Inflation cooled, prices did not come back down | KPI cards, annual-inflation line with target band, 100-peso waffle, year bars, monthly heatmap |
| 2 The big bill | Home prices outran consumer prices | Gap line chart, ranked bars by home type and metro area |
| 3 Where it hit | No state stayed below inflation | State map with call-outs, dumbbell chart, time slider, state x year heatmap |
| 4 Who can absorb it | Same shock, different room to absorb it | Switchable state map, informality scatter, income deciles, segment explorer |
| 5 Your pocket | What it means for you | Pay-vs-inflation calculator, 2018 rent map by city, three actions |

The page has no filters. The story start (`BASE`) and the outlined state (`HIGHLIGHT`) are constants at the top of `app.py`; the only input is the pay calculator in Part 5.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Create a GitHub repo and push this whole folder (keep `data/` and `.streamlit/`).
2. Go to <https://share.streamlit.io>, click **New app**, pick the repo and branch, and set **Main file path** to `app.py`.
3. Click **Deploy**. No secrets or environment variables are needed.

## Project layout
```
app.py              page layout and the five acts
charts.py           every Plotly figure (one function per chart)
analysis.py         data loading and calculations
theme.py            plain palette (white, black, greys, one blue accent), CSS
prepare_data.py     cleans data/raw/* into the CSVs the app reads
descargar_inegi.py  optional: refresh the INPC series from INEGI's API (needs INEGI_TOKEN)
data/               clean CSVs + mexico_states.geojson
data/raw/           original files as received
```

## Data
| File | Source | Coverage |
|---|---|---|
| `inpc_general_mensual.csv` | INEGI, INPC general (base 2nd half Jul 2018 = 100) | 2019-01 to 2026-10, monthly |
| `shf_*.csv` | SHF house price index | 2005 Q1 to 2026 Q3, quarterly |
| `income_*.csv` | Income workbook (ENOE 2Q 2026, ENIGH 2024, IMSS Sep 2026) | single snapshot |
| `rent_2018_cities.csv` | INEGI average prices published in the DOF | Jul 2018, 46 cities |

Rebuild the clean CSVs after replacing a raw file: `python prepare_data.py`.

### Limits
SHF measures home purchase prices (not rents). The income data are a snapshot with mixed vintages, so they show room to absorb price rises today, not how incomes changed since 2020. The 2018 rent file only covers May-Jul 2018. See the *Data & method* tab for details.

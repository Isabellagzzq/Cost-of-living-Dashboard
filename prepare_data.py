"""
prepare_data.py
Cleans the raw files in data/raw/ and writes the small, tidy CSVs the dashboard reads from data/.

Run once (or whenever a raw file is refreshed):
    python prepare_data.py

Raw inputs
    data/raw/Indice_SHF_datos_abiertos_3_trim_2026.xlsx   SHF house price index (quarterly, 2005-2026 Q3)
    data/raw/base_datos_ingresos_mensuales_mexico.xlsx    Income by state + by segment/decile
    data/raw/INP_PP.CSV                                   INEGI average prices published in the DOF (May-Jul 2018)
    data/inpc_general_mensual.csv                         INPC general index (already tidy, used as is)
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data"

# --------------------------------------------------------------------------
# 1. SHF house price index
# --------------------------------------------------------------------------
SERIES_EN = {
    "Nacional": ("National", "National"),
    "Nueva": ("New homes", "Condition"),
    "Usada": ("Used homes", "Condition"),
    "Casa sola": ("Single-family house", "Housing type"),
    "Casa en condominio - depto.": ("Condo / apartment", "Housing type"),
    "Económica - Social": ("Affordable (economy & social)", "Price tier"),
    "Media - Residencial": ("Mid-range & residential", "Price tier"),
    "ZM Valle México": ("Mexico City metro", "Metro area"),
    "ZM Guadalajara": ("Guadalajara metro", "Metro area"),
    "ZM Monterrey": ("Monterrey metro", "Metro area"),
    "ZM PueblaTlax": ("Puebla-Tlaxcala metro", "Metro area"),
    "ZM Toluca": ("Toluca metro", "Metro area"),
    "ZM Tijuana": ("Tijuana metro", "Metro area"),
    "ZM León": ("León metro", "Metro area"),
    "ZM Querétaro": ("Querétaro metro", "Metro area"),
}


def prep_shf() -> None:
    raw = pd.read_excel(RAW / "Indice_SHF_datos_abiertos_3_trim_2026.xlsx")
    raw["Municipio"] = raw["Municipio"].str.strip()
    raw["period"] = raw["Año"].astype(str) + " Q" + raw["Trimestre"].astype(str)
    raw["date"] = pd.to_datetime(
        dict(year=raw["Año"], month=(raw["Trimestre"] - 1) * 3 + 1, day=1)
    )
    base = raw.rename(columns={"Año": "year", "Trimestre": "quarter", "Indice": "index"})

    # national, condition, type, tier and metro areas
    s = base[base["Global"].notna()].copy()
    s["series"] = s["Global"].map(lambda k: SERIES_EN[k][0])
    s["dimension"] = s["Global"].map(lambda k: SERIES_EN[k][1])
    s[["dimension", "series", "year", "quarter", "period", "date", "index"]].to_csv(
        OUT / "shf_series.csv", index=False
    )

    # states
    e = base[base["Estado"].notna() & base["Municipio"].isna()].rename(columns={"Estado": "state"})
    e[["state", "year", "quarter", "period", "date", "index"]].to_csv(OUT / "shf_states.csv", index=False)

    # municipalities
    m = base[base["Municipio"].notna()].rename(columns={"Estado": "state", "Municipio": "municipality"})
    m[["state", "municipality", "year", "quarter", "period", "date", "index"]].to_csv(
        OUT / "shf_municipalities.csv", index=False
    )
    print(f"SHF: {s['series'].nunique()} series, {e['state'].nunique()} states, "
          f"{m['municipality'].nunique()} municipalities, last period {base['period'].iloc[-1]}")


# --------------------------------------------------------------------------
# 2. Income workbook
# --------------------------------------------------------------------------
STATE_BY_KEY = {
    1: "Aguascalientes", 2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
    6: "Colima", 7: "Chiapas", 8: "Chihuahua", 9: "Ciudad de México", 10: "Durango", 11: "Guanajuato",
    12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "México", 16: "Michoacán", 17: "Morelos",
    18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla", 22: "Querétaro", 23: "Quintana Roo",
    24: "San Luis Potosí", 25: "Sinaloa", 26: "Sonora", 27: "Tabasco", 28: "Tamaulipas", 29: "Tlaxcala",
    30: "Veracruz", 31: "Yucatán", 32: "Zacatecas",
}

CATEGORY_EN = {
    "Nivel Nacional": "National", "Sexo": "Sex", "Formalidad": "Formality",
    "Posición Ocupacional": "Job position", "Escolaridad": "Education", "Sector Económico": "Sector",
    "Grupo de Edad": "Age group", "Ámbito": "Setting", "Decil de Hogar (ENIGH)": "Household income decile",
}
SEGMENT_EN = {
    "Promedio Nacional (Ocupados ENOE 2T 2026)": "National average (employed)",
    "Mediana Nacional (Ocupados ENOE 2T 2026)": "National median (employed)",
    "Promedio Nacional Hogar (ENIGH 2024)": "National household average",
    "Salario Formal IMSS Nacional (Sep 2026, eq. 30.4 días)": "Formal wage (IMSS, monthly equivalent)",
    "Hombres (Ocupados ENOE 2T 2026)": "Men", "Mujeres (Ocupadas ENOE 2T 2026)": "Women",
    "Trabajador Formal (ENOE 2T 2026)": "Formal worker", "Trabajador Informal (ENOE 2T 2026)": "Informal worker",
    "Empleadores / Patrones": "Employers", "Trabajadores Subordinados y Remunerados": "Employees",
    "Trabajadores por Cuenta Propia": "Self-employed",
    "Primaria incompleta": "Incomplete primary", "Primaria completa": "Primary",
    "Secundaria completa": "Lower secondary", "Media superior y superior": "Upper secondary & college",
    "Servicios": "Services", "Construcción": "Construction", "Manufactura": "Manufacturing",
    "Comercio": "Trade", "Agropecuario": "Agriculture",
    "15 a 24 años": "Age 15-24", "35 a 44 años": "Age 35-44", "65 años y más": "Age 65+",
    "Localidades Urbanas": "Urban", "Localidades Rurales": "Rural",
    "Decil I (10% más bajo)": "I (lowest 10%)", "Decil II": "II", "Decil III": "III", "Decil IV": "IV",
    "Decil V": "V", "Decil VI": "VI", "Decil VII": "VII", "Decil VIII": "VIII", "Decil IX": "IX",
    "Decil X (10% más alto)": "X (highest 10%)",
}


def prep_income() -> None:
    f = RAW / "base_datos_ingresos_mensuales_mexico.xlsx"
    st = pd.read_excel(f, sheet_name="Por_Entidad_Federativa")
    st["state"] = st["Clave_INEGI"].astype(int).map(STATE_BY_KEY)
    assert st["state"].notna().all()
    st = st.rename(columns={
        "Ingreso_Laboral_Mensual_Promedio_MXN": "labor_income_avg",
        "Ingreso_Laboral_Mediana_Mensual_MXN": "labor_income_median",
        "Ingreso_Por_Hora_MXN": "income_per_hour",
        "Tasa_Informalidad_Pct": "informality_pct",
        "Salario_Formal_IMSS_Diario_MXN": "imss_wage_daily",
        "Salario_Formal_IMSS_Mensual_Eq_MXN": "imss_wage_monthly",
        "Ingreso_Corriente_Mensual_Hogar_MXN": "household_income",
        "Gasto_Monetario_Mensual_Hogar_MXN": "household_spending",
    })
    st["spending_share_pct"] = st["household_spending"] / st["household_income"] * 100
    st["key"] = st["Clave_INEGI"].astype(int)
    cols = ["key", "state", "labor_income_avg", "labor_income_median", "income_per_hour", "informality_pct",
            "imss_wage_daily", "imss_wage_monthly", "household_income", "household_spending",
            "spending_share_pct"]
    st[cols].to_csv(OUT / "income_states.csv", index=False)

    sg = pd.read_excel(f, sheet_name="Por_Segmentos_y_Deciles")
    sg["category"] = sg["Categoria"].map(CATEGORY_EN)
    sg["segment"] = sg["Segmento"].map(SEGMENT_EN)
    assert sg["category"].notna().all() and sg["segment"].notna().all()
    sg["source"] = sg["Fuente"]
    sg = sg.rename(columns={"Ingreso_Mensual_Promedio_MXN": "monthly_income"})
    sg[["category", "segment", "monthly_income", "source"]].to_csv(OUT / "income_segments.csv", index=False)
    print(f"Income: {len(st)} states, {len(sg)} segments")


# --------------------------------------------------------------------------
# 3. 2018 average rents by city (INEGI / DOF average prices)
# --------------------------------------------------------------------------
# lat, lon of each city (public geography, used only to place the dots on the map)
CITY_COORDS = {
    "Acapulco, Gro.": ("Acapulco", 16.8531, -99.8237),
    "Aguascalientes, Ags.": ("Aguascalientes", 21.8853, -102.2916),
    "Campeche, Camp.": ("Campeche", 19.8454, -90.5237),
    "Cd. Acuña, Coah.": ("Ciudad Acuña", 29.3232, -100.9522),
    "Cd. Juárez, Chih.": ("Ciudad Juárez", 31.6904, -106.4245),
    "Chetumal, Q. Roo.": ("Chetumal", 18.5001, -88.2961),
    "Chihuahua, Chih.": ("Chihuahua", 28.6353, -106.0889),
    "Colima, Col.": ("Colima", 19.2433, -103.7250),
    "Cortazar, Gto.": ("Cortazar", 20.4833, -100.9667),
    "Cuernavaca, Mor.": ("Cuernavaca", 18.9242, -99.2216),
    "Culiacán, Sin.": ("Culiacán", 24.8091, -107.3940),
    "Córdoba, Ver.": ("Córdoba", 18.8842, -96.9266),
    "Durango, Dgo.": ("Durango", 24.0277, -104.6532),
    "Fresnillo, Zac.": ("Fresnillo", 23.1737, -102.8714),
    "Guadalajara, Jal.": ("Guadalajara", 20.6597, -103.3496),
    "Hermosillo, Son.": ("Hermosillo", 29.0729, -110.9559),
    "Huatabampo, Son.": ("Huatabampo", 26.8333, -109.6333),
    "Iguala, Gro.": ("Iguala", 18.3459, -99.5381),
    "Jacona, Mich.": ("Jacona", 19.9500, -102.2833),
    "Jiménez, Chih.": ("Jiménez", 27.1333, -104.9167),
    "La Paz, B.C.S.": ("La Paz", 24.1426, -110.3128),
    "León, Gto.": ("León", 21.1250, -101.6860),
    "Matamoros, Tamps.": ("Matamoros", 25.8690, -97.5027),
    "Mexicali, B.C.": ("Mexicali", 32.6245, -115.4523),
    "Monclova, Coah.": ("Monclova", 26.9069, -101.4217),
    "Monterrey, N.L.": ("Monterrey", 25.6866, -100.3161),
    "Morelia, Mich.": ("Morelia", 19.7060, -101.1950),
    "Mérida, Yuc.": ("Mérida", 20.9674, -89.5926),
    "Oaxaca, Oax.": ("Oaxaca", 17.0732, -96.7266),
    "Puebla, Pue.": ("Puebla", 19.0414, -98.2063),
    "Querétaro, Qro.": ("Querétaro", 20.5888, -100.3899),
    "San Andrés Tuxtla, Ver.": ("San Andrés Tuxtla", 18.4472, -95.2128),
    "San Luis Potosí, S.L.P.": ("San Luis Potosí", 22.1565, -100.9855),
    "Tampico, Tamps.": ("Tampico", 22.2331, -97.8610),
    "Tapachula, Chis.": ("Tapachula", 14.9042, -92.2600),
    "Tehuantepec, Oax.": ("Tehuantepec", 16.3239, -95.2418),
    "Tepatitlán, Jal.": ("Tepatitlán", 20.8167, -102.7667),
    "Tepic, Nay.": ("Tepic", 21.5058, -104.8946),
    "Tijuana, B.C.": ("Tijuana", 32.5149, -117.0382),
    "Tlaxcala, Tlax.": ("Tlaxcala", 19.3139, -98.2404),
    "Toluca, Edo. de Méx.": ("Toluca", 19.2826, -99.6557),
    "Torreón, Coah.": ("Torreón", 25.5428, -103.4068),
    "Tulancingo, Hgo.": ("Tulancingo", 20.0833, -98.3667),
    "Veracruz, Ver.": ("Veracruz", 19.1738, -96.1342),
    "Villahermosa, Tab.": ("Villahermosa", 17.9892, -92.9475),
    "Área Met. de la Cd. de México": ("Mexico City (metro)", 19.4326, -99.1332),
}


def prep_rent() -> None:
    df = pd.read_csv(RAW / "INP_PP.CSV", encoding="latin-1", skiprows=5, dtype=str)
    df.columns = [c.strip() for c in df.columns]
    df["Nombre ciudad"] = df["Nombre ciudad"].str.strip()
    df["Genérico"] = df["Genérico"].str.strip()
    df["price"] = df["Precio promedio"].astype(float)
    r = df[(df["Genérico"] == "Renta de vivienda") & (df["Mes"] == "07")]
    # the DOF file repeats the same sample average on several rows ("Consecutivo"): collapse to one value per city
    g = r.groupby("Nombre ciudad").agg(rent_jul_2018=("price", "mean"), rows=("price", "size"),
                                       distinct_values=("price", "nunique")).reset_index()
    assert (g["distinct_values"] == 1).all(), "rent should be a single value per city"
    g["city"] = g["Nombre ciudad"].map(lambda k: CITY_COORDS[k][0])
    g["lat"] = g["Nombre ciudad"].map(lambda k: CITY_COORDS[k][1])
    g["lon"] = g["Nombre ciudad"].map(lambda k: CITY_COORDS[k][2])
    g = g.rename(columns={"rows": "sample_rows"})
    g[["city", "rent_jul_2018", "sample_rows", "lat", "lon"]].sort_values("rent_jul_2018", ascending=False).to_csv(
        OUT / "rent_2018_cities.csv", index=False
    )
    print(f"Rent 2018: {len(g)} cities, Jul-2018 mean {g['rent_jul_2018'].mean():.0f} MXN")


if __name__ == "__main__":
    prep_shf()
    prep_income()
    prep_rent()

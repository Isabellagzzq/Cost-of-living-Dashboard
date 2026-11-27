"""
Descarga el INPC (general y por categoría) desde la API de Indicadores de INEGI
y lo guarda en data/.

Uso:
    export INEGI_TOKEN="tu_token"          # token gratuito de la API de Indicadores
    python descargar_inegi.py

Las claves de las series se configuran en series_inegi.json.
"""
import json
import os
import sys
from pathlib import Path

import pandas as pd
import requests

BASE = "https://www.inegi.org.mx/app/api/indicadores/desarrolladores/jsonxml/INDICATOR"
AQUI = Path(__file__).parent
DATA = AQUI / "data"
DATA.mkdir(exist_ok=True)
DESDE = "2019-01"  # 2019 solo sirve de base para calcular variaciones de 2020


def descarga_serie(clave: str, token: str) -> pd.DataFrame:
    # 0700 = nacional; "false" = historia completa; BIE = Banco de Información Económica
    url = f"{BASE}/{clave}/es/0700/false/BIE/2.0/{token}?type=json"
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    obs = r.json()["Series"][0]["OBSERVATIONS"]
    df = pd.DataFrame(
        {
            "fecha": [pd.to_datetime(o["TIME_PERIOD"].replace("/", "-") + "-01") for o in obs],
            "indice": [float(o["OBS_VALUE"]) for o in obs],
        }
    )
    df = df[(df["fecha"] >= pd.Timestamp(DESDE + "-01"))].sort_values("fecha")
    return df


def main() -> None:
    token = os.environ.get("INEGI_TOKEN")
    if not token:
        sys.exit("Define la variable de entorno INEGI_TOKEN con tu token de la API de INEGI.")
    cfg = json.loads((AQUI / "series_inegi.json").read_text(encoding="utf-8"))

    if cfg.get("general"):
        g = descarga_serie(cfg["general"], token)
        g.to_csv(DATA / "inpc_general_mensual.csv", index=False)
        print(f"INPC general: {len(g)} meses ({g.fecha.min():%Y-%m} a {g.fecha.max():%Y-%m})")

    filas = []
    for nombre, clave in cfg.get("categorias", {}).items():
        if not clave:
            print(f"  - {nombre}: sin clave, se omite")
            continue
        d = descarga_serie(clave, token)
        d["categoria"] = nombre
        filas.append(d)
        print(f"  - {nombre}: {len(d)} meses")
    if filas:
        pd.concat(filas)[["fecha", "categoria", "indice"]].to_csv(
            DATA / "inpc_categorias_mensual.csv", index=False
        )
        print("Guardado data/inpc_categorias_mensual.csv")
    else:
        print("No se descargaron categorías: completa las claves en series_inegi.json")


if __name__ == "__main__":
    main()

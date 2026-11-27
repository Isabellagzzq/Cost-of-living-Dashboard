# Datos

- `inpc_general_mensual.csv` — INPC general mensual, base 2a quincena julio 2018 = 100, 2019-01 a 2026-10.
  Los datos de 2019 son solo la base para calcular variaciones de 2020. Valores transcritos de una tabla
  que reproduce la serie de INEGI y verificados contra las variaciones publicadas por INEGI
  (oct-2026: +0.65% mensual, 3.75% anual; sep-2026: 3.45%; oct-2025: 3.57%). Para refrescarlos directamente
  desde INEGI, corre `python descargar_inegi.py`.
- `inpc_categorias_mensual.csv` — (opcional) columnas `fecha, categoria, indice`. Se genera con
  `descargar_inegi.py` una vez completadas las claves en `series_inegi.json`.

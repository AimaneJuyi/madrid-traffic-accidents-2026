"""Builds accidents.duckdb from traffic_accidents_working.csv (offline step, run once)."""
import duckdb
import numpy as np
import pandas as pd


def main(csv="traffic_accidents_working.csv", db="accidents.duckdb"):
    df = pd.read_csv(csv, sep=";", encoding="utf-8-sig")

    # ASCII column names (easier for the SLM: no accents)
    df = df.rename(columns={"estado_meteorológico": "estado_meteorologico",
                            "coordenada_x_utm": "x_utm", "coordenada_y_utm": "y_utm"})

    # decimal commas -> numbers
    for c in ["x_utm", "y_utm"]:
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ".", regex=False), errors="coerce")

    df["fecha"] = pd.to_datetime(df["fecha"]).dt.date
    df["is_weekend"] = df["weekday"].isin(["Saturday", "Sunday"])

    # semantic columns: one simple condition instead of a list of text values (easier for a small model)
    df["is_rain"] = df["estado_meteorologico"].isin(["Lluvia débil", "LLuvia intensa"])

    def age_bounds(r):
        if not isinstance(r, str):
            return (None, None)
        if r.startswith("Menor de 5"):
            return (0, 4)
        if r.startswith("Más de 74"):
            return (75, 99)
        m = pd.Series([r]).str.extract(r"De (\d+) a (\d+)").iloc[0]
        return (int(m[0]), int(m[1])) if m.notna().all() else (None, None)

    bounds = df["rango_edad"].map(age_bounds)
    df["age_min"] = bounds.map(lambda b: b[0]).astype("Int64")
    df["age_max"] = bounds.map(lambda b: b[1]).astype("Int64")

    cols = ["num_expediente", "fecha", "hour", "weekday", "month", "is_weekend", "is_rain", "cod_distrito", "distrito",
            "tipo_accidente", "estado_meteorologico", "tipo_vehiculo", "tipo_persona", "rango_edad", "age_min", "age_max", "sexo",
            "lesividad", "positiva_alcohol", "is_bicycle_accident", "is_cyclist", "x_utm", "y_utm"]
    df = df[cols]

    with duckdb.connect(db) as con:
        con.register("df_view", df)
        con.execute("DROP TABLE IF EXISTS accidents")
        con.execute("CREATE TABLE accidents AS SELECT * FROM df_view")
        n_rows, n_acc = con.execute("SELECT COUNT(*), COUNT(DISTINCT num_expediente) FROM accidents").fetchone()
    print(f"{db} created: {n_rows} rows (people), {n_acc} accidents")


if __name__ == "__main__":
    main()

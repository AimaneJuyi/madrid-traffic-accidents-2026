from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
GENERAL_PATH = DATA_DIR / "300228-34-accidentes-trafico-detalle.csv"
BICYCLE_PATH = DATA_DIR / "300110-34-accidentes-bicicleta.csv"

EXPECTED_COLUMNS = [
    "num_expediente",
    "fecha",
    "hora",
    "localizacion",
    "numero",
    "cod_distrito",
    "distrito",
    "tipo_accidente",
    "estado_meteorológico",
    "tipo_vehiculo",
    "tipo_persona",
    "rango_edad",
    "sexo",
    "cod_lesividad",
    "lesividad",
    "coordenada_x_utm",
    "coordenada_y_utm",
    "positiva_alcohol",
    "positiva_droga",
]


def detect_csv_properties(file_path: Path):
    with open(file_path, "rb") as f:
        sample = f.read(4096)

    encodings = ["utf-8-sig", "utf-8", "cp1252", "latin-1"]
    detected_encoding = None
    for encoding in encodings:
        try:
            sample.decode(encoding)
            detected_encoding = encoding
            break
        except UnicodeDecodeError:
            continue

    text = sample.decode(detected_encoding or "utf-8", errors="replace")
    lines = [line for line in text.splitlines() if line.strip()]
    first_line = lines[0] if lines else ""
    separator = ";" if ";" in first_line else ","
    decimal = "," if separator == ";" else "."

    return {
        "encoding": detected_encoding,
        "separator": separator,
        "decimal": decimal,
        "header_preview": first_line,
    }


def load_dataset(file_path: Path):
    props = detect_csv_properties(file_path)
    df = pd.read_csv(
        file_path,
        sep=props["separator"],
        encoding=props["encoding"],
        decimal=props["decimal"],
        dtype={"num_expediente": "string"},
    )
    if "fecha" in df.columns:
        df["fecha"] = pd.to_datetime(df["fecha"], format="%d/%m/%Y", errors="coerce")
    return df, props


def summarize(df: pd.DataFrame, label: str):
    missing_values = df.isna().sum().sort_values(ascending=False)
    unknown_values = {}
    for column in df.select_dtypes(include=["object", "string"]).columns:
        unknown_values[column] = int(
            df[column].astype(str).str.strip().eq("Desconocido").sum()
        )
    unknown_values = {k: v for k, v in unknown_values.items() if v > 0}
    missing_columns = missing_values[missing_values > 0].to_dict()

    time_values = pd.to_datetime(df["hora"].astype(str), format="%H:%M:%S", errors="coerce")
    time_range = None
    valid_times = time_values.dropna()
    if not valid_times.empty:
        times = valid_times.dt.time
        time_range = {
            "min": min(times).strftime("%H:%M:%S"),
            "max": max(times).strftime("%H:%M:%S"),
        }

    summary = {
        "label": label,
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing_values": missing_columns,
        "unknown_values": unknown_values,
        "duplicate_rows": int(df.duplicated().sum()),
        "date_range": None,
        "time_range": time_range,
    }

    if "fecha" in df.columns:
        valid_dates = df["fecha"].dropna()
        if not valid_dates.empty:
            summary["date_range"] = {
                "min": valid_dates.min().strftime("%Y-%m-%d"),
                "max": valid_dates.max().strftime("%Y-%m-%d"),
            }

    return summary


def compare_columns(df: pd.DataFrame):
    actual = list(df.columns)
    missing = [col for col in EXPECTED_COLUMNS if col not in actual]
    unexpected = [col for col in actual if col not in EXPECTED_COLUMNS]
    return {"missing": missing, "unexpected": unexpected}


general_df, general_props = load_dataset(GENERAL_PATH)
bike_df, bike_props = load_dataset(BICYCLE_PATH)

summary = {
    "general_file": {
        **summarize(general_df, "general"),
        "properties": general_props,
        "column_comparison": compare_columns(general_df),
    },
    "bicycle_file": {
        **summarize(bike_df, "bicycle"),
        "properties": bike_props,
        "column_comparison": compare_columns(bike_df),
    },
}

all_general_ids = set(general_df["num_expediente"].dropna().astype(str))
all_bike_ids = set(bike_df["num_expediente"].dropna().astype(str))
missing_ids = sorted(all_bike_ids - all_general_ids)
summary["subset_check"] = {
    "all_bicycle_ids_found_in_general": len(missing_ids) == 0,
    "missing_bicycle_ids_count": len(missing_ids),
    "missing_examples": missing_ids[:10],
    "general_rows": len(general_df),
    "bicycle_rows": len(bike_df),
}

print(json.dumps(summary, ensure_ascii=False, indent=2, default=str))

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "processed" / "traffic_accidents_working.csv"
GROUP_COLUMN = "is_bicycle_accident"
SEVERITY_COLUMN = "lesividad"
CATEGORY_COLUMNS = ["tipo_persona", "tipo_vehiculo", "sexo", "rango_edad"]


def load_people() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Working dataset not found: {DATA_PATH}")
    people = pd.read_csv(
        DATA_PATH,
        sep=";",
        encoding="utf-8-sig",
        decimal=",",
        dtype={"num_expediente": "string"},
    )
    required = {GROUP_COLUMN, SEVERITY_COLUMN, *CATEGORY_COLUMNS}
    missing_columns = required - set(people.columns)
    if missing_columns:
        raise ValueError(f"Working dataset is missing columns: {sorted(missing_columns)}")
    if people[GROUP_COLUMN].isna().any():
        raise ValueError(f"{GROUP_COLUMN} contains missing values.")
    if not pd.api.types.is_bool_dtype(people[GROUP_COLUMN]):
        normalized = people[GROUP_COLUMN].astype("string").str.strip().str.lower()
        parsed = normalized.map({"true": True, "false": False})
        if parsed.isna().any():
            raise ValueError(f"{GROUP_COLUMN} must contain only true/false values.")
        people[GROUP_COLUMN] = parsed
    people[SEVERITY_COLUMN] = (
        people[SEVERITY_COLUMN].astype("string").str.strip().replace("", pd.NA)
    )
    for column in CATEGORY_COLUMNS:
        people[column] = (
            people[column].astype("string").str.strip().replace("", pd.NA)
        )
    return people


def summarize_category(group_c: pd.DataFrame, column: str) -> dict:
    category_values = group_c[column].fillna("(Missing)")
    severity_missing = group_c[SEVERITY_COLUMN].isna()
    result = {}
    for category, indices in category_values.groupby(category_values, sort=True).groups.items():
        total = int(len(indices))
        missing_count = int(severity_missing.loc[indices].sum())
        result[str(category)] = {
            "records": total,
            "severity_missing": missing_count,
            "severity_recorded": total - missing_count,
            "missing_percent": round(missing_count / total * 100, 4)
            if total
            else 0.0,
        }
    return result


def main() -> None:
    people = load_people()
    group_c = people.loc[~people[GROUP_COLUMN]].copy()
    if len(group_c) != 31_795:
        raise AssertionError(f"Expected 31,795 group C person rows, got {len(group_c)}.")

    missing_count = int(group_c[SEVERITY_COLUMN].isna().sum())
    if missing_count != 14_397:
        raise AssertionError(f"Expected 14,397 missing severity values, got {missing_count}.")

    summary = {
        "input": {
            "path": str(DATA_PATH.relative_to(ROOT)),
            "sha256": hashlib.sha256(DATA_PATH.read_bytes()).hexdigest(),
        },
        "unit": "person record",
        "group": "C: person records whose accident is not bicycle-involved",
        "group_denominator": int(len(group_c)),
        "severity_missing_total": missing_count,
        "severity_missing_percent": round(missing_count / len(group_c) * 100, 4),
        "category_denominator": "All group C records in each category, including missing severity.",
        "results_by_variable": {
            column: summarize_category(group_c, column)
            for column in CATEGORY_COLUMNS
        },
        "imputation_performed": False,
        "data_modified": False,
    }

    expected = {
        "tipo_persona": {
            "Conductor": (25_686, 12_442),
            "Pasajero": (5_140, 1_879),
            "Peatón": (969, 76),
        },
        "sexo": {"Desconocido": (3_656, 3_589)},
        "rango_edad": {"Desconocido": (3_711, 3_632)},
        "tipo_vehiculo": {
            "Turismo": (22_498, 10_952),
            "Furgoneta": (2_146, 1_096),
            "Camión rígido": (831, 495),
        },
    }
    for variable, categories in expected.items():
        for category, counts in categories.items():
            item = summary["results_by_variable"][variable][category]
            actual = (item["records"], item["severity_missing"])
            if actual != counts:
                raise AssertionError(
                    f"{variable}={category}: expected {counts}, received {actual}."
                )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

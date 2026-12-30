from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "processed" / "traffic_accidents_working.csv"
UNKNOWN_VALUE = "Desconocido"
GROUPS = {
    "A": ("is_cyclist", True),
    "C": ("is_bicycle_accident", False),
}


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
    required = {
        "is_cyclist",
        "is_bicycle_accident",
        "sexo",
        "rango_edad",
        "lesividad",
    }
    missing_columns = required - set(people.columns)
    if missing_columns:
        raise ValueError(f"Working dataset is missing columns: {sorted(missing_columns)}")

    for column in ("is_cyclist", "is_bicycle_accident"):
        if people[column].isna().any():
            raise ValueError(f"{column} contains missing values.")
        if not pd.api.types.is_bool_dtype(people[column]):
            normalized = people[column].astype("string").str.strip().str.lower()
            parsed = normalized.map({"true": True, "false": False})
            if parsed.isna().any():
                raise ValueError(f"{column} must contain only true/false values.")
            people[column] = parsed

    for column in ("sexo", "rango_edad", "lesividad"):
        people[column] = (
            people[column].astype("string").str.strip().replace("", pd.NA)
        )
    return people


def group_mask(people: pd.DataFrame, flag: str, expected_value: bool) -> pd.Series:
    mask = people[flag].eq(expected_value)
    if flag == "is_cyclist" and expected_value:
        if not (people.loc[mask, "is_bicycle_accident"]).all():
            raise ValueError("A cyclist record was found outside bicycle-involved accidents.")
    return mask


def summarize(people: pd.DataFrame, mask: pd.Series) -> dict:
    rows = people.loc[mask]
    unknown_mask = rows["sexo"].eq(UNKNOWN_VALUE) | rows["rango_edad"].eq(
        UNKNOWN_VALUE
    )
    filtered = rows.loc[~unknown_mask]
    summaries = {}
    for name, frame in (("original", rows), ("excluding_unknown", filtered)):
        total = int(len(frame))
        missing_severity = int(frame["lesividad"].isna().sum())
        severity = frame["lesividad"].dropna()
        denominator = int(len(severity))
        counts = severity.value_counts().sort_index()
        summaries[name] = {
            "person_records": total,
            "records_excluded_for_unknown_sex_or_age": (
                int(len(rows) - len(filtered))
                if name == "excluding_unknown"
                else 0
            ),
            "missing_severity": missing_severity,
            "missing_severity_percent": round(
                missing_severity / total * 100, 4
            )
            if total
            else 0.0,
            "severity_recorded_denominator": denominator,
            "severity_counts": {str(category): int(count) for category, count in counts.items()},
            "severity_shares_percent": {
                str(category): round(float(count / denominator * 100), 4)
                for category, count in counts.items()
            },
        }
        if total != missing_severity + denominator:
            raise AssertionError("Group counts do not reconcile.")
    return summaries


def main() -> None:
    people = load_people()
    results = {}
    for group, (flag, expected_value) in GROUPS.items():
        results[group] = summarize(
            people, group_mask(people, flag, expected_value)
        )

    expected = {
        "A": {
            "original": (959, 138, 821),
            "excluding_unknown": (939, 119, 820),
        },
        "C": {
            "original": (31_795, 14_397, 17_398),
            "excluding_unknown": (28_083, 10_765, 17_318),
        },
    }
    for group, scenarios in expected.items():
        for scenario, counts in scenarios.items():
            item = results[group][scenario]
            actual = (
                item["person_records"],
                item["missing_severity"],
                item["severity_recorded_denominator"],
            )
            if actual != counts:
                raise AssertionError(
                    f"{group}/{scenario}: expected {counts}, received {actual}."
                )

    summary = {
        "input": {
            "path": str(DATA_PATH.relative_to(ROOT)),
            "sha256": hashlib.sha256(DATA_PATH.read_bytes()).hexdigest(),
        },
        "unit": "person record",
        "exclusion_rule": (
            "Exclude a record if either sexo or rango_edad equals 'Desconocido'. "
            "Missing field values are not automatically treated as Desconocido."
        ),
        "severity_category_denominator": "Records with non-missing lesividad within each group and scenario.",
        "groups": {
            "A": "Cyclist records (is_cyclist=True).",
            "C": "Person records in other accidents (is_bicycle_accident=False).",
        },
        "results": results,
        "imputation_performed": False,
        "data_modified": False,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

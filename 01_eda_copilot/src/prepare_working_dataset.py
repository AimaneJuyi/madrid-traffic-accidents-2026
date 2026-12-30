from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "processed"
GENERAL_PATH = DATA_DIR / "300228-34-accidentes-trafico-detalle.csv"
BICYCLE_PATH = DATA_DIR / "300110-34-accidentes-bicicleta.csv"
OUTPUT_PATH = OUTPUT_DIR / "traffic_accidents_working.csv"


def load_source(path: Path) -> pd.DataFrame:
    return pd.read_csv(
        path,
        sep=";",
        encoding="utf-8-sig",
        decimal=",",
        dtype={"num_expediente": "string"},
    )


general = load_source(GENERAL_PATH)
bicycle = load_source(BICYCLE_PATH)

# Count identical rows as groups, retaining one-based anonymized example labels.
exact_group_sizes = (
    general.groupby(list(general.columns), dropna=False, sort=False)
    .size()
    .rename("copies")
)
duplicate_groups = exact_group_sizes[exact_group_sizes > 1]
duplicate_rows_beyond_first = int((duplicate_groups - 1).sum())
duplicate_rows_in_groups = int(duplicate_groups.sum())
duplicate_mask = general.duplicated(keep=False)
duplicate_subset = general.loc[duplicate_mask]
duplicate_report_counts = duplicate_subset.groupby("num_expediente").size()

# Check whether repeated report/role/age/sex profiles also occur with other
# recorded differences; these still cannot identify distinct people.
profile_columns = ["num_expediente", "tipo_persona", "rango_edad", "sexo"]
profile_group_sizes = (
    general.groupby(profile_columns, dropna=False, sort=False)
    .size()
    .rename("copies")
)
repeated_profiles = profile_group_sizes[profile_group_sizes > 1]

exact_examples = [
    {"anonymized_group": f"Example {index}", "identical_rows": int(copies)}
    for index, copies in enumerate(duplicate_groups.head(5), start=1)
]

duplicate_report = {
    "exact_duplicate_rows_beyond_first": duplicate_rows_beyond_first,
    "rows_in_exact_duplicate_groups": duplicate_rows_in_groups,
    "exact_duplicate_groups": int(len(duplicate_groups)),
    "groups_by_multiplicity": {
        str(int(copies)): int(count)
        for copies, count in duplicate_groups.value_counts().sort_index().items()
    },
    "distinct_reports_with_exact_duplicate_rows": int(len(duplicate_report_counts)),
    "exact_duplicate_reports_with_multiple_duplicate_rows": int(
        (duplicate_report_counts > 1).sum()
    ),
    "repeated_report_role_age_sex_profiles": int(len(repeated_profiles)),
    "rows_in_repeated_profiles": int(repeated_profiles.sum()),
    "anonymized_examples": exact_examples,
    "interpretation_limit": (
        "The source has no person identifier. Fully identical rows may represent "
        "either duplicate records or different people with identical recorded "
        "characteristics; these possibilities cannot be distinguished from these "
        "columns alone."
    ),
}

general_ids = set(general["num_expediente"].dropna().astype(str))
bicycle_ids = set(bicycle["num_expediente"].dropna().astype(str))
missing_bicycle_ids = sorted(bicycle_ids - general_ids)
if missing_bicycle_ids:
    raise ValueError(
        "Cannot create bicycle flags: "
        f"{len(missing_bicycle_ids)} bicycle report IDs are absent from general data."
    )

working = general.copy()
working["is_bicycle_accident"] = working["num_expediente"].astype(str).isin(
    bicycle_ids
)
parsed_date = pd.to_datetime(
    working["fecha"], format="%d/%m/%Y", errors="coerce"
)
parsed_time = pd.to_datetime(
    working["hora"].astype("string").str.strip(),
    format="%H:%M:%S",
    errors="coerce",
)
invalid_dates = int(parsed_date.isna().sum())
invalid_times = int(parsed_time.isna().sum())
if invalid_dates or invalid_times:
    raise ValueError(
        f"Cannot derive calendar fields: {invalid_dates} invalid dates and "
        f"{invalid_times} invalid times."
    )

working["fecha"] = parsed_date
working["hour"] = parsed_time.dt.hour.astype("Int64")
working["weekday"] = parsed_date.dt.day_name()
working["month"] = parsed_date.dt.month.astype("Int64")
working["is_cyclist"] = working["tipo_vehiculo"].isin(
    ["Bicicleta", "Bicicleta EPAC (pedaleo asistido)"]
)

OUTPUT_DIR.mkdir(exist_ok=True)
working.to_csv(
    OUTPUT_PATH,
    index=False,
    sep=";",
    encoding="utf-8-sig",
    decimal=",",
    date_format="%Y-%m-%d",
)

verification = pd.read_csv(
    OUTPUT_PATH,
    sep=";",
    encoding="utf-8-sig",
    decimal=",",
    dtype={"num_expediente": "string"},
)
if len(verification) != len(general):
    raise AssertionError("Output row count differs from the general source.")
if not {"is_bicycle_accident", "hour", "weekday", "month", "is_cyclist"}.issubset(
    verification.columns
):
    raise AssertionError("One or more derived columns are missing from the output.")
if int(verification["is_bicycle_accident"].sum()) != int(
    general["num_expediente"].astype(str).isin(bicycle_ids).sum()
):
    raise AssertionError("Bicycle flag counts do not match report-ID membership.")
expected_cyclist_rows = int(
    general["tipo_vehiculo"].isin(
        ["Bicicleta", "Bicicleta EPAC (pedaleo asistido)"]
    ).sum()
)
if int(verification["is_cyclist"].sum()) != expected_cyclist_rows:
    raise AssertionError("Cyclist flag counts do not match vehicle type.")

print(
    json.dumps(
        {
            "duplicate_investigation": duplicate_report,
            "working_dataset": {
                "path": str(OUTPUT_PATH.relative_to(ROOT)),
                "rows": int(len(verification)),
                "columns": int(len(verification.columns)),
                "derived_columns": [
                    "is_bicycle_accident",
                    "hour",
                    "weekday",
                    "month",
                    "is_cyclist",
                ],
                "bicycle_involved_rows": int(
                    verification["is_bicycle_accident"].sum()
                ),
                "cyclist_rows": int(verification["is_cyclist"].sum()),
                "exact_duplicate_rows_preserved": duplicate_rows_beyond_first,
                "source_rows_preserved": len(verification) == len(general),
            },
        },
        ensure_ascii=False,
        indent=2,
    )
)

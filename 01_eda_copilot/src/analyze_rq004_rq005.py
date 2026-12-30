from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "processed" / "traffic_accidents_working.csv"
REPORTS_DIR = ROOT / "reports"
SUMMARY_PATH = REPORTS_DIR / "rq004_rq005_summary.json"
DETAILS_PATH = REPORTS_DIR / "rq004_rq005_distributions.csv"
MISSING_LABEL = "(Missing)"

ACCIDENT_GROUPS = {
    "B": ("Bicycle-involved accidents (B)", "#0072B2"),
    "C": ("Other accidents (C)", "#D55E00"),
}
PERSON_GROUPS = {
    "A": ("Cyclists (A)", "#0072B2"),
    "C": ("People in other accidents (C)", "#D55E00"),
}
AGE_ORDER = [
    "Menor de 5 años",
    "De 6 a 9 años",
    "De 10 a 14 años",
    "De 15 a 17 años",
    "De 18 a 20 años",
    "De 21 a 24 años",
    "De 25 a 29 años",
    "De 30 a 34 años",
    "De 35 a 39 años",
    "De 40 a 44 años",
    "De 45 a 49 años",
    "De 50 a 54 años",
    "De 55 a 59 años",
    "De 60 a 64 años",
    "De 65 a 69 años",
    "De 70 a 74 años",
    "Más de 74 años",
    "Desconocido",
    MISSING_LABEL,
]
SEX_ORDER = ["Hombre", "Mujer", "Desconocido", MISSING_LABEL]
COLORS = {**ACCIDENT_GROUPS, **PERSON_GROUPS}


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
        "num_expediente",
        "is_bicycle_accident",
        "is_cyclist",
        "estado_meteorológico",
        "tipo_accidente",
        "rango_edad",
        "sexo",
    }
    missing_columns = required - set(people.columns)
    if missing_columns:
        raise ValueError(f"Working dataset is missing columns: {sorted(missing_columns)}")

    for column in ("is_bicycle_accident", "is_cyclist"):
        if people[column].isna().any():
            raise ValueError(f"{column} contains missing values.")
        if not pd.api.types.is_bool_dtype(people[column]):
            normalized = people[column].astype("string").str.strip().str.lower()
            parsed = normalized.map({"true": True, "false": False})
            if parsed.isna().any():
                raise ValueError(f"{column} contains values other than true/false.")
            people[column] = parsed
    if (people["is_cyclist"] & ~people["is_bicycle_accident"]).any():
        raise ValueError("Cyclist rows must belong to bicycle-involved accidents.")

    return people


def clean_category(values: pd.Series) -> pd.Series:
    cleaned = values.astype("string").str.strip()
    return cleaned.mask(cleaned.eq(""))


def make_accident_records(people: pd.DataFrame) -> pd.DataFrame:
    fields = [
        "is_bicycle_accident",
        "estado_meteorológico",
        "tipo_accidente",
    ]
    consistency = people.groupby("num_expediente", dropna=False)[fields].nunique(
        dropna=False
    )
    inconsistent = consistency.gt(1).any(axis=1)
    if inconsistent.any():
        raise ValueError(
            "Accident-level group or category values are inconsistent within "
            f"{int(inconsistent.sum())} report IDs."
        )
    return people.drop_duplicates("num_expediente", keep="first").copy()


def group_mask(frame: pd.DataFrame, group: str, unit: str) -> pd.Series:
    if group == "B":
        return frame["is_bicycle_accident"]
    if group == "A":
        return frame["is_cyclist"]
    if group == "C":
        return ~frame["is_bicycle_accident"]
    raise ValueError(f"Unknown group: {group}")


def category_table(
    frame: pd.DataFrame,
    variable: str,
    groups: dict[str, tuple[str, str]],
    unit: str,
    order: list[str] | None = None,
) -> tuple[dict, list[str], list[dict]]:
    group_results = {}
    all_categories: set[str] = set()
    prepared = clean_category(frame[variable])
    for group, (label, _) in groups.items():
        values = prepared.loc[group_mask(frame, group, unit)]
        missing_count = int(values.isna().sum())
        normalized = values.fillna(MISSING_LABEL)
        counts = normalized.value_counts()
        all_categories.update(str(category) for category in counts.index)
        denominator = int(len(values))
        category_counts = {str(k): int(v) for k, v in counts.items()}
        unknown_count = int(
            values.fillna("").str.casefold().isin(["desconocido", "se desconoce"]).sum()
        )
        group_results[group] = {
            "label": label,
            "denominator": denominator,
            "missing_count": missing_count,
            "missing_percent": round(missing_count / denominator * 100, 4)
            if denominator
            else 0.0,
            "explicit_unknown_count": unknown_count,
            "explicit_unknown_percent": round(unknown_count / denominator * 100, 4)
            if denominator
            else 0.0,
            "counts": category_counts,
            "shares_percent": {
                category: round(count / denominator * 100, 4) if denominator else 0.0
                for category, count in category_counts.items()
            },
        }

    if order is not None:
        extras = sorted(all_categories - set(order), key=str.casefold)
        categories = [category for category in order if category in all_categories]
        categories.extend(extras)
    else:
        categories = sorted(all_categories, key=str.casefold)
    details = []
    for group, info in group_results.items():
        for category in categories:
            count = info["counts"].get(category, 0)
            details.append(
                {
                    "unit": unit,
                    "variable": variable,
                    "group": group,
                    "group_label": info["label"],
                    "denominator": info["denominator"],
                    "missing_count": info["missing_count"],
                    "missing_percent": info["missing_percent"],
                    "explicit_unknown_count": info["explicit_unknown_count"],
                    "explicit_unknown_percent": info["explicit_unknown_percent"],
                    "category": category,
                    "count": count,
                    "share_percent": round(
                        count / info["denominator"] * 100, 4
                    )
                    if info["denominator"]
                    else 0.0,
                }
            )
    return group_results, categories, details


def make_chart(
    variable: str,
    title: str,
    x_title: str,
    groups: dict[str, tuple[str, str]],
    results: dict,
    categories: list[str],
    filename: str,
    note: str,
    height_per_category: int = 42,
) -> None:
    figure = go.Figure()
    for group, (label, color) in groups.items():
        values = results[group]
        counts = [values["counts"].get(category, 0) for category in categories]
        shares = [count / values["denominator"] * 100 for count in counts]
        figure.add_trace(
            go.Bar(
                y=categories,
                x=shares,
                name=f"{label} (n={values['denominator']:,})",
                orientation="h",
                marker_color=color,
                customdata=counts,
                hovertemplate=(
                    "%{y}<br>%{x:.2f}% of group"
                    "<br>%{customdata:,} records"
                    "<extra>%{fullData.name}</extra>"
                ),
            )
        )
    figure.update_layout(
        title=title,
        xaxis_title=x_title,
        yaxis_title=variable,
        barmode="group",
        bargap=0.2,
        template="plotly_white",
        legend_title_text="Group and denominator",
        height=max(520, len(categories) * height_per_category + 180),
        margin={"l": 310, "b": 125},
        annotations=[
            {
                "text": note,
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": -0.22,
                "showarrow": False,
                "align": "left",
            }
        ],
    )
    figure.write_html(
        REPORTS_DIR / filename,
        include_plotlyjs=True,
        full_html=True,
        auto_open=False,
    )


def main() -> None:
    REPORTS_DIR.mkdir(exist_ok=True)
    people = load_people()
    accidents = make_accident_records(people)
    outputs = {}
    details = []

    analyses = [
        (
            "rq004_weather",
            accidents,
            "estado_meteorológico",
            ACCIDENT_GROUPS,
            "accident report",
            None,
            "Accident reports by recorded weather condition (RQ-004)",
            "Share of all distinct accident reports in group (%)",
            "rq004_weather.html",
            "Unit: one distinct num_expediente report. (Missing) is shown as a "
            "separate category; 'Se desconoce' is an explicit unknown response.",
        ),
        (
            "rq004_accident_type",
            accidents,
            "tipo_accidente",
            ACCIDENT_GROUPS,
            "accident report",
            None,
            "Accident reports by accident type (RQ-004)",
            "Share of all distinct accident reports in group (%)",
            "rq004_accident_type.html",
            "Unit: one distinct num_expediente report. (Missing), if present, is "
            "shown separately; category shares use all reports in each group.",
        ),
        (
            "rq005_age_range",
            people,
            "rango_edad",
            PERSON_GROUPS,
            "person record",
            AGE_ORDER,
            "Person records by age range: cyclists (A) vs other accidents (C)",
            "Share of all person records in group (%)",
            "rq005_age_range.html",
            "Unit: one person record. 'Desconocido' and (Missing) are separate "
            "categories; denominator includes all person records in group.",
        ),
        (
            "rq005_sex",
            people,
            "sexo",
            PERSON_GROUPS,
            "person record",
            SEX_ORDER,
            "Person records by sex: cyclists (A) vs other accidents (C)",
            "Share of all person records in group (%)",
            "rq005_sex.html",
            "Unit: one person record. 'Desconocido' and (Missing) are separate "
            "categories; denominator includes all person records in group.",
        ),
    ]
    for key, frame, variable, groups, unit, order, title, x_title, filename, note in analyses:
        results, categories, table_rows = category_table(
            frame, variable, groups, unit, order
        )
        outputs[key] = {
            "unit": unit,
            "variable": variable,
            "groups": results,
            "categories": categories,
            "chart": f"reports/{filename}",
        }
        details.extend(table_rows)
        make_chart(
            variable,
            title,
            x_title,
            groups,
            results,
            categories,
            filename,
            note,
            height_per_category=54 if key == "rq005_age_range" else 42,
        )

    if len(accidents) != int(accidents["num_expediente"].nunique()):
        raise AssertionError("Accident-level dataset contains duplicate report IDs.")
    if sum(
        outputs["rq004_weather"]["groups"][group]["denominator"]
        for group in ("B", "C")
    ) != len(accidents):
        raise AssertionError("RQ-004 group denominators do not cover all reports.")
    for key in ("rq005_age_range", "rq005_sex"):
        for group_data in outputs[key]["groups"].values():
            if sum(group_data["counts"].values()) != group_data["denominator"]:
                raise AssertionError(f"{key} categories do not reconcile.")

    pd.DataFrame(details).to_csv(
        DETAILS_PATH, index=False, encoding="utf-8-sig", float_format="%.4f"
    )
    summary = {
        "input": {
            "path": str(DATA_PATH.relative_to(ROOT)),
            "sha256": hashlib.sha256(DATA_PATH.read_bytes()).hexdigest(),
            "source_person_records": int(len(people)),
        },
        "rq004": {
            "unit": "one distinct accident report, num_expediente",
            "groups": {
                "B": "Accident reports whose ID appears in the bicycle file.",
                "C": "General-file accident reports whose ID does not appear in the bicycle file.",
            },
            "total_accident_reports": int(len(accidents)),
            "analyses": {
                "weather": outputs["rq004_weather"],
                "accident_type": outputs["rq004_accident_type"],
            },
            "chart_justification": {
                "weather": "Grouped horizontal percentage bars compare within-group composition for unequal group sizes; long labels remain readable, and counts appear on hover.",
                "accident_type": "Grouped horizontal percentage bars allow direct comparison of accident-type composition between B and C without raw-count dominance.",
            },
        },
        "rq005": {
            "unit": "one person record",
            "groups": {
                "A": "Person rows whose vehicle type is bicycle or EPAC (is_cyclist).",
                "C": "Person rows whose accident report ID is absent from the bicycle file.",
            },
            "total_person_records": int(len(people)),
            "analyses": {
                "age_range": outputs["rq005_age_range"],
                "sex": outputs["rq005_sex"],
            },
            "chart_justification": {
                "age_range": "Grouped horizontal percentage bars compare age composition with an explicitly ordered age axis; Desconocido and missing remain separate.",
                "sex": "Grouped horizontal percentage bars compare the small number of nominal sex categories; Desconocido and missing remain separately visible.",
            },
        },
        "denominator_note": (
            "All displayed category percentages use the full group denominator. "
            "Missing categories are shown separately in the charts and tables; "
            "Desconocido or Se desconoce labels are not treated as missing."
        ),
        "artifacts": {
            "details_csv": "reports/rq004_rq005_distributions.csv",
            "summary_json": "reports/rq004_rq005_summary.json",
        },
    }
    SUMMARY_PATH.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

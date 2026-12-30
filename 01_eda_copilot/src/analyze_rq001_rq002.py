from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "processed" / "traffic_accidents_working.csv"
REPORTS_DIR = ROOT / "reports"
SUMMARY_PATH = REPORTS_DIR / "rq001_rq002_summary.json"

GROUPS = [
    ("Bicycle-involved accidents (B)", True, "#0072B2"),
    ("Other accidents (C)", False, "#D55E00"),
]
WEEKDAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]
MONTH_LABELS = {
    1: "January",
    2: "February",
    3: "March",
    4: "April",
    5: "May",
    6: "June",
    7: "July",
    8: "August",
    9: "September",
    10: "October",
    11: "November",
    12: "December",
}


def load_accident_records() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Working dataset not found at {DATA_PATH}. "
            "Run src/prepare_working_dataset.py first."
        )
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
        "fecha",
        "hora",
        "distrito",
        "cod_distrito",
    }
    missing = required - set(people.columns)
    if missing:
        raise ValueError(f"Working dataset is missing columns: {sorted(missing)}")
    people["is_bicycle_accident"] = people["is_bicycle_accident"].astype(bool)

    date_values = pd.to_datetime(people["fecha"], errors="coerce")
    time_values = pd.to_datetime(
        people["hora"].astype("string").str.strip(),
        format="%H:%M:%S",
        errors="coerce",
    )
    people["analysis_date"] = date_values
    people["analysis_hour"] = time_values.dt.hour
    people["analysis_weekday"] = date_values.dt.day_name()
    people["analysis_month"] = date_values.dt.month

    fields = [
        "is_bicycle_accident",
        "analysis_date",
        "analysis_hour",
        "analysis_weekday",
        "analysis_month",
        "cod_distrito",
        "distrito",
    ]
    consistency = people.groupby("num_expediente", dropna=False)[fields].nunique(
        dropna=False
    )
    inconsistent = consistency.gt(1).any(axis=1)
    if inconsistent.any():
        raise ValueError(
            "Accident-level variables are inconsistent within "
            f"{int(inconsistent.sum())} report IDs; resolve before aggregation."
        )

    # One row per report is the accident-level unit used for these questions.
    accidents = people.drop_duplicates("num_expediente", keep="first").copy()
    return accidents


def group_denominators(accidents: pd.DataFrame) -> dict[str, int]:
    return {
        label: int(accidents["is_bicycle_accident"].eq(value).sum())
        for label, value, _ in GROUPS
    }


def add_note(figure: go.Figure, note: str) -> None:
    figure.update_layout(
        annotations=[
            {
                "text": note,
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": -0.24,
                "showarrow": False,
                "align": "left",
            }
        ],
        margin={"b": 105},
        template="plotly_white",
        legend_title_text="Comparison group",
    )


def temporal_distribution(
    accidents: pd.DataFrame,
    variable: str,
    categories: list,
    labels: dict | None,
    title: str,
    x_title: str,
    filename: str,
    note: str,
) -> dict:
    figure = go.Figure()
    summary = {}
    for label, group_value, color in GROUPS:
        group = accidents.loc[accidents["is_bicycle_accident"].eq(group_value)]
        valid = group[variable].dropna()
        denominator = int(len(valid))
        counts = valid.value_counts().reindex(categories, fill_value=0)
        shares = counts / denominator * 100 if denominator else counts.astype(float)
        x_values = [labels.get(value, value) if labels else value for value in categories]
        figure.add_trace(
            go.Bar(
                x=x_values,
                y=shares.tolist(),
                name=f"{label} (n={denominator:,})",
                marker_color=color,
                customdata=counts.to_numpy(),
                hovertemplate=(
                    "%{x}<br>%{y:.2f}% of accidents"
                    "<br>%{customdata:,} accidents"
                    "<extra>%{fullData.name}</extra>"
                ),
            )
        )
        ordered = counts.sort_values(ascending=False)
        summary[label] = {
            "denominator_accidents": denominator,
            "counts_by_category": {
                str(category): int(counts.loc[category]) for category in categories
            },
            "shares_percent": {
                str(category): round(float(shares.loc[category]), 4)
                for category in categories
            },
            "largest_categories": [
                {
                    "category": str(category),
                    "accidents": int(counts.loc[category]),
                    "share_percent": round(float(shares.loc[category]), 2),
                }
                for category in ordered.head(3).index
            ],
        }

    figure.update_layout(
        title=title,
        xaxis_title=x_title,
        yaxis_title="Share of accidents within group (%)",
        barmode="group",
        bargap=0.16,
    )
    add_note(figure, note)
    figure.write_html(
        REPORTS_DIR / filename,
        include_plotlyjs=True,
        full_html=True,
        auto_open=False,
    )
    return summary


def district_analysis(accidents: pd.DataFrame) -> dict:
    district_rows = accidents.copy()
    district_rows["district_label"] = district_rows["distrito"].fillna(
        "Unknown / missing"
    )
    district_rows["district_code_label"] = district_rows["cod_distrito"].map(
        lambda value: str(int(value)) if pd.notna(value) else "Unknown"
    )
    district_rows["district_label"] = district_rows.apply(
        lambda row: (
            f"{row['district_label']} (code {row['district_code_label']})"
            if row["district_code_label"] != "Unknown"
            else row["district_label"]
        ),
        axis=1,
    )

    counts = (
        district_rows.groupby(
            ["district_label", "is_bicycle_accident"], dropna=False
        )["num_expediente"]
        .nunique()
        .unstack(fill_value=0)
        .reindex(columns=[False, True], fill_value=0)
    )
    counts.columns = ["other_accident_count", "bicycle_accident_count"]
    counts["district_total_accidents"] = (
        counts["other_accident_count"] + counts["bicycle_accident_count"]
    )
    counts["bicycle_share_percent"] = (
        counts["bicycle_accident_count"] / counts["district_total_accidents"] * 100
    )
    counts = counts.sort_values(
        ["bicycle_accident_count", "district_total_accidents"],
        ascending=[False, False],
    )
    counts.reset_index().rename(
        columns={
            "district_label": "district",
            "bicycle_accident_count": "bicycle_accidents_B",
            "other_accident_count": "other_accidents_C",
            "district_total_accidents": "all_accidents_B_plus_C",
        }
    ).to_csv(
        REPORTS_DIR / "rq002_district_counts_and_shares.csv",
        index=False,
        encoding="utf-8-sig",
        float_format="%.4f",
    )

    count_figure = go.Figure()
    count_figure.add_trace(
        go.Bar(
            y=counts.index,
            x=counts["bicycle_accident_count"],
            name="Bicycle-involved accidents (B)",
            orientation="h",
            marker_color="#0072B2",
            customdata=counts["district_total_accidents"],
            hovertemplate=(
                "%{y}<br>%{x:,} bicycle-involved accidents"
                "<br>%{customdata:,} total accidents in district"
                "<extra></extra>"
            ),
        )
    )
    count_figure.add_trace(
        go.Bar(
            y=counts.index,
            x=counts["other_accident_count"],
            name="Other accidents (C)",
            orientation="h",
            marker_color="#D55E00",
            hovertemplate="%{y}<br>%{x:,} other accidents<extra></extra>",
        )
    )
    count_figure.update_layout(
        title="Accident counts by district",
        xaxis_title="Distinct accident reports",
        yaxis_title="District",
        barmode="group",
        bargap=0.18,
    )
    add_note(
        count_figure,
        "Counts are distinct num_expediente reports (one accident each), not person rows. "
        "B is a subset of district total B+C.",
    )
    count_figure.write_html(
        REPORTS_DIR / "rq002_district_accident_counts.html",
        include_plotlyjs=True,
        full_html=True,
        auto_open=False,
    )

    share_rows = counts.sort_values("bicycle_share_percent")
    share_figure = go.Figure(
        go.Bar(
            y=share_rows.index,
            x=share_rows["bicycle_share_percent"],
            orientation="h",
            marker_color="#009E73",
            customdata=share_rows[
                [
                    "bicycle_accident_count",
                    "district_total_accidents",
                    "other_accident_count",
                ]
            ].to_numpy(),
            hovertemplate=(
                "%{y}<br>%{x:.2f}% bicycle-involved"
                "<br>%{customdata[0]:,} / %{customdata[1]:,} accidents"
                "<br>%{customdata[2]:,} other accidents"
                "<extra></extra>"
            ),
        )
    )
    share_figure.update_layout(
        title="Share of each district's accident reports involving a bicycle",
        xaxis_title="Bicycle-involved accident reports / all district accident reports (%)",
        yaxis_title="District",
    )
    add_note(
        share_figure,
        "Numerator: distinct bicycle-involved reports (B). Denominator: all distinct "
        "reports in district (B+C). Each report counted once.",
    )
    share_figure.write_html(
        REPORTS_DIR / "rq002_district_bicycle_share.html",
        include_plotlyjs=True,
        full_html=True,
        auto_open=False,
    )
    return {
        "denominator": "All distinct accident reports in district (B+C)",
        "rows": [
            {
                "district": district,
                "bicycle_accidents_B": int(row["bicycle_accident_count"]),
                "other_accidents_C": int(row["other_accident_count"]),
                "all_accidents_B_plus_C": int(row["district_total_accidents"]),
                "bicycle_share_percent": round(
                    float(row["bicycle_share_percent"]), 4
                ),
            }
            for district, row in counts.iterrows()
        ],
        "highest_bicycle_counts": [
            {
                "district": district,
                "count": int(row["bicycle_accident_count"]),
            }
            for district, row in counts.head(5).iterrows()
        ],
        "highest_bicycle_shares": [
            {
                "district": district,
                "bicycle_accidents": int(row["bicycle_accident_count"]),
                "all_accidents": int(row["district_total_accidents"]),
                "share_percent": round(float(row["bicycle_share_percent"]), 2),
            }
            for district, row in counts.sort_values(
                "bicycle_share_percent", ascending=False
            ).head(5).iterrows()
        ],
    }


def main() -> None:
    REPORTS_DIR.mkdir(exist_ok=True)
    accidents = load_accident_records()
    denominators = group_denominators(accidents)
    if sum(denominators.values()) != int(accidents["num_expediente"].nunique()):
        raise AssertionError("Group denominators do not cover unique accident reports.")

    summary = {
        "unit": "one distinct accident report (num_expediente)",
        "group_definitions": {
            "A": (
                "Cyclists: person rows with bicycle or EPAC vehicle type; not used "
                "for RQ-001 or RQ-002 because these questions concern accidents."
            ),
            "B": (
                "Bicycle-involved accidents: distinct reports identified through "
                "membership in the bicycle file."
            ),
            "C": (
                "Other accidents: distinct general-file reports not in the bicycle file."
            ),
        },
        "denominators": denominators,
        "rq001": {
            "groups_used": ["B", "C"],
            "reason": (
                "RQ-001 asks when bicycle accidents occur versus non-bicycle "
                "accidents. Use distinct report IDs, not the bicycle file's cyclist "
                "person records, so each accident has equal weight."
            ),
        },
        "rq002": {
            "groups_used": ["B", "C"],
            "reason": (
                "RQ-002 asks for accident counts and the share of each district's "
                "accidents involving bicycles. Numerator is B; district denominator "
                "is B+C, counting distinct report IDs."
            ),
        },
        "rq001_distributions": {},
    }
    summary["rq001_distributions"]["hour"] = temporal_distribution(
        accidents,
        "analysis_hour",
        list(range(24)),
        None,
        "Accident reports by hour of day",
        "Hour of day (local time, 0–23)",
        "rq001_hour.html",
        "Within-group percentages; one distinct report per accident. "
        "The denominator for each trace is shown in its legend.",
    )
    summary["rq001_distributions"]["weekday"] = temporal_distribution(
        accidents,
        "analysis_weekday",
        WEEKDAYS,
        None,
        "Accident reports by weekday",
        "Weekday",
        "rq001_weekday.html",
        "Within-group percentages; one distinct report per accident. "
        "The denominator for each trace is shown in its legend.",
    )
    observed_months = sorted(
        accidents["analysis_month"].dropna().astype(int).unique().tolist()
    )
    summary["rq001_distributions"]["month"] = temporal_distribution(
        accidents,
        "analysis_month",
        observed_months,
        MONTH_LABELS,
        "Accident reports by month (January–August 2026)",
        "Month (coverage ends 31 August 2026)",
        "rq001_month.html",
        "Within-group percentages; one distinct report per accident. 2026 coverage "
        "is partial; no September–December observations are included.",
    )
    summary["rq002_districts"] = district_analysis(accidents)
    SUMMARY_PATH.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

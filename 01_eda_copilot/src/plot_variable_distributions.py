from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "processed" / "traffic_accidents_working.csv"
REPORTS_DIR = ROOT / "reports"

GROUPS = [
    ("Bicycle-involved accidents (all people)", True, "#0072B2"),
    ("Other accidents", False, "#D55E00"),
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


def load_working_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Working dataset not found at {DATA_PATH}. "
            "Run src/prepare_working_dataset.py first."
        )
    return pd.read_csv(
        DATA_PATH,
        sep=";",
        encoding="utf-8-sig",
        decimal=",",
        dtype={"num_expediente": "string"},
    )


def discrete_histogram(
    df: pd.DataFrame,
    column: str,
    categories: list,
    title: str,
    x_title: str,
    file_name: str,
    labels: dict | None = None,
    note: str | None = None,
) -> dict:
    figure = go.Figure()
    summary = {}
    for label, group_value, color in GROUPS:
        values = df.loc[df["is_bicycle_accident"].eq(group_value), column]
        counts = values.value_counts(dropna=True).reindex(categories, fill_value=0)
        total = int(values.notna().sum())
        percentages = (counts / total * 100) if total else counts.astype(float)
        x_values = [labels.get(value, value) if labels else value for value in categories]
        figure.add_trace(
            go.Bar(
                x=x_values,
                y=percentages.tolist(),
                name=label,
                marker_color=color,
                customdata=counts.to_numpy(),
                hovertemplate=(
                    "%{x}<br>%{y:.1f}% of group"
                    "<br>%{customdata:,} person records<extra>%{fullData.name}</extra>"
                ),
            )
        )
        summary[label] = {
            "valid_rows": total,
            "missing_rows": int(values.isna().sum()),
            "counts": {str(cat): int(counts.loc[cat]) for cat in categories},
            "top_categories": [
                {
                    "category": str(cat),
                    "count": int(counts.loc[cat]),
                    "share_percent": round(
                        float(percentages.loc[cat]), 2
                    ) if total else 0.0,
                }
                for cat in counts.sort_values(ascending=False).head(3).index
            ],
        }

    figure.update_layout(
        title=title,
        xaxis_title=x_title,
        yaxis_title="Share of non-missing person records within group (%)",
        barmode="group",
        bargap=0.15,
        template="plotly_white",
        legend_title_text="Comparison group",
        annotations=[
            {
                "text": (
                    "Percentages are within group. Unit: person record, not accident; "
                    "no exposure normalization. Exact duplicate rows are retained."
                    + (f" {note}" if note else "")
                ),
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": -0.25,
                "showarrow": False,
                "align": "left",
            }
        ],
        margin={"b": 105},
    )
    figure.write_html(
        REPORTS_DIR / file_name,
        include_plotlyjs=True,
        full_html=True,
        auto_open=False,
    )
    return summary


def coordinate_histogram(
    df: pd.DataFrame, column: str, axis_name: str, file_name: str
) -> dict:
    bin_width = 500.0
    coordinate_x = pd.to_numeric(df["coordenada_x_utm"], errors="coerce")
    coordinate_y = pd.to_numeric(df["coordenada_y_utm"], errors="coerce")
    valid_coordinate_pair = (
        coordinate_x.gt(0) & coordinate_y.gt(0)
    )
    valid_values = pd.to_numeric(df[column], errors="coerce")
    valid_values = valid_values.loc[valid_coordinate_pair].dropna()
    if valid_values.empty:
        raise ValueError(f"No valid numeric values found in {column}.")
    bin_start = np.floor(valid_values.min() / bin_width) * bin_width
    bin_end = np.ceil(valid_values.max() / bin_width) * bin_width
    edges = np.arange(bin_start, bin_end + bin_width, bin_width)
    if len(edges) < 2:
        edges = np.array([bin_start, bin_start + bin_width])
    centers = (edges[:-1] + edges[1:]) / 2
    labels = [f"{left:,.0f}–{right:,.0f}" for left, right in zip(edges[:-1], edges[1:])]

    figure = go.Figure()
    summary = {}
    for group_label, group_value, color in GROUPS:
        mask = df["is_bicycle_accident"].eq(group_value) & valid_coordinate_pair
        values = pd.to_numeric(df.loc[mask, column], errors="coerce").dropna()
        counts, _ = np.histogram(values, bins=edges)
        total = int(counts.sum())
        percentages = counts / total * 100 if total else counts.astype(float)
        figure.add_trace(
            go.Bar(
                x=centers,
                y=percentages,
                name=group_label,
                marker_color=color,
                opacity=0.65,
                customdata=np.column_stack([counts, labels]),
                hovertemplate=(
                    "%{customdata[1]} m<br>%{y:.2f}% of group"
                    "<br>%{customdata[0]:,} person records"
                    "<extra>%{fullData.name}</extra>"
                ),
            )
        )
        summary[group_label] = {
            "valid_rows": total,
            "excluded_missing_coordinate_pairs": int(
                (
                    df["is_bicycle_accident"].eq(group_value)
                    & (coordinate_x.isna() | coordinate_y.isna())
                ).sum()
            ),
            "excluded_nonpositive_coordinate_pairs": int(
                (
                    df["is_bicycle_accident"].eq(group_value)
                    & ~valid_coordinate_pair
                    & coordinate_x.notna()
                    & coordinate_y.notna()
                ).sum()
            ),
            "minimum": float(values.min()) if total else None,
            "median": float(values.median()) if total else None,
            "maximum": float(values.max()) if total else None,
            "most_populated_bins": [
                {
                    "interval_m": labels[index],
                    "count": int(counts[index]),
                    "share_percent": round(float(percentages[index]), 2),
                }
                for index in np.argsort(counts)[::-1][:3]
            ],
        }

    figure.update_layout(
        title=f"Distribution of UTM {axis_name} coordinate",
        xaxis_title=f"UTM {axis_name} coordinate (metres; 500 m bins)",
        yaxis_title="Share of valid person records within group (%)",
        barmode="overlay",
        template="plotly_white",
        legend_title_text="Comparison group",
        annotations=[
            {
                "text": (
                    "500 m bins; percentages are within group. This one-dimensional "
                    "histogram is not a map. Missing and non-positive coordinate pairs "
                    "are excluded. Unit: person record; exact duplicates retained."
                ),
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": -0.25,
                "showarrow": False,
                "align": "left",
            }
        ],
        margin={"b": 105},
    )
    figure.write_html(
        REPORTS_DIR / file_name,
        include_plotlyjs=True,
        full_html=True,
        auto_open=False,
    )
    return summary


def main() -> None:
    REPORTS_DIR.mkdir(exist_ok=True)
    df = load_working_data()
    if not {"is_bicycle_accident", "hour", "weekday", "month"}.issubset(df.columns):
        raise ValueError("Working dataset lacks required derived variables.")
    df["is_bicycle_accident"] = df["is_bicycle_accident"].astype(bool)

    results = {
        "dataset_rows": int(len(df)),
        "groups": {
            label: int(df["is_bicycle_accident"].eq(value).sum())
            for label, value, _ in GROUPS
        },
        "figures": {},
    }
    results["figures"]["hour"] = discrete_histogram(
        df,
        "hour",
        list(range(24)),
        title="Accident-involved person records by hour",
        x_title="Hour of day (local time, 0–23)",
        file_name="hour_distribution.html",
    )
    results["figures"]["weekday"] = discrete_histogram(
        df,
        "weekday",
        WEEKDAYS,
        title="Accident-involved person records by weekday",
        x_title="Weekday",
        file_name="weekday_distribution.html",
    )
    observed_months = sorted(
        pd.to_numeric(df["month"], errors="coerce").dropna().astype(int).unique()
    )
    results["figures"]["month"] = discrete_histogram(
        df,
        "month",
        observed_months,
        labels=MONTH_LABELS,
        title="Accident-involved person records by month (January–August 2026)",
        x_title="Month (coverage ends 31 August 2026)",
        file_name="month_distribution.html",
        note="The 2026 calendar year is incomplete.",
    )
    results["figures"]["utm_x"] = coordinate_histogram(
        df, "coordenada_x_utm", "X", "utm_x_distribution.html"
    )
    results["figures"]["utm_y"] = coordinate_histogram(
        df, "coordenada_y_utm", "Y", "utm_y_distribution.html"
    )

    output = REPORTS_DIR / "variable_distribution_summary.json"
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

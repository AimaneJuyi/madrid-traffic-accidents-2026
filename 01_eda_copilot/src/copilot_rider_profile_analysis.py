from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "processed" / "traffic_accidents_working.csv"
OUT_DIR = ROOT / "reports" / "copilot"
OUT_DIR.mkdir(parents=True, exist_ok=True)

GROUPS = ("A", "C")
PROFILE_VARIABLES = ("rango_edad", "sexo", "tipo_persona")
SMALL_CATEGORY_THRESHOLD = 10
MISSING_LABEL = "Missing"
UNKNOWN_LABEL = "Desconocido"
OTHER_LABEL = "Other/rare"


def load_data() -> pd.DataFrame:
    df = pd.read_csv(
        DATA_PATH,
        sep=";",
        encoding="utf-8-sig",
        decimal=",",
        dtype={"num_expediente": "string"},
    )
    required = {*PROFILE_VARIABLES, "is_cyclist", "is_bicycle_accident"}
    missing_columns = required.difference(df.columns)
    if missing_columns:
        raise ValueError(f"Working dataset is missing required columns: {sorted(missing_columns)}")

    for column in ("is_bicycle_accident", "is_cyclist"):
        if not pd.api.types.is_bool_dtype(df[column]):
            normalized = df[column].astype("string").str.strip().str.lower()
            parsed = normalized.map({"true": True, "false": False})
            if parsed.isna().any():
                raise ValueError(f"{column} contains unexpected boolean values.")
            df[column] = parsed
    return df


def group_frames(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    return {
        "A": df[df["is_cyclist"]].copy(),
        "C": df[~df["is_bicycle_accident"]].copy(),
    }


def normalize_categories(series: pd.Series) -> pd.Series:
    values = series.astype("string").str.strip()
    return values.mask(values.isna() | values.eq(""), MISSING_LABEL).astype(str)


def age_sort_key(category: str) -> tuple[int, int, str]:
    if category == UNKNOWN_LABEL:
        return (2, 0, category)
    if category == OTHER_LABEL:
        return (3, 0, category)
    if category == MISSING_LABEL:
        return (1, 0, category)
    numbers = [int(value) for value in re.findall(r"\d+", category)]
    return (0, numbers[0] if numbers else 10000, category)


def build_profile_summary(groups: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, dict]:
    rows: list[dict] = []
    summary: dict = {
        "dataset": str(DATA_PATH.relative_to(ROOT)),
        "unit": "person record",
        "group_definitions": {
            "A": "is_cyclist == True",
            "C": "is_bicycle_accident == False",
        },
        "denominators": {group: int(len(frame)) for group, frame in groups.items()},
        "small_category_threshold": SMALL_CATEGORY_THRESHOLD,
        "small_category_policy": (
            "Within each variable and group, categories with fewer than 10 records "
            "are combined as Other/rare, except Desconocido and Missing, which remain separate."
        ),
        "variables": {},
    }

    for variable in PROFILE_VARIABLES:
        summary["variables"][variable] = {}
        for group, frame in groups.items():
            denominator = int(len(frame))
            categories = normalize_categories(frame[variable])
            raw_counts = categories.value_counts(dropna=False)
            rare_categories = sorted(
                category
                for category, count in raw_counts.items()
                if count < SMALL_CATEGORY_THRESHOLD
                and category not in {UNKNOWN_LABEL, MISSING_LABEL}
            )
            displayed = categories.where(~categories.isin(rare_categories), OTHER_LABEL)
            counts = displayed.value_counts(dropna=False)

            summary["variables"][variable][group] = {
                "denominator": denominator,
                "missing_count": int(raw_counts.get(MISSING_LABEL, 0)),
                "unknown_count": int(raw_counts.get(UNKNOWN_LABEL, 0)),
                "merged_categories": {
                    category: int(raw_counts[category]) for category in rare_categories
                },
                "categories": {},
            }
            for category, count in counts.items():
                count = int(count)
                share = round(count / denominator * 100, 2) if denominator else 0.0
                summary["variables"][variable][group]["categories"][category] = {
                    "count": count,
                    "within_group_share_pct": share,
                    "denominator": denominator,
                }
                rows.append(
                    {
                        "variable": variable,
                        "group": group,
                        "category": category,
                        "count": count,
                        "within_group_share_pct": share,
                        "denominator": denominator,
                    }
                )

    return pd.DataFrame(rows), summary


def write_profile_charts(table: pd.DataFrame) -> None:
    denominators = (
        table[["group", "denominator"]]
        .drop_duplicates()
        .set_index("group")["denominator"]
        .to_dict()
    )
    for variable in PROFILE_VARIABLES:
        variable_table = table[table["variable"] == variable].copy()
        categories = variable_table["category"].unique().tolist()
        if variable == "rango_edad":
            categories.sort(key=age_sort_key)
        else:
            priority = {UNKNOWN_LABEL: 2, MISSING_LABEL: 3, OTHER_LABEL: 4}
            categories.sort(key=lambda category: (priority.get(category, 0), category))

        fig = go.Figure()
        for group in GROUPS:
            group_table = variable_table[variable_table["group"] == group].set_index("category")
            group_table = group_table.reindex(categories)
            group_color = "#2a6f97" if group == "A" else "#e07a5f"
            marker_colors = [
                "#9e9e9e" if variable == "rango_edad" and category == UNKNOWN_LABEL else group_color
                for category in categories
            ]
            fig.add_trace(
                go.Bar(
                    x=group_table["within_group_share_pct"],
                    y=categories,
                    orientation="h",
                    name=(
                        f"Cyclists (A), n={denominators[group]:,}"
                        if group == "A"
                        else f"Other accidents (C), n={denominators[group]:,}"
                    ),
                    marker_color=marker_colors,
                    customdata=group_table[["count", "denominator"]].fillna(0).to_numpy(),
                    hovertemplate=(
                        "%{y}<br>Within-group share: %{x:.2f}%"
                        "<br>Count: %{customdata[0]:,.0f}"
                        "<br>Group denominator: %{customdata[1]:,.0f}<extra>"
                        f"Group {group}</extra>"
                    ),
                )
            )

        fig.update_layout(
            title=f"{variable} profile: Group A vs Group C (person records)",
            xaxis_title="Share within group (%)",
            yaxis_title=variable,
            yaxis={"categoryorder": "array", "categoryarray": categories, "autorange": "reversed"},
            barmode="group",
            template="plotly_white",
            legend_title_text="Group (person records)",
            height=max(520, len(categories) * 34 + 170),
            annotations=[
                {
                    "text": (
                        "Unit: person record; shares use each group's full denominator.<br>"
                        "Desconocido and missing are separate; categories with fewer than "
                        f"{SMALL_CATEGORY_THRESHOLD} records are combined as Other/rare."
                        + (
                            "<br>In the age chart, Group A Other/rare combines age ranges "
                            "with fewer than 10 records."
                            if variable == "rango_edad"
                            else ""
                        )
                    ),
                    "xref": "paper",
                    "yref": "paper",
                    "x": 0,
                    "y": -0.28,
                    "showarrow": False,
                    "align": "left",
                }
            ],
            margin={"l": 190, "b": 160},
        )
        fig.write_html(
            OUT_DIR / f"copilot_rider_profile_{variable}.html",
            include_plotlyjs=True,
            full_html=True,
        )


def main() -> None:
    df = load_data()
    groups = group_frames(df)
    table, summary = build_profile_summary(groups)

    table.to_csv(OUT_DIR / "copilot_rider_profile_summary.csv", index=False)
    with (OUT_DIR / "copilot_rider_profile_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)
    write_profile_charts(table)

    print(f"Unit: {summary['unit']}")
    print(f"Denominators: {summary['denominators']}")
    print(f"Small-category threshold: fewer than {SMALL_CATEGORY_THRESHOLD} records")
    print(f"Saved rider-profile outputs to: {OUT_DIR}")
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()

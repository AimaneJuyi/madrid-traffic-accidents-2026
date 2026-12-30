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

GROUPS = ("A", "B_minus_A")
GROUP_LABELS = {
    "A": "Cyclists (A)",
    "B_minus_A": "Other participants in bicycle-involved accidents (B−A)",
}
GROUP_COLORS = {"A": "#2a6f97", "B_minus_A": "#e07a5f"}
PROFILE_VARIABLES = ("tipo_persona", "rango_edad", "sexo")
SMALL_CATEGORY_THRESHOLD = 10
MISSING_LABEL = "Missing"
UNKNOWN_LABEL = "Desconocido"
OTHER_LABEL = "Other/rare"
SEVERITY_ORDER = [
    "Sin asistencia sanitaria",
    "Asistencia sanitaria sólo en el lugar del accidente",
    "Asistencia sanitaria inmediata en centro de salud o mutua",
    "Asistencia sanitaria ambulatoria con posterioridad",
    "Atención en urgencias sin posterior ingreso",
    "Ingreso inferior o igual a 24 horas",
    "Ingreso superior a 24 horas",
    "Fallecido 24 horas",
]


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Working dataset not found: {DATA_PATH}")
    df = pd.read_csv(
        DATA_PATH,
        sep=";",
        encoding="utf-8-sig",
        decimal=",",
        dtype={"num_expediente": "string"},
    )
    required = {
        *PROFILE_VARIABLES,
        "lesividad",
        "cod_lesividad",
        "is_cyclist",
        "is_bicycle_accident",
    }
    missing_columns = required.difference(df.columns)
    if missing_columns:
        raise ValueError(f"Working dataset is missing columns: {sorted(missing_columns)}")

    for column in ("is_cyclist", "is_bicycle_accident"):
        if df[column].isna().any():
            raise ValueError(f"{column} contains missing values.")
        if not pd.api.types.is_bool_dtype(df[column]):
            normalized = df[column].astype("string").str.strip().str.lower()
            parsed = normalized.map({"true": True, "false": False})
            if parsed.isna().any():
                raise ValueError(f"{column} contains values other than true/false.")
            df[column] = parsed
    if (df["is_cyclist"] & ~df["is_bicycle_accident"]).any():
        raise ValueError("Cyclist records must belong to bicycle-involved accidents.")

    severity = df["lesividad"].astype("string").str.strip()
    df["analysis_severity"] = severity.mask(severity.eq(""))
    label_missing = df["analysis_severity"].isna()
    code_missing = df["cod_lesividad"].isna()
    if not label_missing.equals(code_missing):
        raise ValueError(
            "Missingness in lesividad and cod_lesividad does not match; "
            "review severity completeness before analysis."
        )
    return df


def get_groups(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    return {
        "A": df[df["is_cyclist"]].copy(),
        "B_minus_A": df[df["is_bicycle_accident"] & ~df["is_cyclist"]].copy(),
    }


def normalize_categories(series: pd.Series) -> pd.Series:
    values = series.astype("string").str.strip()
    return values.mask(values.isna() | values.eq(""), MISSING_LABEL).astype(str)


def merge_small_categories(
    categories: pd.Series,
) -> tuple[pd.Series, dict[str, int]]:
    raw_counts = categories.value_counts(dropna=False)
    rare = {
        category: int(count)
        for category, count in raw_counts.items()
        if count < SMALL_CATEGORY_THRESHOLD
        and category not in {UNKNOWN_LABEL, MISSING_LABEL}
    }
    merged = categories.where(~categories.isin(rare), OTHER_LABEL)
    return merged, rare


def sort_category_key(category: str, variable: str) -> tuple:
    if category == MISSING_LABEL:
        return (3, 0, category)
    if category == UNKNOWN_LABEL:
        return (2, 0, category)
    if category == OTHER_LABEL:
        return (4, 0, category)
    if variable == "rango_edad":
        numbers = [int(value) for value in re.findall(r"\d+", category)]
        return (0, numbers[0] if numbers else 10000, category)
    rare_note = (
        f"Categories with fewer than {SMALL_CATEGORY_THRESHOLD} records per group "
        "are combined<br>as Other/rare."
    )
    if variable == "lesividad":
        try:
            return (0, SEVERITY_ORDER.index(category), category)
        except ValueError:
            return (1, 0, category)
    return (0, 0, category)


def build_summaries(groups: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, dict]:
    rows: list[dict] = []
    summary: dict = {
        "dataset": str(DATA_PATH.relative_to(ROOT)),
        "unit": "person record",
        "groups": {
            "A": "Cyclist person records (is_cyclist == True).",
            "B_minus_A": (
                "Person records in bicycle-involved accidents that are not flagged "
                "as cyclist records (is_bicycle_accident == True and is_cyclist == False)."
            ),
        },
        "denominators": {group: int(len(frame)) for group, frame in groups.items()},
        "small_category_threshold": SMALL_CATEGORY_THRESHOLD,
        "small_category_policy": (
            "Within each variable and group, categories with fewer than 10 records "
            "are combined as Other/rare; Missing and Desconocido remain distinct."
        ),
        "severity_missingness": {},
        "variables": {},
    }

    for group, frame in groups.items():
        n_total = int(len(frame))
        missing_count = int(frame["analysis_severity"].isna().sum())
        summary["severity_missingness"][group] = {
            "group_label": GROUP_LABELS[group],
            "group_denominator": n_total,
            "missing_severity": missing_count,
            "missing_share_pct": round(missing_count / n_total * 100, 2) if n_total else 0.0,
            "recorded_severity_denominator": n_total - missing_count,
        }

    for variable in PROFILE_VARIABLES:
        summary["variables"][variable] = {}
        for group, frame in groups.items():
            denominator = int(len(frame))
            categories = normalize_categories(frame[variable])
            displayed, rare = merge_small_categories(categories)
            counts = displayed.value_counts(dropna=False)
            summary["variables"][variable][group] = {
                "group_denominator": denominator,
                "share_denominator": denominator,
                "missing_count": int(categories.eq(MISSING_LABEL).sum()),
                "unknown_count": int(categories.eq(UNKNOWN_LABEL).sum()),
                "merged_categories": rare,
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
                        "group_label": GROUP_LABELS[group],
                        "category": category,
                        "count": count,
                        "within_group_share_pct": share,
                        "denominator_type": "all group person records",
                        "denominator": denominator,
                    }
                )

    severity_variable = "lesividad"
    summary["variables"][severity_variable] = {}
    for group, frame in groups.items():
        observed = frame["analysis_severity"].dropna().astype(str)
        denominator = int(len(observed))
        categories = normalize_categories(observed)
        displayed, rare = merge_small_categories(categories)
        counts = displayed.value_counts(dropna=False)
        summary["variables"][severity_variable][group] = {
            "group_denominator": int(len(frame)),
            "share_denominator": denominator,
            "missing_count": int(frame["analysis_severity"].isna().sum()),
            "unknown_count": 0,
            "merged_categories": rare,
            "categories": {},
        }
        for category, count in counts.items():
            count = int(count)
            share = round(count / denominator * 100, 2) if denominator else 0.0
            summary["variables"][severity_variable][group]["categories"][category] = {
                "count": count,
                "within_group_share_pct": share,
                "denominator": denominator,
            }
            rows.append(
                {
                    "variable": severity_variable,
                    "group": group,
                    "group_label": GROUP_LABELS[group],
                    "category": category,
                    "count": count,
                    "within_group_share_pct": share,
                    "denominator_type": "group person records with recorded severity",
                    "denominator": denominator,
                }
            )
    return pd.DataFrame(rows), summary


def make_chart(table: pd.DataFrame, variable: str, summary: dict) -> None:
    variable_table = table[table["variable"] == variable].copy()
    categories = variable_table["category"].unique().tolist()
    categories.sort(key=lambda category: sort_category_key(category, variable))
    fig = go.Figure()

    for group in GROUPS:
        subset = variable_table[variable_table["group"] == group].set_index("category")
        subset = subset.reindex(categories)
        denominator = int(
            summary["variables"][variable][group]["share_denominator"]
        )
        denominator_label = (
            f"{GROUP_LABELS[group]}, severity recorded n={denominator:,}"
            if variable == "lesividad"
            else f"{GROUP_LABELS[group]}, n={denominator:,}"
        )
        fig.add_trace(
            go.Bar(
                x=subset["within_group_share_pct"],
                y=categories,
                orientation="h",
                name=denominator_label,
                marker_color=GROUP_COLORS[group],
                customdata=subset[["count", "denominator"]].fillna(0).to_numpy(),
                hovertemplate=(
                    "%{y}<br>Within-group share: %{x:.2f}%"
                    "<br>Count: %{customdata[0]:,.0f}"
                    "<br>Share denominator: %{customdata[1]:,.0f}<extra>"
                    f"{GROUP_LABELS[group]}</extra>"
                ),
            )
        )

    rare_note = (
        f"Categories with fewer than {SMALL_CATEGORY_THRESHOLD} records per group "
        "are combined<br>as Other/rare."
    )
    if variable == "lesividad":
        missing_note = "Severity missingness is reported separately."
        for group in GROUPS:
            missing = summary["severity_missingness"][group]
            missing_note += (
                f"<br>{GROUP_LABELS[group]}: {missing['missing_severity']:,} missing of "
                f"{missing['group_denominator']:,} "
                f"({missing['missing_share_pct']:.2f}%)."
            )
        denominator_note = (
            "Shares use records with severity recorded. Categories are not ordered by severity."
        )
        rare_note += (
            "<br>In B−A, Other/rare combines severity categories with fewer than"
            f"<br>{SMALL_CATEGORY_THRESHOLD} records."
        )
    else:
        missing_note = "Missing and Desconocido are separate categories."
        denominator_note = "Shares use the full person-record denominator for each group."

    fig.update_layout(
        title=f"{variable} comparison: cyclists vs other participants in bicycle-involved accidents",
        xaxis_title={"text": "Within-group share (%)", "standoff": 18},
        yaxis_title=variable,
        yaxis={"categoryorder": "array", "categoryarray": categories, "autorange": "reversed"},
        barmode="group",
        template="plotly_white",
        legend_title_text="Group",
        height=max(700, len(categories) * 36 + 380),
        margin={"l": 260, "b": 400},
        annotations=[
            {
                "text": f"Unit: person record. {denominator_note}<br>{missing_note}<br>{rare_note}",
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": -0.48,
                "showarrow": False,
                "align": "left",
            }
        ],
    )
    fig.write_html(
        OUT_DIR / f"copilot_prop004_{variable}.html",
        include_plotlyjs=True,
        full_html=True,
    )


def main() -> None:
    df = load_data()
    groups = get_groups(df)
    table, summary = build_summaries(groups)
    for group, frame in groups.items():
        summary["denominators"][group] = int(len(frame))
    summary["partition_checks"] = {
        "cyclists_are_within_bicycle_involved_reports": True,
        "A_plus_B_minus_A_equals_all_bicycle_involved_person_records": (
            len(groups["A"]) + len(groups["B_minus_A"])
            == int(df["is_bicycle_accident"].sum())
        ),
    }
    if not all(summary["partition_checks"].values()):
        raise ValueError("A and B-minus-A do not partition bicycle-involved person records.")

    table.to_csv(
        OUT_DIR / "copilot_prop004_participant_comparison.csv",
        index=False,
        encoding="utf-8-sig",
        float_format="%.2f",
    )
    with (OUT_DIR / "copilot_prop004_participant_comparison.json").open(
        "w", encoding="utf-8"
    ) as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)
    for variable in (*PROFILE_VARIABLES, "lesividad"):
        make_chart(table, variable, summary)

    print(f"Unit: {summary['unit']}")
    print(f"Group denominators: {summary['denominators']}")
    print(
        "Severity missingness: "
        + json.dumps(summary["severity_missingness"], ensure_ascii=True)
    )
    print(f"Categories under {SMALL_CATEGORY_THRESHOLD}: merged as {OTHER_LABEL}")
    print(f"Saved PROP-004 outputs to: {OUT_DIR}")


if __name__ == "__main__":
    main()

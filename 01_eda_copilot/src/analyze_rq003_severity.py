from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "processed" / "traffic_accidents_working.csv"
REPORTS_DIR = ROOT / "reports"
SUMMARY_PATH = REPORTS_DIR / "rq003_severity_summary.json"
DETAILS_PATH = REPORTS_DIR / "rq003_severity_distributions.csv"

GROUPS = {
    "A": ("Cyclists (A)", "#0072B2"),
    "B": ("People in bicycle-involved accidents (B)", "#009E73"),
    "C": ("People in other accidents (C)", "#D55E00"),
}
CONTRASTS = [
    ("A_vs_C", ["A", "C"], "Injury-severity profile: cyclists (A) vs other accidents (C)"),
    (
        "B_vs_C",
        ["B", "C"],
        "Injury-severity profile: bicycle-involved accidents (B) vs other accidents (C)",
    ),
]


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
        "is_cyclist",
        "is_bicycle_accident",
        "cod_lesividad",
        "lesividad",
    }
    missing = required - set(people.columns)
    if missing:
        raise ValueError(f"Working dataset is missing columns: {sorted(missing)}")

    for column in ("is_cyclist", "is_bicycle_accident"):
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

    severity = people["lesividad"].astype("string").str.strip()
    people["analysis_severity"] = severity.mask(severity.eq(""))
    label_missing = people["analysis_severity"].isna()
    code_missing = people["cod_lesividad"].isna()
    if not label_missing.equals(code_missing):
        raise ValueError(
            "Missingness in lesividad and cod_lesividad does not match; "
            "review severity completeness before analysis."
        )
    return people


def group_mask(people: pd.DataFrame, group: str) -> pd.Series:
    if group == "A":
        return people["is_cyclist"]
    if group == "B":
        return people["is_bicycle_accident"]
    if group == "C":
        return ~people["is_bicycle_accident"]
    raise ValueError(f"Unknown group: {group}")


def summarize_groups(people: pd.DataFrame, categories: list[str]) -> dict:
    result = {}
    for group, (label, _) in GROUPS.items():
        rows = people.loc[group_mask(people, group), "analysis_severity"]
        missing_count = int(rows.isna().sum())
        total = int(len(rows))
        observed = rows.dropna()
        denominator = int(len(observed))
        counts = observed.value_counts().reindex(categories, fill_value=0)
        result[group] = {
            "label": label,
            "person_records": total,
            "missing_severity": missing_count,
            "missing_severity_percent": round(missing_count / total * 100, 4)
            if total
            else 0.0,
            "severity_recorded_denominator": denominator,
            "severity_counts": {
                category: int(counts.loc[category]) for category in categories
            },
            "severity_shares_percent": {
                category: round(float(counts.loc[category] / denominator * 100), 4)
                if denominator
                else 0.0
                for category in categories
            },
        }
    return result


def write_detail_csv(groups: dict, categories: list[str]) -> None:
    rows = []
    for contrast_name, group_ids, _ in CONTRASTS:
        for group in group_ids:
            info = groups[group]
            for category in categories:
                rows.append(
                    {
                        "contrast": contrast_name,
                        "group": group,
                        "group_label": info["label"],
                        "person_records": info["person_records"],
                        "missing_severity": info["missing_severity"],
                        "missing_severity_percent": info[
                            "missing_severity_percent"
                        ],
                        "severity_recorded_denominator": info[
                            "severity_recorded_denominator"
                        ],
                        "severity_category": category,
                        "category_count": info["severity_counts"][category],
                        "category_share_percent": info["severity_shares_percent"][
                            category
                        ],
                    }
                )
    pd.DataFrame(rows).to_csv(
        DETAILS_PATH, index=False, encoding="utf-8-sig", float_format="%.4f"
    )


def make_chart(
    groups: dict,
    categories: list[str],
    contrast_name: str,
    group_ids: list[str],
    title: str,
) -> None:
    figure = go.Figure()
    for group in group_ids:
        label, color = GROUPS[group]
        info = groups[group]
        counts = [info["severity_counts"][category] for category in categories]
        shares = [info["severity_shares_percent"][category] for category in categories]
        figure.add_trace(
            go.Bar(
                y=categories,
                x=shares,
                name=(
                    f"{label} (severity recorded n="
                    f"{info['severity_recorded_denominator']:,})"
                ),
                orientation="h",
                marker_color=color,
                customdata=counts,
                hovertemplate=(
                    "%{y}<br>%{x:.2f}% of records with severity reported"
                    "<br>%{customdata:,} person records"
                    "<extra>%{fullData.name}</extra>"
                ),
            )
        )

    contrast_groups = " and ".join(group_ids)
    note = (
        "Unit: person record. Bars use only records with injury severity recorded; "
        "missing values are excluded from category-share denominators and reported "
        "in rq003_severity_summary.json. Category order is alphabetical, not an "
        "ordinal severity scale. Source: processed working dataset; original data "
        "files were not modified."
    )
    figure.update_layout(
        title=title,
        xaxis_title="Share among records with severity reported (%)",
        yaxis_title="Recorded injury-severity category",
        barmode="group",
        bargap=0.2,
        template="plotly_white",
        legend_title_text="Group and valid denominator",
        height=max(620, len(categories) * 62 + 190),
        margin={"l": 440, "b": 135},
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
        meta={"contrast": contrast_name, "groups": contrast_groups},
    )
    figure.write_html(
        REPORTS_DIR / f"rq003_severity_{contrast_name.lower()}.html",
        include_plotlyjs=True,
        full_html=True,
        auto_open=False,
    )


def main() -> None:
    REPORTS_DIR.mkdir(exist_ok=True)
    people = load_people()
    categories = sorted(
        people["analysis_severity"].dropna().unique().tolist(),
        key=str.casefold,
    )
    groups = summarize_groups(people, categories)

    if groups["A"]["person_records"] != (
        groups["A"]["severity_recorded_denominator"] + groups["A"]["missing_severity"]
    ):
        raise AssertionError("Group A records do not reconcile.")
    if groups["B"]["person_records"] != (
        groups["B"]["severity_recorded_denominator"] + groups["B"]["missing_severity"]
    ):
        raise AssertionError("Group B records do not reconcile.")
    if groups["C"]["person_records"] != (
        groups["C"]["severity_recorded_denominator"] + groups["C"]["missing_severity"]
    ):
        raise AssertionError("Group C records do not reconcile.")

    write_detail_csv(groups, categories)
    for contrast_name, group_ids, title in CONTRASTS:
        make_chart(groups, categories, contrast_name, group_ids, title)

    summary = {
        "unit": "one person record from the general traffic-accident file",
        "input": {
            "path": str(DATA_PATH.relative_to(ROOT)),
            "sha256": hashlib.sha256(DATA_PATH.read_bytes()).hexdigest(),
            "person_records": int(len(people)),
        },
        "group_definitions": {
            "A": "Rows flagged is_cyclist: tipo_vehiculo is bicycle or EPAC.",
            "B": (
                "All general-file person rows whose num_expediente appears in "
                "the bicycle file."
            ),
            "C": (
                "All general-file person rows whose num_expediente does not appear "
                "in the bicycle file."
            ),
        },
        "missingness": {
            "definition": (
                "Severity is missing when lesividad is null or blank; the script "
                "checks that cod_lesividad has matching missingness."
            ),
            "groups": {
                group: {
                    "person_records": info["person_records"],
                    "missing_severity": info["missing_severity"],
                    "missing_severity_percent": info[
                        "missing_severity_percent"
                    ],
                    "severity_recorded_denominator": info[
                        "severity_recorded_denominator"
                    ],
                }
                for group, info in groups.items()
            },
            "potential_bias": (
                "Missing severity is substantially more common in C than in A or B. "
                "If the probability of recording severity is associated with the "
                "severity category or differs for other systematic reasons, the "
                "observed-category shares may not represent all people in that "
                "group. The available fields cannot establish whether missingness "
                "is random, so bias cannot be ruled out."
            ),
        },
        "severity_distributions": groups,
        "chart_method": (
            "Grouped horizontal bars compare within-group percentages among records "
            "with severity recorded. Counts and valid denominators are available "
            "in hover text; category labels are alphabetically ordered to avoid "
            "implying an unverified severity ranking."
        ),
        "artifacts": {
            "A_vs_C": "reports/rq003_severity_a_vs_c.html",
            "B_vs_C": "reports/rq003_severity_b_vs_c.html",
            "details_csv": "reports/rq003_severity_distributions.csv",
        },
    }
    SUMMARY_PATH.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

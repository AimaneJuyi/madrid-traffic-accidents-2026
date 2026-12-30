from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "processed" / "traffic_accidents_working.csv"
OUT_DIR = ROOT / "reports" / "copilot"
OUT_DIR.mkdir(parents=True, exist_ok=True)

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
    df = pd.read_csv(
        DATA_PATH,
        sep=";",
        encoding="utf-8-sig",
        decimal=",",
        dtype={"num_expediente": "string"},
    )
    weather_col = df.columns[8]
    df = df.rename(columns={weather_col: "estado_meteorologico"})
    for column in ("is_bicycle_accident", "is_cyclist"):
        if not pd.api.types.is_bool_dtype(df[column]):
            normalized = df[column].astype("string").str.strip().str.lower()
            parsed = normalized.map({"true": True, "false": False})
            if parsed.isna().any():
                raise ValueError(f"{column} contains unexpected boolean values.")
            df[column] = parsed
    # `weekday` is already present in the working dataset and should be trusted over a
    # freshly derived date value, because the source dates are ISO `YYYY-MM-DD`.
    if "weekday" in df.columns:
        df["day_type"] = df["weekday"].map(
            lambda value: "Weekend" if str(value).strip() in {"Saturday", "Sunday"} else "Weekday"
        )
    else:
        if "fecha" in df.columns:
            df["fecha_dt"] = pd.to_datetime(df["fecha"], format="%Y-%m-%d", errors="coerce")
        else:
            df["fecha_dt"] = pd.NaT
        df["day_type"] = "Weekday"
        if "fecha_dt" in df.columns:
            df.loc[df["fecha_dt"].dt.dayofweek >= 5, "day_type"] = "Weekend"
    if "hora" in df.columns:
        df["hora_dt"] = pd.to_datetime(df["hora"], format="%H:%M:%S", errors="coerce")
    return df


def get_group_frames(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    return {
        "A": df[df["is_cyclist"]].copy(),
        "C": df[~df["is_bicycle_accident"]].copy(),
    }


def make_time_block(row: pd.Timestamp | pd.NaT | int | None) -> str:
    if pd.isna(row):
        return "Missing"
    if isinstance(row, (int, np.integer)):
        hour = int(row)
    else:
        hour = row.hour
    if 0 <= hour < 6:
        return "Night"
    if 6 <= hour < 12:
        return "Morning"
    if 12 <= hour < 18:
        return "Afternoon"
    return "Evening"


def merge_small_labels(series: pd.Series, threshold: int = 10, other_label: str = "Other/rare") -> pd.Series:
    counts = series.fillna("Missing").value_counts()
    keep = counts[counts >= threshold].index.tolist()
    merged = series.fillna("Missing")
    if not isinstance(merged, pd.Series):
        merged = pd.Series(merged)
    if len(keep) < len(counts):
        merged = merged.where(merged.isin(keep), other_label)
    return merged


def summarize_missing_severity(frame: pd.DataFrame, label: str) -> dict:
    n_total = int(len(frame))
    missing = int(frame["lesividad"].isna().sum())
    valid = int(n_total - missing)
    return {
        "group": label,
        "n_total": n_total,
        "severity_missing": missing,
        "severity_missing_pct": round(missing / n_total * 100, 2) if n_total else 0.0,
        "severity_valid": valid,
        "severity_valid_pct": round(valid / n_total * 100, 2) if n_total else 0.0,
    }


def build_severity_context_heatmap(frame: pd.DataFrame, context_var: str, group_label: str) -> dict:
    valid = frame[frame["lesividad"].notna()].copy()
    if valid.empty:
        raise ValueError(f"No severity observations for {group_label} and {context_var}.")

    context_values = valid[context_var].fillna("Missing")
    context_values = merge_small_labels(context_values, threshold=10)
    order = [
        value for value in context_values.value_counts().sort_values(ascending=False).index.tolist()
    ]
    if "Other/rare" in order:
        order = [value for value in order if value != "Other/rare"] + ["Other/rare"]

    severity_counts = valid.groupby(context_values)["lesividad"].value_counts().unstack(fill_value=0)
    severity_counts = severity_counts.reindex(order, fill_value=0)
    severity_counts = severity_counts.reindex(SEVERITY_ORDER, axis=1, fill_value=0)

    totals = severity_counts.sum(axis=1)
    share_table = severity_counts.div(totals, axis=0).mul(100).round(2)
    share_table = share_table.reindex(order)
    share_table = share_table.loc[:, [s for s in SEVERITY_ORDER if s in share_table.columns]]

    missing = frame["lesividad"].isna().sum()
    summary = summarize_missing_severity(frame, group_label)
    return {
        "context_var": context_var,
        "group": group_label,
        "context_order": order,
        "severity_order": share_table.columns.tolist(),
        "share_table": share_table.to_dict(),
        "counts_table": severity_counts.to_dict(),
        "missing_severity": missing,
        "summary": summary,
    }


def write_severity_heatmap(data: dict[str, dict], context_var: str) -> None:
    fig = go.Figure()
    color_scale = [[0.0, "#f7f7f7"], [1.0, "#2a6f97"]]
    for group_key, info in data.items():
        table = pd.DataFrame.from_dict(info["share_table"], orient="index").T
        table = table.reindex(index=info["severity_order"], columns=info["context_order"])
        if table.empty:
            continue
        fig.add_trace(
            go.Heatmap(
                z=table.values,
                x=table.columns.tolist(),
                y=table.index.tolist(),
                name=f"Group {group_key}",
                colorscale=color_scale,
                zmin=0,
                zmax=100,
                hovertemplate=f"Severity: %{{y}}<br>Context: %{{x}}<br>Share: %{{z:.2f}}%<extra>Group {group_key}</extra>",
                showscale=(group_key == "A"),
            )
        )

    fig.update_layout(
        title=f"Severity profile by {context_var} (A vs C, person records)",
        xaxis_title=context_var,
        yaxis_title="Injury severity category",
        template="plotly_white",
        height=max(500, len(data["A"]["severity_order"]) * 44 + 150),
        width=1100,
        annotations=[
            {
                "text": (
                    "Denominator: records with non-missing severity. "
                    "Missing severity is reported separately in the summary; rare context categories were merged into 'Other/rare'."
                ),
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": -0.22,
                "showarrow": False,
                "align": "left",
            }
        ],
    )
    fig.write_html(OUT_DIR / f"copilot_severity_{context_var}.html", include_plotlyjs=True, full_html=True)


def build_time_block_summary(df: pd.DataFrame) -> dict:
    report_level = df.drop_duplicates("num_expediente").copy()
    report_level["time_block"] = pd.to_datetime(
        report_level["hora"], format="%H:%M:%S", errors="coerce"
    ).dt.hour.apply(make_time_block)
    report_level["day_type"] = report_level["weekday"].map(
        lambda value: "Weekend" if str(value).strip() in {"Saturday", "Sunday"} else "Weekday"
    )

    summary = []
    for group_name in ["B", "C"]:
        if group_name == "B":
            subset = report_level[report_level["is_bicycle_accident"]].copy()
        else:
            subset = report_level[~report_level["is_bicycle_accident"]].copy()
        denominator = int(len(subset))
        for block in ["Night", "Morning", "Afternoon", "Evening"]:
            for day_type in ["Weekday", "Weekend"]:
                count = int(
                    ((subset["time_block"] == block) & (subset["day_type"] == day_type)).sum()
                )
                summary.append(
                    {
                        "group": group_name,
                        "time_block": block,
                        "day_type": day_type,
                        "count": count,
                        "within_group_share_pct": round(count / denominator * 100, 2) if denominator else 0.0,
                        "group_n": denominator,
                    }
                )
    return {"rows": summary}


def write_time_block_chart(df: pd.DataFrame) -> None:
    rows = build_time_block_summary(df)["rows"]
    table = pd.DataFrame(rows)
    order = [
        (day_type, block)
        for day_type in ["Weekday", "Weekend"]
        for block in ["Night", "Morning", "Afternoon", "Evening"]
    ]
    categories = [f"{day_type} / {block}" for day_type, block in order]

    fig = go.Figure()
    for group_name in ["B", "C"]:
        group_table = table[table["group"] == group_name].copy()
        group_table["pair"] = group_table["day_type"] + " / " + group_table["time_block"]
        group_table = group_table.set_index("pair").reindex(categories).reset_index()
        fig.add_trace(
            go.Bar(
                x=group_table["pair"],
                y=group_table["within_group_share_pct"],
                name=f"Group {group_name}",
                customdata=group_table["count"],
                hovertemplate=f"%{{x}}<br>Share within group: %{{y:.2f}}%<br>Count: %{{customdata:,}}<extra>Group {group_name}</extra>",
            )
        )

    fig.update_layout(
        title="Time blocks by weekday/weekend: B vs C (distinct accident reports)",
        xaxis_title="Day type / time block",
        yaxis_title="Share within group (%)",
        barmode="group",
        template="plotly_white",
        legend_title_text="Group",
        height=650,
        annotations=[
            {
                "text": "Unit: distinct accident report. Denominator: all distinct reports in each group. Weekend/weekday is based on the working dataset's `weekday` field; no risk claim is made.",
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": -0.25,
                "showarrow": False,
                "align": "left",
            }
        ],
    )
    fig.write_html(OUT_DIR / "copilot_time_blocks_weekday_weekend.html", include_plotlyjs=True, full_html=True)

    table.to_csv(OUT_DIR / "copilot_time_blocks_weekday_weekend.csv", index=False)


def main() -> None:
    df = load_data()
    groups = get_group_frames(df)
    summary = {
        "dataset": str(DATA_PATH.relative_to(ROOT)),
        "groups": {
            key: summarize_missing_severity(frame, key) for key, frame in groups.items()
        },
    }

    severity_contexts = {}
    for context_var in ["tipo_accidente", "estado_meteorologico"]:
        severity_contexts[context_var] = {
            key: build_severity_context_heatmap(frame, context_var, key)
            for key, frame in groups.items()
        }
        write_severity_heatmap(severity_contexts[context_var], context_var)

    summary["severity_contexts"] = severity_contexts
    summary["time_blocks"] = build_time_block_summary(df)

    def json_default(value):
        if isinstance(value, (np.integer, np.floating)):
            return value.item()
        if isinstance(value, np.ndarray):
            return value.tolist()
        raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")

    with (OUT_DIR / "copilot_followup_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2, default=json_default)

    write_time_block_chart(df)

    print(f"Saved copilot follow-up outputs to: {OUT_DIR}")


if __name__ == "__main__":
    main()

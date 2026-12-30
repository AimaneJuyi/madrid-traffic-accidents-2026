from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "processed" / "traffic_accidents_working.csv"
REPORTS_DIR = ROOT / "reports"
MAP_PATH = REPORTS_DIR / "accident_locations_bicycle_vs_other.html"
DENSITY_MAP_PATH = REPORTS_DIR / "accident_locations_1km_density_bicycle_vs_other.html"
SUMMARY_PATH = REPORTS_DIR / "accident_locations_summary.json"
GRID_SIZE_METERS = 1000

GROUPS = {
    "B": ("Bicycle-involved accidents (B)", "#0072B2"),
    "C": ("Other accidents (C)", "#D55E00"),
}
COORDINATES = ["coordenada_x_utm", "coordenada_y_utm"]


def load_accidents() -> tuple[pd.DataFrame, dict[str, int], int]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Working dataset not found: {DATA_PATH}")
    people = pd.read_csv(
        DATA_PATH,
        sep=";",
        encoding="utf-8-sig",
        decimal=",",
        dtype={"num_expediente": "string"},
    )
    required = {"num_expediente", "is_bicycle_accident", *COORDINATES}
    missing_columns = required - set(people.columns)
    if missing_columns:
        raise ValueError(f"Working dataset is missing columns: {sorted(missing_columns)}")

    if people["is_bicycle_accident"].isna().any():
        raise ValueError("is_bicycle_accident contains missing values.")
    if not pd.api.types.is_bool_dtype(people["is_bicycle_accident"]):
        flags = people["is_bicycle_accident"].astype("string").str.strip().str.lower()
        parsed = flags.map({"true": True, "false": False})
        if parsed.isna().any():
            raise ValueError("is_bicycle_accident must contain only true/false values.")
        people["is_bicycle_accident"] = parsed

    for column in COORDINATES:
        people[column] = pd.to_numeric(people[column], errors="coerce")

    per_report = people.groupby("num_expediente", dropna=False)[
        ["is_bicycle_accident", *COORDINATES]
    ].nunique(dropna=False)
    inconsistent = per_report.gt(1).any(axis=1)
    if inconsistent.any():
        raise ValueError(
            "Group or coordinate values are inconsistent within "
            f"{int(inconsistent.sum())} report IDs."
        )
    person_row_quality = {
        "missing_coordinate_rows": int(people[COORDINATES].isna().any(axis=1).sum()),
        "zero_zero_coordinate_rows": int(people[COORDINATES].eq(0).all(axis=1).sum()),
    }
    return (
        people.drop_duplicates("num_expediente", keep="first").copy(),
        person_row_quality,
        int(len(people)),
    )


def make_map(accidents: pd.DataFrame, valid_masks: dict[str, pd.Series]) -> None:
    figure = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=[
            f"{GROUPS[group][0]} (n={int(valid_masks[group].sum()):,} mapped reports)"
            for group in ("B", "C")
        ],
        horizontal_spacing=0.1,
    )
    for column, group in enumerate(("B", "C"), start=1):
        rows = accidents.loc[valid_masks[group]]
        figure.add_trace(
            go.Scattergl(
                x=rows[COORDINATES[0]],
                y=rows[COORDINATES[1]],
                mode="markers",
                name=GROUPS[group][0],
                marker={
                    "color": GROUPS[group][1],
                    "size": 5 if group == "B" else 3,
                    "opacity": 0.62 if group == "B" else 0.3,
                },
                hovertemplate=(
                    "UTM X: %{x:.2f} m<br>UTM Y: %{y:.2f} m"
                    "<extra></extra>"
                ),
                showlegend=False,
            ),
            row=1,
            col=column,
        )

    x_min = float(accidents.loc[valid_masks["B"] | valid_masks["C"], COORDINATES[0]].min())
    x_max = float(accidents.loc[valid_masks["B"] | valid_masks["C"], COORDINATES[0]].max())
    y_min = float(accidents.loc[valid_masks["B"] | valid_masks["C"], COORDINATES[1]].min())
    y_max = float(accidents.loc[valid_masks["B"] | valid_masks["C"], COORDINATES[1]].max())
    x_pad = max((x_max - x_min) * 0.025, 100)
    y_pad = max((y_max - y_min) * 0.025, 100)
    x_range = [x_min - x_pad, x_max + x_pad]
    y_range = [y_min - y_pad, y_max + y_pad]
    figure.update_xaxes(
        title_text="UTM easting (m)",
        range=x_range,
        showgrid=True,
        zeroline=False,
        row=1,
        col=1,
    )
    figure.update_xaxes(
        title_text="UTM easting (m)",
        range=x_range,
        matches="x",
        showgrid=True,
        zeroline=False,
        row=1,
        col=2,
    )
    figure.update_yaxes(
        title_text="UTM northing (m)",
        range=y_range,
        scaleanchor="x",
        scaleratio=1,
        showgrid=True,
        zeroline=False,
        row=1,
        col=1,
    )
    figure.update_yaxes(
        title_text="UTM northing (m)",
        range=y_range,
        matches="y",
        scaleanchor="x2",
        scaleratio=1,
        showgrid=True,
        zeroline=False,
        row=1,
        col=2,
    )
    figure.update_layout(
        title="Accident locations: bicycle-involved vs other reports",
        template="plotly_white",
        width=1250,
        height=800,
        margin={"l": 90, "r": 30, "t": 100, "b": 175},
        annotations=[
            {
                "text": (
                    "Each point is one distinct accident report.<br>"
                    "Eight person rows with missing coordinates correspond to five "
                    "C reports; five person rows at (0,0) correspond to two C reports.<br>"
                    "Those seven reports are excluded; no B reports are excluded. "
                    "Raw UTM coordinates are shown without external map tiles."
                ),
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": -0.23,
                "showarrow": False,
                "align": "left",
                "font": {"size": 12},
            }
        ],
    )
    figure.write_html(
        MAP_PATH,
        include_plotlyjs=True,
        full_html=True,
        auto_open=False,
    )


def make_density_map(
    accidents: pd.DataFrame, valid_masks: dict[str, pd.Series]
) -> dict:
    plotted = accidents.loc[valid_masks["B"] | valid_masks["C"]]
    x_values = plotted[COORDINATES[0]].to_numpy(dtype=float)
    y_values = plotted[COORDINATES[1]].to_numpy(dtype=float)
    x_start = np.floor(x_values.min() / GRID_SIZE_METERS) * GRID_SIZE_METERS
    x_stop = np.ceil(x_values.max() / GRID_SIZE_METERS) * GRID_SIZE_METERS
    y_start = np.floor(y_values.min() / GRID_SIZE_METERS) * GRID_SIZE_METERS
    y_stop = np.ceil(y_values.max() / GRID_SIZE_METERS) * GRID_SIZE_METERS
    x_edges = np.arange(x_start, x_stop + GRID_SIZE_METERS, GRID_SIZE_METERS)
    y_edges = np.arange(y_start, y_stop + GRID_SIZE_METERS, GRID_SIZE_METERS)
    x_centers = (x_edges[:-1] + x_edges[1:]) / 2
    y_centers = (y_edges[:-1] + y_edges[1:]) / 2

    group_grids = {}
    for group in ("B", "C"):
        rows = accidents.loc[valid_masks[group]]
        counts, _, _ = np.histogram2d(
            rows[COORDINATES[0]].to_numpy(dtype=float),
            rows[COORDINATES[1]].to_numpy(dtype=float),
            bins=[x_edges, y_edges],
        )
        counts = counts.astype(int)
        denominator = int(len(rows))
        shares = counts / denominator * 100
        group_grids[group] = {
            "counts": counts,
            "shares_percent": shares,
            "denominator": denominator,
        }
        if int(counts.sum()) != denominator:
            raise AssertionError(f"Grid cells do not cover all mapped reports in {group}.")

    common_max = max(
        float(grid["shares_percent"].max()) for grid in group_grids.values()
    )
    figure = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=[
            f"{GROUPS[group][0]} (n={group_grids[group]['denominator']:,})"
            for group in ("B", "C")
        ],
        horizontal_spacing=0.1,
    )
    for column, group in enumerate(("B", "C"), start=1):
        grid = group_grids[group]
        figure.add_trace(
            go.Heatmap(
                x=x_centers,
                y=y_centers,
                z=grid["shares_percent"].T,
                customdata=grid["counts"].T,
                coloraxis="coloraxis",
                hovertemplate=(
                    "UTM easting: %{x:.0f} m<br>UTM northing: %{y:.0f} m"
                    "<br>Share of group reports: %{z:.3f}%"
                    "<br>Reports in 1 km cell: %{customdata}"
                    "<extra></extra>"
                ),
                showscale=False,
            ),
            row=1,
            col=column,
        )
    figure.update_layout(
        title="Accident-report density by 1 km UTM grid cell",
        template="plotly_white",
        width=1250,
        height=800,
        margin={"l": 90, "r": 90, "t": 100, "b": 175},
        coloraxis={
            "colorscale": "Viridis",
            "cmin": 0,
            "cmax": common_max,
            "colorbar": {
                "title": "Share of group<br>reports per cell (%)",
                "x": 1.02,
            },
        },
        annotations=[
            {
                "text": (
                    "Each 1 km × 1 km cell shows the percentage of that group's "
                    "mappable reports in the cell; both panels use the same color "
                    "scale.<br>"
                    "Denominators: B=860 and C=13,521 mapped reports.<br>"
                    "Excluded from C: 5 reports with missing coordinates "
                    "(8 person rows), and 2 reports at (0,0) (5 person rows).<br>"
                    "No B reports were excluded. "
                    "Coordinates are raw UTM values; no conversion or basemap used."
                ),
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": -0.23,
                "showarrow": False,
                "align": "left",
                "font": {"size": 12},
            }
        ],
    )
    for column in (1, 2):
        figure.update_xaxes(
            title_text="UTM easting (m)",
            range=[x_edges[0], x_edges[-1]],
            constrain="domain",
            row=1,
            col=column,
        )
        figure.update_yaxes(
            title_text="UTM northing (m)",
            range=[y_edges[0], y_edges[-1]],
            scaleanchor="x" if column == 1 else "x2",
            scaleratio=1,
            row=1,
            col=column,
        )
    figure.write_html(
        DENSITY_MAP_PATH,
        include_plotlyjs=True,
        full_html=True,
        auto_open=False,
    )
    return {
        "method": "Fixed 1,000 m by 1,000 m grid; cell value is cell report count divided by that group's mapped-report denominator, expressed as percent.",
        "grid_size_meters": GRID_SIZE_METERS,
        "x_edges_m": [float(x) for x in x_edges],
        "y_edges_m": [float(y) for y in y_edges],
        "shared_color_scale_percent": {"min": 0.0, "max": common_max},
        "groups": {
            group: {
                "mapped_report_denominator": grid["denominator"],
                "reports_assigned_to_cells": int(grid["counts"].sum()),
                "nonempty_grid_cells": int((grid["counts"] > 0).sum()),
                "max_cell_reports": int(grid["counts"].max()),
                "max_cell_share_percent": float(grid["shares_percent"].max()),
            }
            for group, grid in group_grids.items()
        },
        "artifact": "reports/accident_locations_1km_density_bicycle_vs_other.html",
        "caption": (
            "Both panels use the same color scale. Five C reports with missing "
            "coordinates (8 person rows) and 2 C reports at (0,0) (5 person rows) "
            "are excluded; no B reports are excluded."
        ),
    }


def main() -> None:
    REPORTS_DIR.mkdir(exist_ok=True)
    accidents, person_row_quality, person_record_count = load_accidents()
    accidents["missing_coordinates"] = accidents[COORDINATES].isna().any(axis=1)
    accidents["zero_zero_coordinates"] = accidents[COORDINATES].eq(0).all(axis=1)
    accidents["valid_coordinates"] = (
        ~accidents["missing_coordinates"] & ~accidents["zero_zero_coordinates"]
    )

    group_summary = {}
    valid_masks = {}
    for group, (label, _) in GROUPS.items():
        selected = accidents["is_bicycle_accident"].eq(group == "B")
        valid_mask = selected & accidents["valid_coordinates"]
        valid_masks[group] = valid_mask
        total = int(selected.sum())
        missing = int((selected & accidents["missing_coordinates"]).sum())
        zero_zero = int((selected & accidents["zero_zero_coordinates"]).sum())
        plotted = int(valid_mask.sum())
        group_summary[group] = {
            "label": label,
            "reports_total": total,
            "reports_missing_coordinates": missing,
            "reports_zero_zero_coordinates": zero_zero,
            "reports_plotted": plotted,
            "exclusion_counts_are_report_level": True,
            "utm_bounds_of_plotted_reports": {
                axis: {
                    "min": float(accidents.loc[valid_mask, axis].min()),
                    "max": float(accidents.loc[valid_mask, axis].max()),
                }
                for axis in COORDINATES
            },
        }
        if total != missing + zero_zero + plotted:
            raise AssertionError(f"Coordinate counts do not reconcile for group {group}.")

    if accidents[COORDINATES].eq(0).any(axis=1).sum() != accidents[
        "zero_zero_coordinates"
    ].sum():
        raise AssertionError("Unexpected report has only one coordinate equal to zero.")
    make_map(accidents, valid_masks)
    density_summary = make_density_map(accidents, valid_masks)
    summary = {
        "unit": "one distinct accident report, num_expediente",
        "input": {
            "path": str(DATA_PATH.relative_to(ROOT)),
            "sha256": hashlib.sha256(DATA_PATH.read_bytes()).hexdigest(),
            "person_records_in_working_dataset": person_record_count,
            "distinct_accident_reports": int(len(accidents)),
        },
        "group_definitions": {
            "B": "Distinct reports whose num_expediente appears in the bicycle file.",
            "C": "Distinct general-file reports not in the bicycle file.",
        },
        "coordinate_handling": {
            "missing_definition": "A report is missing coordinates if either UTM coordinate is null.",
            "zero_zero_definition": "A report has invalid placeholder coordinates only when both UTM coordinates equal zero.",
            "person_row_quality_counts": person_row_quality,
            "report_level_groups": group_summary,
            "source_coordinates_were_not_modified": True,
        },
        "visualization": {
            "point_map": {
                "method": "Two side-by-side ScatterGL point maps with common UTM extents and equal axis scales.",
                "rationale": "Separate panels keep the lower-count bicycle reports visible while a shared spatial scale permits direct comparison. The map uses source UTM coordinates directly and no external basemap.",
                "artifact": "reports/accident_locations_bicycle_vs_other.html",
                "caption": (
                    "Eight person rows with missing coordinates correspond to five "
                    "C reports; five person rows at (0,0) correspond to two C "
                    "reports. Those seven reports are excluded; no B reports are "
                    "excluded."
                ),
            },
            "normalized_density_map": density_summary,
        },
        "limitations": [
            "UTM zone and datum are not documented in the available project context, so no conversion to latitude/longitude or basemap was attempted.",
            "Point overlap may conceal reports at identical or near-identical coordinates; marker transparency helps but does not eliminate overplotting.",
            "The records cover police-reported accidents in the available partial 2026 dataset.",
            "These are accident locations, not exposure-adjusted risk rates or evidence of causality.",
        ],
    }
    SUMMARY_PATH.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

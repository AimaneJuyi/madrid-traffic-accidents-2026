# Madrid Traffic Accidents - Visual EDA

This repository contains a visual exploratory data analysis of traffic accidents in Madrid, with a specific comparison of bicycle-involved accidents and other traffic accidents.

The project combines reproducible Python analysis, Plotly visualizations, documented hypotheses, and controlled use of AI coding assistants. It is intended for an analytical portfolio workflow rather than for operational or causal decision-making.

## Project Goal

Compare the characteristics of bicycle-involved accidents and other traffic accidents in terms of:

- Time and date
- District and location
- Accident type
- Weather
- Person profile
- Injury severity

The general project goal is descriptive and traceable. The data does not by itself establish risk, causality, or statistical significance.

## Available Data

The repository includes two source CSV files in `data/`:

| File | Rows | Accident reports | Coverage |
|---|---:|---:|---|
| `300110-34-accidentes-bicicleta.csv` | 959 | 860 | 01/01/2026-31/08/2026 |
| `300228-34-accidentes-trafico-detalle.csv` | 33,322 | 14,388 | 01/01/2026-31/08/2026 |

These counts are basic profile results from the local files and should be rechecked after any dataset refresh.

Both files use:

- Semicolon (`;`) as the delimiter
- UTF-8 with BOM (`utf-8-sig`)
- Each person involved as a row
- `num_expediente` as the police report identifier
- Comma decimals in the UTM coordinate fields

The CSV files must not be overwritten or corrected in place. Create working datasets or derived reports separately.

## Repository Structure

- `context/` - project definition, domain terminology, sources, dictionary, stakeholders, and research questions
- `protocols/` - data-quality, EDA, visualization, validation, assistant, and copilot rules
- `data/` - original source CSV files
- `src/` - reproducible Python analysis scripts
- `reports/` - generated JSON summaries, CSV summaries, Markdown reports, and Plotly HTML charts
- `findings/` - accumulated hypotheses, insights, and analytical decisions
- `templates/` - templates for findings and final reports
- `notebooks/` - optional notebook workspace

## Quick Start

1. Read [AGENTS.md](./AGENTS.md) and the relevant files in `context/`.
2. Inspect the source files and verify the expected separator, encoding, columns, date range, and units.
3. Start with `src/initial_profiling.py` or run a comparable profiling script.
4. Validate the dataset dimensions, missing values, duplicates, and observation unit.
5. Ask for one specific analysis before requesting additional hypotheses.
6. Save scripts and generated artifacts under `src/` and `reports/`.
7. Add verified findings to `findings/` using stable identifiers.

Example assistant request:

> Read AGENTS.md and the project context. Profile the two CSV files and summarize the data quality risks before starting the analysis.

## Human-Controlled Copilot Workflow

The assistant responds to a specific request. The copilot may propose up to three follow-up analyses after a result is verified, but it must not execute those proposals without explicit approval.

Switch behavior by writing:

- `assistant mode`
- `copilot mode`
- `no suggestions`
- `only the result`

## Reproducibility

Each report should preserve:

- Source file name and version or hash
- Observation unit
- Filters and denominators
- Variable meanings and transformations
- Script or notebook location
- Counts and percentages
- Visualization parameters
- Known limitations

Generated HTML files and summaries should be reproducible from source scripts where possible.

## Findings and Validation

Existing findings cover temporal patterns, districts, injury severity, accident type, weather, person profile, and spatial distribution. Review [findings/](./findings/) and the reports before starting a new analysis so work is not duplicated.

No recorded result is automatically complete or confirmed. Findings use explicit states defined in `protocols/validation.md`, including `Proposed`, `Executed`, `Validated`, `Discarded`, and `Not evaluable`.

## Privacy and Scope

- Report aggregates rather than individual records.
- Do not publish sensitive personal information.
- Review data licenses and publication rules before sharing or external upload.
- The project does not include predictive machine-learning models, external geographic sources, or causal inference.

## AI Assistant Setup

- **Copilot-compatible Codex or other agents:** read [AGENTS.md](./AGENTS.md) from the repository root.
- **Claude Code:** use [CLAUDE.md](./CLAUDE.md).
- **Gemini:** use [GEMINI.md](./GEMINI.md).
- **GitHub Copilot:** use [.github/copilot-instructions.md](./.github/copilot-instructions.md).

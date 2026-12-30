# Madrid traffic accidents 2026: bicycles vs other accidents

Visual data analysis, Dash dashboard and conversational assistant (RAG + small language model).
Máster Universitario en Ingeniería Informática, Universidad de Málaga: Análisis Visual de Datos.
Team: Aimane Juyi.

**Question:** *what changes when a bicycle is involved in a traffic accident in Madrid?* Data: Municipal Police records, 1 January to 31 August 2026: 33,322 people in 14,388 accidents, of which 860 accidents (959 cyclists) involve a bicycle. Each row is one **person**, not one accident.

## Where to find each requirement

| Required item | Where |
|---|---|
| Perfilado y modelado de datos | `01_eda_copilot/src/initial_profiling.py` (profiling of the two raw files) and `01_eda_copilot/src/prepare_working_dataset.py` (builds the analysis table). The written Data Modeling and Profiling task is in `docs/` |
| Análisis visual exploratorio de datos | Assistant mode: `src/analyze_rq001_rq002.py`, `analyze_rq003_severity.py`, `analyze_rq003_group_c_missingness.py`, `analyze_rq003_unknown_demographic_sensitivity.py`, `analyze_rq004_rq005.py`, `map_accident_locations.py`, `plot_variable_distributions.py`. Copilot mode: `src/copilot_followup_analysis.py`, `copilot_prop004_participant_comparison.py`, `copilot_rider_profile_analysis.py`. Interactive charts and summaries in `reports/`; analysis report in `reports/assistant/analysis_report.md` |
| Dashboard desarrollado con Dash | `02_dashboard_and_assistant/dashboard_madrid_accidents.ipynb` |
| Dashboard conversacional (RAG + LLM) | `02_dashboard_and_assistant/rag_engine.py`, `build_database.py`, `knowledge/`, `assistant_rag.ipynb`, `evaluate.py` |
| Modelo predictivo | **Not done.** Declared out of scope in `01_eda_copilot/context/project.md`. It would first need exposure data (how many people cycle) |

## Structure

```
README.md   requirements.txt
docs/                                Data Modeling and Profiling task (PDF)
01_eda_copilot/                      exploratory analysis (the course EDA kit, filled in)
    data/                            the two raw police files (never modified)
    processed/                       traffic_accidents_working.csv (analysis table)
    src/                             profiling, data preparation and analysis scripts
    reports/                         charts, summaries, analysis report and chat transcripts
    context/ findings/ protocols/    project context, registers and AI protocols
02_dashboard_and_assistant/          dashboard, assistant, knowledge files, evaluation
```

## Reproduce

```
pip install -r requirements.txt
cd 01_eda_copilot
python src/prepare_working_dataset.py      # builds the analysis table from the raw files
# the analysis scripts in src/ regenerate the charts and summaries in reports/
cd ../02_dashboard_and_assistant
# dashboard and assistant: see 02_dashboard_and_assistant/README.md
```

`02_dashboard_and_assistant/traffic_accidents_working.csv` is the analysis table used by the dashboard. Its SHA-256 is `a8f1ed4a5c372303041a7c96f3d1cf01058ef5f458792742e893ddebcc36924b`, the same value recorded in the EDA summaries.

## Main findings

1. **Falls:** 36.6% of bicycle accidents vs 6.8% of the others.
2. **Time:** bicycle accidents peak at 18:00 (then 21:00); other accidents peak around 14:00. Weekends weigh more for bicycles (30.0% vs 23.3%).
3. **People:** 76% of cyclists are men (59.5% in other accidents). The most frequent age ranges are 25-29 (14.8%) and 30-34 (13.1%).
4. **Injuries:** among people with a recorded severity, cyclists receive care more often than people in other accidents. Severity is missing for 14.4% of cyclists and 45.3% of the others, so this is reported, not hidden.
5. **Place:** Centro has the highest share of bicycle accidents (10.5% of its accidents); in absolute numbers Centro and Carabanchel tie at 81.

## What this analysis does not say

- It does **not** say bicycles are riskier: there is no data on how many people cycle (no exposure denominator).
- It does not explain why people fall, and it covers eight months, not a full year.
- No causal inference and no significance tests: the analysis is descriptive.
- Missing data (injury severity 44% of rows, weather 12%) is shown as its own category.

## Use of AI

The exploratory analysis followed the kit's two protocols (`01_eda_copilot/protocols/`). In assistant mode the student chose each analysis and the AI ran it; in copilot mode the AI proposed explorations and the student accepted or rejected them (proposals in `src/copilot_proposals.md` and `src/copilot_proposals_next.md`; chat records in `reports/assistant/` and `reports/copilot/`). One AI bug (weekends showing zero accidents) was found and corrected. The code of the dashboard and the assistant was written with an AI coding assistant (Claude) and checked by comparing the dashboard totals with the assistant's answers and by testing the assistant against hand-written reference queries (`assistant_rag.ipynb`, `evaluate.py`), where it made mistakes that were found and corrected (see `02_dashboard_and_assistant/README.md`).
# Madrid Traffic Accidents (2026): Bicycles vs. Other Accidents

End-to-end exploratory data analysis, an interactive Dash dashboard, and a RAG-powered conversational assistant built on Madrid Municipal Police traffic accident records.

**Author:** Aimane Juyi  
**Research question:** *What changes when a bicycle is involved in a traffic accident in Madrid?*

| Metric | Value | Notes |
|---|---|---|
| Time window | Jan 1 – Aug 31, 2026 | 8 months of Municipal Police records |
| Total records | 33,322 people | Granularity: **1 row = 1 person**, not 1 accident |
| Total accidents | 14,388 | Baseline for comparison |
| Bicycle accidents | 860 (959 cyclists) | ~6.0% of recorded accidents |
| Predictive model | Out of scope | Requires cycling exposure/volume data first |

> **Visuals:** Add 1–2 screenshots of your Dash dashboard and RAG assistant here (e.g., `![Dashboard](assets/dashboard.png)`), as your current repository does not include image assets.

## Key Findings

1. **Falls dominate bicycle crashes:** 36.6% of bicycle accidents involve falls, compared with 6.8% of other accidents.
2. **Different daily & weekly rhythm:** Bicycle accidents peak at 18:00 (with a secondary peak at 21:00), whereas other accidents peak around 14:00. Weekends carry a higher share for bicycles (30.0% vs. 23.3%).
3. **Demographics:** 76% of recorded cyclists are men (vs. 59.5% in other accidents). The most frequent age brackets are 25–29 (14.8%) and 30–34 (13.1%).
4. **Injury severity & reporting gaps:** Among records with a documented severity, cyclists receive medical care more often than people in other accidents. Severity is missing for 14.4% of cyclists and 45.3% of others, so missingness is kept explicit rather than hidden.
5. **District patterns:** Centro has the highest relative share of bicycle accidents (10.5% of its accidents); in absolute counts, Centro and Carabanchel tie at 81.

## Project Architecture

```text
README.md   requirements.txt
01_eda_copilot/
    data/                            raw police files (never modified)
    processed/                       traffic_accidents_working.csv (working table)
    src/                             profiling, dataset prep, and EDA scripts
    reports/                         charts, summaries, report, and workflow logs
    context/ findings/ protocols/    project scope, registers, and analysis workflows
02_dashboard_and_assistant/          Dash notebook, RAG engine, knowledge base, evaluation
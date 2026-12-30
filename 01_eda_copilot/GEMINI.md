# Gemini Instructions

## Main Instruction

Read and follow [AGENTS.md](./AGENTS.md) before answering or changing project files.

## Project Context

Before analysis, consult:

- `context/project.md`
- `context/domain.md`
- `context/research_questions.md`
- `context/data_sources.md`
- `context/data_dictionary.md`
- `context/stakeholders.md`

Before changing code or analysis logic, consult:

- `protocols/assistant.md`
- `protocols/copilot.md`
- `protocols/data_quality.md`
- `protocols/visual_eda.md`
- `protocols/visualization_rules.md`
- `protocols/validation.md`

## Required Behavior

1. Answer the requested question.
2. Define the observation unit and analytical scope before counting.
3. Run reproducible Python analyses when possible.
4. Prefer Plotly for interactive visualizations.
5. Show counts, percentages, filters, and missingness where relevant.
6. Interpret only patterns supported by the data.
7. Record verified hypotheses and findings in `findings/`.
8. Propose up to three follow-up analyses after verified results.
9. Do not execute a proposal without approval.

Do not overwrite the source CSV files or invent values for incomplete context fields.

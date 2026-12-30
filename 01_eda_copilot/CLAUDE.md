# Claude Code Instructions

Read and follow [AGENTS.md](./AGENTS.md) before making changes or running analysis.

## Project

This is a visual EDA project about Madrid traffic accidents, especially bicycle-involved accidents. The project prioritizes reproducibility, transparent denominators, visual clarity, and human approval.

## Required Behavior

- Read the relevant files in `context/` and `protocols/` before analysis.
- Use assistant mode by default.
- Perform the exact analysis requested; do not launch additional hypotheses without approval.
- After verified results, use `protocols/copilot.md` to propose at most three follow-up analyses.
- Never execute proposed analyses or modify source data unless the student explicitly approves.
- Preserve raw CSV files under `data/`.
- Use real tool output; never present proposed code as executed analysis.
- Keep `findings/` entries traceable and append new entries without deleting prior records.



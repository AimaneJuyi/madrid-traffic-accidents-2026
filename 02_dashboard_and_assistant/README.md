# 02 · Dash dashboard and conversational assistant

| File | What it is |
|---|---|
| `dashboard_madrid_pro.ipynb` | **The Dash dashboard** (nine charts, map, table, filters, click-to-filter) with the **assistant** in its last panel |
| `rag_engine.py` | The assistant: knowledge files -> chunks -> multilingual-e5-base embeddings -> FAISS -> `qwen2.5-coder:3b` (Ollama) writes SQL -> SQLGlot validation -> read-only DuckDB |
| `build_database.py` | Builds `accidents.duckdb` from the CSV (adds `is_weekend`, `is_rain`, `age_min`, `age_max`; drops address columns) |
| `knowledge/` | The documentation the assistant retrieves (table, values, rules, metrics, 19 example queries, glossary), one Markdown file per chunk |
| `assistant_rag.ipynb` | The assistant built step by step as in the course session, with the test rounds |
| `evaluate.py` | Runs 20 questions against hand-written reference SQL and saves `results/evaluation_*.csv` |
| `traffic_accidents_working.csv` | Analysis table produced by `../01_eda_copilot/src/prepare_data.py` (identical file) |

## Run
1. `pip install -r ../requirements.txt`
2. Install Ollama (https://ollama.com/download) and run `ollama pull qwen2.5-coder:3b`. Ollama must be running.
3. Open `dashboard_madrid_pro.ipynb`, select the Python kernel, **Run All**. A browser tab opens on `http://127.0.0.1:8050`.
   The first start builds the database and the vector index (a few minutes, plus about 1 GB for the embedding model); later starts reuse them.
4. `python evaluate.py` measures the assistant (takes several minutes on a CPU).

Needs about 8 GB of free memory: close other heavy programs. If the assistant cannot start, the charts still work and the chat panel shows the reason.

## How the assistant is protected
- One `SELECT` only, only the table `accidents`, and every text value in the SQL must exist in that column (an invented value such as `'Lluvia'` is rejected and the model gets one more attempt).
- Read-only DuckDB connection with external access disabled.
- The SQL is always shown to the user, and the assistant refuses questions it cannot answer (for example risk: there is no exposure data).

## Test history
| Round | Result | What was learned |
|---|---|---|
| 1 (6 new questions) | 3 of 6 | invented category values (`'Lluvia'`, `'De 25 a 34 años'`); Saturday answered with the weekend flag |
| 2 | guardrails added | value check, one retry, a rule document always sent to the model |
| 3 (6 new questions) | 4 of 6 | valid but incomplete SQL (only one of the rain values, only one child age range): no guardrail can catch it |
| 4 (after helper columns `is_rain`, `age_min`, `age_max`) | 9 of 9 in `assistant_rag.ipynb`, section 4 | those questions are no longer independent of the fixes; `evaluate.py` adds fresh ones |
| ranking question | found a hidden tie | "most bicycle accidents" returned one district and a code (`LIMIT 1`); Centro and Carabanchel both have 81. Fixed with a ranking rule (top 5, district names) |

Known limit: a 3B model can write SQL that is valid but means something else, which is why the SQL is displayed and the system is tested against reference queries.

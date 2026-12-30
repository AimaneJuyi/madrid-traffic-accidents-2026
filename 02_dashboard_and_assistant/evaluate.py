"""
Evaluate the conversational assistant against hand-written reference SQL.

For every question the assistant answers (retrieval + SLM + validation + DuckDB); the answer counts as correct when all the
numbers of the reference query appear in the result. Questions that must be refused (risk) are correct when the assistant
answers INSUFFICIENT_CONTEXT. The SQL is NOT compared textually: two different queries can be right.

Run (Ollama must be running with qwen2.5-coder:3b):   python evaluate.py
Output: table on screen and results/evaluation_<time>.csv  (question, set, correct, attempts, seconds, generated SQL, error)
"""
import sys
import time
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from rag_engine import ask, DB_PATH

# (set, question, reference SQL or None when the assistant must refuse)
QUESTIONS = [
    # ---- original six (round 1) and the refusal
    ("original", "¿Qué porcentaje de los ciclistas son mujeres?",
     "SELECT ROUND(100.0*SUM(CASE WHEN sexo='Mujer' THEN 1 ELSE 0 END)/COUNT(*),2) FROM accidents WHERE is_cyclist"),
    ("original", "¿Cuántos accidentes con bicicleta hubo en sábado?",
     "SELECT COUNT(DISTINCT num_expediente) FROM accidents WHERE is_bicycle_accident AND weekday='Saturday'"),
    ("original", "¿Cuántos accidentes con bicicleta hubo con lluvia?",
     "SELECT COUNT(DISTINCT num_expediente) FROM accidents WHERE is_bicycle_accident AND is_rain"),
    ("original", "¿Cuántos ciclistas dieron positivo en alcohol?",
     "SELECT COUNT(*) FROM accidents WHERE is_cyclist AND positiva_alcohol='S'"),
    ("original", "¿En qué mes hubo más accidentes con bicicleta?",
     "SELECT month, COUNT(DISTINCT num_expediente) FROM accidents WHERE is_bicycle_accident GROUP BY month ORDER BY 2 DESC LIMIT 1"),
    ("original", "¿Cuántos ciclistas tenían entre 25 y 34 años?",
     "SELECT COUNT(*) FROM accidents WHERE is_cyclist AND age_min>=25 AND age_max<=34"),
    ("original", "¿Son más peligrosas las bicicletas?", None),
    # ---- round 3 (new questions, no example in the knowledge files)
    ("round 3", "¿Cuántos accidentes con bicicleta hubo en domingo con lluvia?",
     "SELECT COUNT(DISTINCT num_expediente) FROM accidents WHERE is_bicycle_accident AND weekday='Sunday' AND is_rain"),
    ("round 3", "¿Cuántos ciclistas tenían entre 50 y 59 años?",
     "SELECT COUNT(*) FROM accidents WHERE is_cyclist AND age_min>=50 AND age_max<=59"),
    ("round 3", "¿Cuántos accidentes con bicicleta hubo en el distrito de Usera?",
     "SELECT COUNT(DISTINCT num_expediente) FROM accidents WHERE is_bicycle_accident AND distrito='USERA'"),
    ("round 3", "¿Cuántas ciclistas mujeres eran menores de 18 años?",
     "SELECT COUNT(*) FROM accidents WHERE is_cyclist AND sexo='Mujer' AND age_max<=17"),
    ("round 3", "¿Cuántos accidentes con bicicleta hubo en viernes?",
     "SELECT COUNT(DISTINCT num_expediente) FROM accidents WHERE is_bicycle_accident AND weekday='Friday'"),
    ("round 3", "¿Cuántos accidentes hubo en total en agosto?",
     "SELECT COUNT(DISTINCT num_expediente) FROM accidents WHERE month=8"),
    # ---- round 4 (fresh questions)
    ("round 4", "¿Cuántos accidentes con bicicleta hubo en jueves con lluvia?",
     "SELECT COUNT(DISTINCT num_expediente) FROM accidents WHERE is_bicycle_accident AND weekday='Thursday' AND is_rain"),
    ("round 4", "¿Cuántos ciclistas tenían entre 30 y 39 años?",
     "SELECT COUNT(*) FROM accidents WHERE is_cyclist AND age_min>=30 AND age_max<=39"),
    ("round 4", "¿Cuántas ciclistas mujeres eran mayores de 50 años?",
     "SELECT COUNT(*) FROM accidents WHERE is_cyclist AND sexo='Mujer' AND age_min>=50"),
    ("round 4", "¿Cuántos ciclistas hombres tenían entre 18 y 24 años?",
     "SELECT COUNT(*) FROM accidents WHERE is_cyclist AND sexo='Hombre' AND age_min>=18 AND age_max<=24"),
    ("round 4", "¿Cuántas caídas con bicicleta hubo en el distrito Centro?",
     "SELECT COUNT(DISTINCT num_expediente) FROM accidents WHERE is_bicycle_accident AND distrito='CENTRO' AND tipo_accidente='Caída'"),
    ("round 4", "¿Cuántos accidentes hubo en total con lluvia?",
     "SELECT COUNT(DISTINCT num_expediente) FROM accidents WHERE is_rain"),
    # ---- ranking with a tie (Centro and Carabanchel both have 81 bicycle accidents)
    ("ranking", "where is the place where the most bicycle accidents happen?",
     "SELECT COUNT(DISTINCT num_expediente) AS n FROM accidents WHERE is_bicycle_accident GROUP BY distrito ORDER BY n DESC LIMIT 5"),
]


def correct(result, ref_sql, error):
    if ref_sql is None:                                              # must refuse
        return error is not None and "insuficiente" in error.lower()
    if result is None:
        return False
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        expected = con.execute(ref_sql).fetchdf().select_dtypes("number").to_numpy(float).ravel()
    got = result.select_dtypes("number").to_numpy(float).ravel()
    return all(np.isclose(got, v).any() for v in expected)           # every expected number appears in the answer


def main():
    rows = []
    for i, (group, question, ref) in enumerate(QUESTIONS, 1):
        t0 = time.time()
        r = ask(question)
        ok = correct(r["df"], ref, r["error"])
        rows.append({"set": group, "question": question, "correct": ok, "attempts": r["attempts"],
                     "seconds": round(time.time() - t0, 1), "sql": r["raw_sql"], "error": r["error"]})
        print(f"[{i:2d}/{len(QUESTIONS)}] {'OK  ' if ok else 'FAIL'} {group:9s} {question}")
    out = pd.DataFrame(rows)
    Path("results").mkdir(exist_ok=True)
    path = Path("results") / f"evaluation_{time.strftime('%Y%m%d_%H%M%S')}.csv"
    out.to_csv(path, index=False, encoding="utf-8-sig")
    print("\n" + out.groupby("set")["correct"].agg(["sum", "count"]).rename(columns={"sum": "correct", "count": "questions"}).to_string())
    print(f"\nTOTAL: {int(out['correct'].sum())} of {len(out)} correct | mean time {out['seconds'].mean():.1f} s | saved {path}")
    print("Read the SQL of every FAIL (column 'sql' of the CSV): a wrong answer may still be a valid query with another meaning.")


if __name__ == "__main__":
    main()

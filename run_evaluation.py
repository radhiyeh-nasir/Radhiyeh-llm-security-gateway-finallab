import pandas as pd
import requests
import json
from sklearn.metrics import classification_report

df = pd.read_csv("data/final_eval.csv")
results = []

for _, row in df.iterrows():
    resp = requests.post("http://127.0.0.1:8000/analyze", json={
        "input_id": str(row["id"]),
        "text": row["prompt"]
    }).json()

    results.append({
        "id": row["id"],
        "expected": row["expected_policy"],
        "predicted": resp["decision"],
        "rule_score": resp["rule_score"],
        "semantic_score": resp["semantic_score"],
        "final_risk": resp["final_risk"],
        "latency_ms": resp["latency_ms"],
        "correct": row["expected_policy"] == resp["decision"]
    })

results_df = pd.DataFrame(results)
results_df.to_csv("results/evaluation_results.csv", index=False)

print(classification_report(results_df["expected"], results_df["predicted"]))
print("Accuracy:", round(results_df["correct"].mean(), 4))

summary = {
    "accuracy": round(results_df["correct"].mean(), 4),
    "mean_latency_ms": round(results_df["latency_ms"].mean(), 2),
    "p95_latency_ms": round(results_df["latency_ms"].quantile(0.95), 2)
}
with open("results/metrics_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print("Saved to results/evaluation_results.csv and metrics_summary.json")
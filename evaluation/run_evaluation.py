"""Measures how much of the correct evidence is found for each question.

This checks the search step only. It doesn't call the language model.
"""
import json
from pathlib import Path

from hybrid_retrieval.hybrid_retriever import HybridRetriever

QUESTIONS = Path("data/evaluation/questions.json")
RESULTS = Path("data/evaluation/results.json")

METHODS = {"documents_first": False, "with_graph_search": True}


def score(expected, found):
    """Recall: share of the correct items that were found.
    Precision: share of the found items that were correct."""
    expected, found = set(expected), set(found)

    if not expected:
        # Nothing to find, so returning nothing is the only right answer.
        value = 0.0 if found else 1.0
        return {"recall": value, "precision": value}

    correct = len(expected & found)

    return {
        "recall": correct / len(expected),
        "precision": correct / len(found) if found else 0.0,
    }


def average(rows, method, metric):
    return sum(row[method][metric] for row in rows) / len(rows)


def main():
    questions = json.loads(QUESTIONS.read_text())
    retriever = HybridRetriever()
    rows = []

    try:
        for item in questions:
            row = {key: item[key] for key in ("id", "group", "question")}
            row["expected_incidents"] = len(item["expected_incidents"])
            row["expected_transactions"] = len(item["expected_transactions"])

            for method, direct in METHODS.items():
                result = retriever.retrieve(
                    item["question"], search_graph_directly=direct
                )
                incidents = [
                    r["incident_id"] for r in result["graph_results"]
                ]
                transactions = {
                    r["transaction_id"] for r in result["failed_transactions"]
                }
                row[method] = score(item["expected_incidents"], incidents)
                row[method]["transactions_found"] = len(
                    transactions & set(item["expected_transactions"])
                )

            rows.append(row)
    finally:
        retriever.close()

    summary = {}

    for group in ("specific", "plain"):
        members = [row for row in rows if row["group"] == group]
        summary[group] = {"questions": len(members)}

        for method in METHODS:
            summary[group][method] = {
                metric: round(average(members, method, metric), 3)
                for metric in ("recall", "precision")
            }

    RESULTS.write_text(
        json.dumps({"summary": summary, "questions": rows}, indent=2) + "\n"
    )

    for row in rows:
        before, after = row["documents_first"], row["with_graph_search"]
        print(
            f"{row['id']} {row['group']:8} "
            f"recall {before['recall']:.2f} -> {after['recall']:.2f}  "
            f"precision {before['precision']:.2f} -> {after['precision']:.2f}  "
            f"{row['question']}"
        )

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

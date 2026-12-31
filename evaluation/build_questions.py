"""Writes the evaluation questions and their correct answers.

The answers come straight from the raw data files. They don't use the graph or
the question parser, so a mistake in either one shows up as a wrong answer.
"""
import json
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
OUTPUT = Path("data/evaluation/questions.json")

# "specific" questions name something recorded in the data.
# "plain" questions describe it in everyday words instead.
# Every condition is (field, accepted values).
QUESTIONS = [
    ("specific", "Why did partner payouts fail, and which partners were affected?",
     {"type": ["PAYOUT"]}),
    ("specific", "Which refunds failed because of an incident?",
     {"type": ["REFUND"]}),
    ("specific", "Which incidents caused failed settlements?",
     {"type": ["SETTLEMENT"]}),
    ("specific", "Which incidents hit transactions routed through Stripe?",
     {"provider": ["Stripe"]}),
    ("specific", "Which payouts through Adyen failed?",
     {"type": ["PAYOUT"], "provider": ["Adyen"]}),
    ("specific", "Did any refunds sent through Worldpay or PayPal fail?",
     {"type": ["REFUND"], "provider": ["Worldpay", "PayPal"]}),
    ("specific", "What went wrong with the Payment Gateway?",
     {"service": ["Payment Gateway"]}),
    ("specific", "What incidents affected the Partner Payout service?",
     {"service": ["Partner Payout"]}),
    ("specific", "Why was the Refund Service degraded?",
     {"service": ["Refund Service"]}),
    ("specific", "Has Fraud Detection had any incidents?",
     {"service": ["Fraud Detection"]}),
    ("specific", "Did the Message Queue have any incidents?",
     {"service": ["Message Queue"]}),
    ("specific", "Which incidents were caused by a database migration?",
     {"change": ["DATABASE_MIGRATION"]}),
    ("specific", "Which security patches led to incidents?",
     {"change": ["SECURITY_PATCH"]}),
    ("specific", "Which incidents produced timeouts?",
     {"error": ["TIMEOUT"]}),
    ("specific", "List the P1 incidents with validation errors.",
     {"severity": ["P1"], "error": ["VALIDATION_ERROR"]}),
    ("specific", "What did deployment DEP-0036 break?",
     {"deployment": ["DEP-0036"]}),
    ("specific", "Summarise INC-0029.",
     {"incident": ["INC-0029"]}),
    ("specific", "Which incidents affected partner PTR-0034?",
     {"partner": ["PTR-0034"]}),
    ("plain", "Which incidents were about login or permission problems?",
     {"error": ["AUTHENTICATION_ERROR"]}),
    ("plain", "When did the system become slow after a release?",
     {"error": ["HIGH_LATENCY"]}),
    ("plain", "Has changing the table structure ever broken anything?",
     {"change": ["DATABASE_MIGRATION"]}),
    ("plain", "Have we had trouble with calculating tax?",
     {"service": ["Tax Calculation"]}),
    ("plain", "What problems have we had converting money between currencies?",
     {"service": ["Currency Exchange"]}),
    ("plain", "Has a wrong setting ever caused an outage?",
     {"change": ["CONFIGURATION_CHANGE"]}),
]


def load(filename):
    return json.loads((RAW / filename).read_text())


def main():
    services = {s["service_id"]: s["name"] for s in load("services.json")}
    providers = {
        p["provider_id"]: p["name"] for p in load("payment_providers.json")
    }
    deployments = {d["deployment_id"]: d for d in load("deployments.json")}
    incidents = load("incidents.json")
    transactions = pd.read_csv(RAW / "transactions.csv").set_index(
        "transaction_id"
    ).to_dict("index")

    output = []

    for number, (group, question, conditions) in enumerate(QUESTIONS, start=1):

        def accepts(field, value):
            return field not in conditions or value in conditions[field]

        needs_transactions = conditions.keys() & {"type", "provider", "partner"}
        expected_incidents = []
        expected_transactions = set()

        for incident in incidents:
            deployment = deployments[incident["caused_by_deployment_id"]]

            if not (
                accepts("incident", incident["incident_id"])
                and accepts("severity", incident["severity"])
                and accepts("error", incident["error_code"])
                and accepts("service", services[incident["affected_service_id"]])
                and accepts("deployment", deployment["deployment_id"])
                and accepts("change", deployment["change_type"])
            ):
                continue

            matching = []

            for transaction_id in incident["affected_transaction_ids"]:
                row = transactions[transaction_id]

                if (
                    row["status"] == "FAILED"
                    and accepts("type", row["transaction_type"])
                    and accepts("provider", providers[row["provider_id"]])
                    and accepts("partner", row["partner_id"])
                ):
                    matching.append(transaction_id)

            if needs_transactions and not matching:
                continue

            expected_incidents.append(incident["incident_id"])
            expected_transactions.update(matching)

        output.append({
            "id": f"Q{number:02}",
            "group": group,
            "question": question,
            "expected_incidents": expected_incidents,
            "expected_transactions": sorted(expected_transactions),
        })

    OUTPUT.write_text(json.dumps(output, indent=2) + "\n")
    print(f"Wrote {len(output)} questions to {OUTPUT}")


if __name__ == "__main__":
    main()

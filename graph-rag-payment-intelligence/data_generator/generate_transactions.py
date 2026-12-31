
import json
import random
from pathlib import Path

import pandas as pd

from config import (
    RANDOM_SEED,
    TOTAL_TRANSACTIONS,
    TRANSACTION_CURRENCIES,
    TRANSACTION_TYPES,
)

random.seed(RANDOM_SEED)


def load_json(filename):
    with open(Path("data/raw") / filename, "r") as file:
        return json.load(file)


def generate_transactions():
    partners = load_json("partners.json")
    services = load_json("services.json")
    providers = load_json("payment_providers.json")

    partner_lookup = {
        p["partner_id"]: p for p in partners
    }

    provider_lookup = {
        p["provider_id"]: p for p in providers
    }

    transaction_services = [
        s for s in services
        if s["name"] in [
            "Payment Orchestrator",
            "Payment Gateway",
            "Settlement Service",
            "Refund Service",
            "Partner Payout",
        ]
    ]

    transactions = []

    for index in range(1, TOTAL_TRANSACTIONS + 1):
        partner = random.choice(partners)

        provider_id = random.choice(partner["provider_ids"])
        provider = provider_lookup[provider_id]

        service = random.choice(transaction_services)

        transaction_type = random.choice(TRANSACTION_TYPES)

        # Keep statuses realistic for a synthetic dataset.
        status = random.choices(
            ["SUCCESS", "FAILED", "PENDING"],
            weights=[90, 7, 3],
            k=1
        )[0]

        transaction = {
            "transaction_id": f"TXN-{index:06}",
            "partner_id": partner["partner_id"],
            "provider_id": provider["provider_id"],
            "service_id": service["service_id"],
            "transaction_type": transaction_type,
            "amount": round(random.uniform(10, 5000), 2),
            "currency": partner["currency"],
            "status": status,
            "created_at": (
                pd.Timestamp("2026-01-01")
                + pd.Timedelta(
                    seconds=random.randint(0, 31536000)
                )
            ).isoformat(),
            "error_code": (
                random.choice([
                    "TIMEOUT",
                    "PROVIDER_UNAVAILABLE",
                    "CONNECTION_ERROR",
                    "INSUFFICIENT_FUNDS",
                ])
                if status == "FAILED"
                else None
            ),
        }

        transactions.append(transaction)

    return transactions


def main():
    transactions = generate_transactions()

    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(transactions)
    df.to_csv(output_dir / "transactions.csv", index=False)

    print(f"Generated {len(transactions)} transactions")
    print("\nTransaction status distribution:")
    print(df["status"].value_counts())

    print("\nSample transaction:")
    print(df.head(1).to_string(index=False))


if __name__ == "__main__":
    main()

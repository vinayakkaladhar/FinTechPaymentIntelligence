
import json
from pathlib import Path

from config import (
    RANDOM_SEED,
    TOTAL_SERVICES,
    TOTAL_PAYMENT_PROVIDERS,
)

import random

random.seed(RANDOM_SEED)

SERVICES = [
    "API Gateway",
    "Payment Orchestrator",
    "Payment Gateway",
    "Partner Management",
    "Partner Payout",
    "Settlement Service",
    "Refund Service",
    "Transaction Service",
    "Fraud Detection",
    "Risk Engine",
    "Ledger Service",
    "Wallet Service",
    "Notification Service",
    "Authentication Service",
    "Authorization Service",
    "Customer Service",
    "Reporting Service",
    "Reconciliation Service",
    "Currency Exchange",
    "Tax Calculation",
    "Billing Service",
    "Webhook Service",
    "Dispute Management",
    "Compliance Service",
    "Audit Service",
    "Database Service",
    "Message Queue",
    "Cache Service",
    "Monitoring Service",
    "Configuration Service",
]


def generate_services():
    services = []

    for index, name in enumerate(SERVICES[:TOTAL_SERVICES], start=1):
        services.append({
            "service_id": f"SVC-{index:03}",
            "name": name,
            "criticality": random.choice(
                ["CRITICAL", "HIGH", "MEDIUM"]
            ),
            "team": f"Team-{random.randint(1, 8)}",
            "status": "ACTIVE",
        })

    return services


def generate_payment_providers():
    providers = []

    provider_names = [
        "Stripe",
        "Adyen",
        "PayPal",
        "Checkout.com",
        "Worldpay",
    ]

    for index, name in enumerate(
        provider_names[:TOTAL_PAYMENT_PROVIDERS], start=1
    ):
        providers.append({
            "provider_id": f"PRV-{index:03}",
            "name": name,
            "status": "ACTIVE",
        })

    return providers


def save_json(data, filename):
    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / filename, "w") as file:
        json.dump(data, file, indent=4)


if __name__ == "__main__":
    services = generate_services()
    providers = generate_payment_providers()

    save_json(services, "services.json")
    save_json(providers, "payment_providers.json")

    print(f"Generated {len(services)} services")
    print(f"Generated {len(providers)} payment providers")

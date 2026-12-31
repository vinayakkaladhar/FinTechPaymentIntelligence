
import json
import random
from pathlib import Path

from faker import Faker

from config import RANDOM_SEED, TOTAL_PARTNERS

random.seed(RANDOM_SEED)
fake = Faker()
Faker.seed(RANDOM_SEED)

COUNTRIES = {
    "India": "INR",
    "United States": "USD",
    "United Kingdom": "GBP",
    "Germany": "EUR",
    "France": "EUR",
    "Australia": "AUD",
    "Singapore": "SGD",
    "Canada": "CAD",
}

INDUSTRIES = [
    "E_COMMERCE",
    "TRAVEL",
    "FOOD_DELIVERY",
    "SUBSCRIPTION",
    "FINANCIAL_SERVICES",
]


def load_json(filename):
    path = Path("data/raw") / filename

    with open(path, "r") as file:
        return json.load(file)


def generate_partners():
    providers = load_json("payment_providers.json")
    services = load_json("services.json")

    payout_services = [
        service for service in services
        if service["name"] in [
            "Partner Payout",
            "Payment Orchestrator",
            "Settlement Service",
        ]
    ]

    partners = []

    for index in range(1, TOTAL_PARTNERS + 1):
        country, currency = random.choice(
            list(COUNTRIES.items())
        )

        selected_providers = random.sample(
            providers,
            k=random.randint(1, 3)
        )

        partner = {
            "partner_id": f"PTR-{index:04}",
            "name": fake.company(),
            "industry": random.choice(INDUSTRIES),
            "country": country,
            "currency": currency,
            "provider_ids": [
                provider["provider_id"]
                for provider in selected_providers
            ],
            "payout_service_id": random.choice(
                payout_services
            )["service_id"],
            "status": random.choice(
                ["ACTIVE", "ACTIVE", "ACTIVE", "SUSPENDED"]
            ),
        }

        partners.append(partner)

    return partners


def main():
    partners = generate_partners()

    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / "partners.json", "w") as file:
        json.dump(partners, file, indent=4)

    print(f"Generated {len(partners)} partners")

    print("\nSample partner:")
    print(json.dumps(partners[0], indent=4))


if __name__ == "__main__":
    main()

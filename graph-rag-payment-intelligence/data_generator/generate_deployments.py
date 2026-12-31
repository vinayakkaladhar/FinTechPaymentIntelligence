
import json
import random
from pathlib import Path

import pandas as pd

from config import RANDOM_SEED, TOTAL_DEPLOYMENTS

random.seed(RANDOM_SEED)

CHANGE_TYPES = [
    "FEATURE_RELEASE",
    "BUG_FIX",
    "PERFORMANCE_IMPROVEMENT",
    "CONFIGURATION_CHANGE",
    "DATABASE_MIGRATION",
    "SECURITY_PATCH",
]

CHANGE_DESCRIPTIONS = {
    "FEATURE_RELEASE": [
        "Introduced new payment processing capability",
        "Added support for additional payment workflows",
        "Enhanced partner payment configuration",
    ],
    "BUG_FIX": [
        "Fixed transaction status synchronization",
        "Resolved incorrect payout calculations",
        "Fixed duplicate transaction processing",
    ],
    "PERFORMANCE_IMPROVEMENT": [
        "Optimized database query execution",
        "Improved API response time",
        "Reduced processing overhead",
    ],
    "CONFIGURATION_CHANGE": [
        "Updated connection pool configuration",
        "Modified API timeout settings",
        "Changed retry policy configuration",
    ],
    "DATABASE_MIGRATION": [
        "Updated transaction database schema",
        "Added indexes to payment tables",
        "Modified payout database structure",
    ],
    "SECURITY_PATCH": [
        "Updated authentication dependencies",
        "Patched security vulnerabilities",
        "Improved service access controls",
    ],
}


def load_services():
    with open("data/raw/services.json", "r") as file:
        return json.load(file)


def generate_deployments():
    services = load_services()
    deployments = []

    for index in range(1, TOTAL_DEPLOYMENTS + 1):
        service = random.choice(services)
        change_type = random.choice(CHANGE_TYPES)

        major = random.randint(1, 3)
        minor = random.randint(0, 9)

        deployment = {
            "deployment_id": f"DEP-{index:04}",
            "service_id": service["service_id"],
            "service_name": service["name"],
            "previous_version": f"{major}.{minor}.0",
            "new_version": f"{major}.{minor + 1}.0",
            "change_type": change_type,
            "change_description": random.choice(
                CHANGE_DESCRIPTIONS[change_type]
            ),
            "environment": "PRODUCTION",
            "status": random.choices(
                ["SUCCESS", "FAILED", "ROLLED_BACK"],
                weights=[92, 3, 5],
                k=1,
            )[0],
            "deployed_at": (
                pd.Timestamp("2026-01-01")
                + pd.Timedelta(
                    seconds=random.randint(0, 31536000)
                )
            ).isoformat(),
        }

        deployments.append(deployment)

    return deployments


def main():
    deployments = generate_deployments()

    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / "deployments.json", "w") as file:
        json.dump(deployments, file, indent=4)

    print(f"Generated {len(deployments)} deployments")
    print("\nSample deployment:")
    print(json.dumps(deployments[0], indent=4))



if __name__ == "__main__":
    main()

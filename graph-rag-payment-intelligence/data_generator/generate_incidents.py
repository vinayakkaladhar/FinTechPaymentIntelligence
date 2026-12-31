
import json
import random
from pathlib import Path

import pandas as pd

from config import RANDOM_SEED, TOTAL_INCIDENTS

random.seed(RANDOM_SEED)

ROOT_CAUSES = {
    "CONFIGURATION_CHANGE": {
        "description": "Incorrect service configuration introduced during deployment",
        "error_code": "TIMEOUT",
    },
    "PERFORMANCE_IMPROVEMENT": {
        "description": "Performance regression caused by inefficient resource utilization",
        "error_code": "HIGH_LATENCY",
    },
    "DATABASE_MIGRATION": {
        "description": "Database schema or migration issue caused transaction processing failures",
        "error_code": "DATABASE_ERROR",
    },
    "BUG_FIX": {
        "description": "Application regression introduced by a code change",
        "error_code": "APPLICATION_ERROR",
    },
    "FEATURE_RELEASE": {
        "description": "New feature introduced an unexpected payment validation issue",
        "error_code": "VALIDATION_ERROR",
    },
    "SECURITY_PATCH": {
        "description": "Authentication or authorization configuration issue",
        "error_code": "AUTHENTICATION_ERROR",
    },
}


def load_json(filename):
    with open(Path("data/raw") / filename, "r") as file:
        return json.load(file)


def generate_incidents():
    deployments = load_json("deployments.json")
    transactions = pd.read_csv("data/raw/transactions.csv")

    transactions["created_at"] = pd.to_datetime(
        transactions["created_at"], utc=True
    )

    incidents = []

    # Choose 50 deployments as the basis for incidents.
    selected_deployments = random.sample(
        deployments,
        k=min(TOTAL_INCIDENTS, len(deployments))
    )

    for index, deployment in enumerate(
        selected_deployments, start=1
    ):
        deployment_time = pd.to_datetime(
            deployment["deployed_at"], utc=True
        )

        # Find transactions occurring within seven days
        # after the deployment.

        # Only consider transactions processed by the deployed service.
        candidates = transactions[
            (transactions["service_id"] == deployment["service_id"])
            & (transactions["created_at"] >= deployment_time)
            & (
                    transactions["created_at"]
                    <= deployment_time + pd.Timedelta(days=7)
            )
            ].copy()

        if candidates.empty:
            candidates = transactions[
                (transactions["service_id"] == deployment["service_id"])
                & (transactions["created_at"] >= deployment_time)
                ].copy()

        if candidates.empty:
            candidates = transactions[
                transactions["service_id"] == deployment["service_id"]
                ].copy()

        transaction_service_id = deployment["service_id"]
        service_candidates = candidates[
            candidates["service_id"] == transaction_service_id
        ]

        affected_count = min(
            random.randint(5, 15),
            len(service_candidates)
        )

        affected = service_candidates.sample(
            n=affected_count,
            random_state=RANDOM_SEED + index
        )

        root_cause = ROOT_CAUSES[deployment["change_type"]]

        incident_time = deployment_time + pd.Timedelta(hours=1)

        incident_id = f"INC-{index:04}"

        # Deliberately inject failures matching the incident.
        for transaction_id in affected["transaction_id"]:
            transactions.loc[
                transactions["transaction_id"] == transaction_id,
                "status"
            ] = "FAILED"

            transactions.loc[
                transactions["transaction_id"] == transaction_id,
                "error_code"
            ] = root_cause["error_code"]

        partner_ids = sorted(
            affected["partner_id"].unique().tolist()
        )

        incident = {
            "incident_id": incident_id,
            "title": (
                f"{deployment['service_name']} "
                f"processing degradation"
            ),
            "severity": random.choice(["P1", "P2", "P2", "P3"]),
            "status": "RESOLVED",
            "caused_by_deployment_id": deployment["deployment_id"],
            "affected_service_id": deployment["service_id"],
            "transaction_service_id": transaction_service_id,
            "incident_time": incident_time.isoformat(),
            "root_cause": root_cause["description"],
            "error_code": root_cause["error_code"],
            "affected_transaction_ids": (
                affected["transaction_id"].tolist()
            ),
            "affected_partner_ids": partner_ids,
            "resolution": (
                "Identified the deployment-related issue, "
                "corrected the configuration or code, "
                "and verified transaction recovery."
            ),
        }

        incidents.append(incident)

    # Save incidents.
    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / "incidents.json", "w") as file:
        json.dump(incidents, file, indent=4)

    # Save the updated transaction statuses and error codes.
    transactions.to_csv(
        output_dir / "transactions.csv",
        index=False
    )

    return incidents


def main():
    incidents = generate_incidents()

    print(f"Generated {len(incidents)} incidents")

    total_affected = sum(
        len(i["affected_transaction_ids"])
        for i in incidents
    )

    print(f"Linked affected transactions: {total_affected}")

    print("\nSample incident:")
    print(json.dumps(incidents[0], indent=4))



if __name__ == "__main__":
    main()

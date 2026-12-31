
import json
import pandas as pd
from pathlib import Path

RAW = Path("data/raw")


def load_json(filename):
    with open(RAW / filename, "r") as file:
        return json.load(file)


def validate_unique_ids(records, field, name):
    ids = [record[field] for record in records]
    duplicates = len(ids) - len(set(ids))

    print(f"{name}: {len(ids)} records | Duplicates: {duplicates}")
    return duplicates == 0


def main():
    services = load_json("services.json")
    providers = load_json("payment_providers.json")
    partners = load_json("partners.json")
    deployments = load_json("deployments.json")
    incidents = load_json("incidents.json")
    transactions = pd.read_csv(RAW / "transactions.csv")

    errors = []

    # 1. Check unique IDs
    checks = [
        (services, "service_id", "Services"),
        (providers, "provider_id", "Providers"),
        (partners, "partner_id", "Partners"),
        (deployments, "deployment_id", "Deployments"),
        (incidents, "incident_id", "Incidents"),
    ]

    for records, field, name in checks:
        if not validate_unique_ids(records, field, name):
            errors.append(f"Duplicate IDs in {name}")

    if transactions["transaction_id"].duplicated().any():
        errors.append("Duplicate transaction IDs")

    # 2. Build lookup sets
    service_ids = {s["service_id"] for s in services}
    provider_ids = {p["provider_id"] for p in providers}
    partner_lookup = {p["partner_id"]: p for p in partners}
    deployment_lookup = {
        d["deployment_id"]: d for d in deployments
    }
    transaction_lookup = transactions.set_index(
        "transaction_id"
    ).to_dict("index")

    # 3. Validate partner references
    for partner in partners:
        if partner["payout_service_id"] not in service_ids:
            errors.append(
                f"Invalid payout service: {partner['partner_id']}"
            )

        for provider_id in partner["provider_ids"]:
            if provider_id not in provider_ids:
                errors.append(
                    f"Invalid provider in {partner['partner_id']}"
                )

    # 4. Validate transaction references
    for txn in transaction_lookup.values():
        partner_id = txn["partner_id"]
        provider_id = txn["provider_id"]

        if partner_id not in partner_lookup:
            errors.append(f"Invalid transaction partner: {partner_id}")
            continue

        if txn["service_id"] not in service_ids:
            errors.append("Invalid transaction service")

        if provider_id not in provider_ids:
            errors.append("Invalid transaction provider")
        elif provider_id not in partner_lookup[partner_id]["provider_ids"]:
            errors.append(
                f"Provider not configured for partner: {partner_id}"
            )

    # 5. Validate incident relationships
    affected_transaction_count = 0
    non_failed_transactions = 0
    error_code_mismatches = 0

    for incident in incidents:
        deployment_id = incident["caused_by_deployment_id"]
        service_id = incident["affected_service_id"]

        deployment = deployment_lookup.get(deployment_id)

        if deployment is None:
            errors.append(
                f"Missing deployment: {deployment_id}"
            )
        elif deployment["service_id"] != service_id:
            errors.append(
                f"Deployment/service mismatch: {incident['incident_id']}"
            )

        if service_id not in service_ids:
            errors.append(
                f"Missing incident service: {incident['incident_id']}"
            )

        if incident["transaction_service_id"] != service_id:
            errors.append(
                f"Transaction service mismatch: {incident['incident_id']}"
            )

        for txn_id in incident["affected_transaction_ids"]:
            affected_transaction_count += 1
            txn = transaction_lookup.get(txn_id)

            if txn is None:
                errors.append(f"Missing transaction: {txn_id}")
                continue

            if txn["service_id"] != service_id:
                errors.append(
                    f"Wrong service for affected transaction: {txn_id}"
                )

            if txn["partner_id"] not in incident["affected_partner_ids"]:
                errors.append(
                    f"Missing impacted partner: {txn_id}"
                )

            if txn["status"] != "FAILED":
                non_failed_transactions += 1

            # A transaction can be shared by multiple incidents.
            # A later incident may overwrite its error code.
            if txn["error_code"] != incident["error_code"]:
                error_code_mismatches += 1

        for partner_id in incident["affected_partner_ids"]:
            if partner_id not in partner_lookup:
                errors.append(
                    f"Missing incident partner: {partner_id}"
                )

    # 6. Report
    print("\n--- Dataset Validation ---")
    print("Transactions:", len(transactions))
    print("Affected transaction links:", affected_transaction_count)
    print("Affected transactions not marked FAILED:", non_failed_transactions)
    print("Error-code mismatches (possible overlapping incidents):", error_code_mismatches)

    if errors:
        print(f"\nFAILED: {len(errors)} integrity issues")
        for error in errors[:20]:
            print("-", error)
    else:
        print("\nPASSED: All structural integrity checks passed.")

    if non_failed_transactions:
        print("WARNING: Some incident-linked transactions are not FAILED.")


if __name__ == "__main__":
    main()

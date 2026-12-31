
import json
from pathlib import Path

import pandas as pd


RAW_DIR = Path("data/raw")
DOCS_DIR = Path("data/documents")


def load_json(filename):
    with open(RAW_DIR / filename, "r") as file:
        return json.load(file)


def save_document(category, filename, content):
    output_dir = DOCS_DIR / category
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / filename, "w") as file:
        file.write(content)


def generate_incident_reports():
    incidents = load_json("incidents.json")
    deployments = load_json("deployments.json")
    services = load_json("services.json")
    partners = load_json("partners.json")

    deployment_lookup = {
        d["deployment_id"]: d for d in deployments
    }
    service_lookup = {
        s["service_id"]: s for s in services
    }
    partner_lookup = {
        p["partner_id"]: p for p in partners
    }

    for incident in incidents:
        deployment = deployment_lookup[
            incident["caused_by_deployment_id"]
        ]

        service = service_lookup[
            incident["affected_service_id"]
        ]

        affected_partners = [
            partner_lookup[pid]
            for pid in incident["affected_partner_ids"]
            if pid in partner_lookup
        ]

        partner_details = "\n".join(
            f"- {p['name']} ({p['partner_id']}), "
            f"Country: {p['country']}"
            for p in affected_partners
        )

        transaction_details = "\n".join(
            f"- {txn_id}"
            for txn_id in incident["affected_transaction_ids"]
        )

        content = f"""# Incident Investigation Report: {incident['incident_id']}

## Incident Overview

- Incident ID: {incident['incident_id']}
- Title: {incident['title']}
- Severity: {incident['severity']}
- Status: {incident['status']}
- Incident Time: {incident['incident_time']}

## Affected Service

- Service ID: {service['service_id']}
- Service Name: {service['name']}

## Related Deployment

- Deployment ID: {deployment['deployment_id']}
- Previous Version: {deployment['previous_version']}
- New Version: {deployment['new_version']}
- Change Type: {deployment['change_type']}
- Change Description: {deployment['change_description']}
- Deployment Time: {deployment['deployed_at']}

## Observed Error

Error Code: {incident['error_code']}

## Root Cause

{incident['root_cause']}

## Affected Transactions

{transaction_details}

## Impacted Partners

{partner_details}

## Resolution

{incident['resolution']}

## Investigation Evidence

The incident record links this incident to deployment
{deployment['deployment_id']} and service {service['service_id']}.
The transaction and partner identifiers above are the
ground-truth affected entities in the synthetic dataset.

This is synthetic investigation data generated for the
PayFlow Graph RAG project.
"""

        save_document(
            "incidents",
            f"{incident['incident_id']}.md",
            content
        )


def generate_architecture_documents():
    services = load_json("services.json")
    providers = load_json("payment_providers.json")

    # Divide services into five documentation groups.
    groups = [
        services[i:i + 6]
        for i in range(0, len(services), 6)
    ]

    provider_list = "\n".join(
        f"- {p['name']} ({p['provider_id']})"
        for p in providers
    )

    for index, group in enumerate(groups, start=1):
        service_list = "\n".join(
            f"- {s['name']} ({s['service_id']}) "
            f"| Criticality: {s['criticality']} "
            f"| Team: {s['team']}"
            for s in group
        )

        content = f"""# PayFlow Architecture Reference {index}

## Platform Overview

PayFlow is a fictional fintech platform for payment
processing and partner payouts.

## Services in This Reference

{service_list}

## Configured Payment Providers

{provider_list}

## Architecture Notes

These services and providers are represented as structured
entities in the PayFlow synthetic dataset.

Their relationships are maintained in the structured data.
Do not infer service dependencies solely from their names.

This document is part of the synthetic PayFlow project.
"""

        save_document(
            "architecture",
            f"architecture_reference_{index}.md",
            content
        )


def generate_runbooks():
    runbooks = {
        "payment_failure_runbook.md": """
# Runbook: Payment Failure Investigation

## Objective

Investigate failed payment transactions.

## Investigation Steps

1. Identify the affected transaction IDs.
2. Check transaction status and error codes.
3. Identify the associated partner.
4. Identify the payment provider.
5. Identify the processing service.
6. Check related incidents.
7. Check deployments preceding the incident.
8. Review the relevant troubleshooting documentation.

## Important Evidence

Use transaction IDs, incident IDs, deployment IDs and
service IDs to correlate evidence.

Do not assume that a deployment caused an incident
without supporting evidence.
""",
        "partner_payout_runbook.md": """
# Runbook: Partner Payout Investigation

## Objective

Investigate delayed or failed partner payouts.

## Investigation Steps

1. Identify affected partner IDs.
2. Retrieve their payout-related transactions.
3. Check transaction statuses and error codes.
4. Identify associated payment providers.
5. Inspect the responsible payout and settlement services.
6. Look for related incidents.
7. Review deployments associated with affected services.

## Expected Investigation Output

- Impacted partners
- Affected transactions
- Related services
- Relevant providers
- Related incidents
- Evidence-backed root cause
""",
        "deployment_investigation_runbook.md": """
# Runbook: Deployment-Related Incident Investigation

## Objective

Investigate whether a production deployment is associated
with a service incident.

## Investigation Steps

1. Identify the affected service.
2. Retrieve its deployment history.
3. Compare deployment and incident timestamps.
4. Inspect deployment change descriptions.
5. Review error patterns after deployment.
6. Identify affected transactions and partners.
7. Compare the evidence with the incident record.

## Important

Temporal correlation alone does not establish causation.
Use the incident record and supporting evidence.
"""
    }

    for filename, content in runbooks.items():
        save_document("runbooks", filename, content.strip())


def generate_troubleshooting_documents():
    documents = {
        "transaction_error_codes.md": """
# Troubleshooting: Transaction Error Codes

## TIMEOUT

A transaction did not complete within the expected time.

Investigate service latency, timeout configuration,
provider responsiveness and related deployments.

## HIGH_LATENCY

The processing path experienced elevated response times.

Investigate service performance, resource utilization
and recent changes.

## DATABASE_ERROR

A database operation failed.

Investigate database connectivity, schema changes,
migrations and query execution.

## APPLICATION_ERROR

The application encountered an unexpected error.

Investigate application logs, code changes and
deployment history.

## VALIDATION_ERROR

A transaction failed validation.

Investigate request data, business rules and
validation changes.

## AUTHENTICATION_ERROR

Authentication or authorization failed.

Investigate credentials, token validation and
access configuration.
""",
        "incident_correlation_guide.md": """
# Troubleshooting: Incident Correlation

## Objective

Correlate incidents with services, deployments,
transactions and partners.

## Correlation Fields

- incident_id
- deployment_id
- service_id
- transaction_id
- partner_id
- provider_id
- error_code
- timestamps

## Investigation Approach

1. Start with the incident or affected transaction.
2. Identify the associated service.
3. Retrieve related deployments.
4. Compare timestamps.
5. Follow transaction-to-partner relationships.
6. Follow partner-to-provider relationships.
7. Retrieve supporting incident reports and runbooks.

## Evidence Rules

Use stable IDs to connect entities.

Do not infer a relationship simply because two records
have similar names or occur around the same time.
"""
    }

    for filename, content in documents.items():
        save_document(
            "troubleshooting",
            filename,
            content.strip()
        )


def main():
    generate_incident_reports()
    generate_architecture_documents()
    generate_runbooks()
    generate_troubleshooting_documents()

    total = sum(
        1 for path in DOCS_DIR.rglob("*.md")
    )

    print(f"Generated {total} Markdown documents")

    for folder in DOCS_DIR.iterdir():
        if folder.is_dir():
            count = len(list(folder.glob("*.md")))
            print(f"{folder.name}: {count} documents")

    documents = list(
        Path("data/documents").rglob("*.md")
    )

    print("Total documents:", len(documents))

    for document in documents[:5]:
        print("new",document)


if __name__ == "__main__":
    main()

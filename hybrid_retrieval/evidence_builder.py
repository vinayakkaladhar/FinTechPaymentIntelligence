def build_evidence(result):
    """Turn a retrieval result into the text the language model reads."""

    sections = ["DOCUMENT EVIDENCE"]

    for index, document in enumerate(result["documents"], start=1):
        sections.append(
            f"Document {index}\n"
            f"Source: {document.metadata.get('source', 'Unknown')}\n"
            f"{document.page_content}"
        )

    incidents = result["graph_results"]
    sections.append(f"INCIDENT RECORDS ({len(incidents)} found)")

    for incident in incidents:
        sections.append(
            f"Incident ID: {incident['incident_id']}\n"
            f"Title: {incident['title']}\n"
            f"Severity: {incident['severity']}\n"
            f"Root cause: {incident['root_cause']}\n"
            f"Error code: {incident['error_code']}\n"
            f"Service: {incident['service']}\n"
            f"Deployment: {incident['deployment_id']} "
            f"({incident['change_type']}: {incident['change_description']})\n"
            f"Linked transactions of all types: "
            f"{incident['transaction_count']}\n"
            f"Linked partners: {incident['partner_count']}"
        )

    transactions = result["failed_transactions"]
    rows = [
        f"VERIFIED FAILED TRANSACTIONS ({len(transactions)} found)",
        "incident | transaction | type | partner | provider | amount",
    ]

    for item in transactions:
        rows.append(
            f"{item['incident_id']} | {item['transaction_id']} | "
            f"{item['transaction_type']} | "
            f"{item['partner_id']} {item['partner_name']} | "
            f"{item['provider']} | {item['amount']} {item['currency']}"
        )

    sections.append("\n".join(rows))

    unlinked = result["unlinked_failures"]

    if unlinked:
        total = sum(item["count"] for item in unlinked)
        breakdown = ", ".join(
            f"{item['error_code']}: {item['count']}" for item in unlinked
        )
        sections.append(
            f"MATCHING FAILURES NOT LINKED TO ANY INCIDENT: {total}\n"
            f"By error code: {breakdown}"
        )

    return "\n\n".join(sections)

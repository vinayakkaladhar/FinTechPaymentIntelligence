
def build_evidence(retrieval_result):

    evidence_sections = []

    # 1. Document evidence from Chroma
    evidence_sections.append("DOCUMENT EVIDENCE")

    for index, document in enumerate(
        retrieval_result["documents"], start=1
    ):
        source = document.metadata.get("source", "Unknown")

        evidence_sections.append(
            f"""
Document {index}
Source: {source}
Content:
{document.page_content}
"""
        )

    # 2. Structured graph evidence from Neo4j
    evidence_sections.append("\nGRAPH EVIDENCE")

    for index, incident in enumerate(
        retrieval_result["graph_results"], start=1
    ):
        evidence_sections.append(
            f"""
Incident {index}
Incident ID: {incident.get('incident_id')}
Title: {incident.get('title')}
Severity: {incident.get('severity')}
Root Cause: {incident.get('root_cause')}
Error Code: {incident.get('error_code')}
Deployment: {incident.get('deployment_id')}
Service: {incident.get('service')}
Affected Transactions: {incident.get('transactions')}
Affected Partners: {incident.get('partners')}
"""
        )

        # 3. Verified failed payout evidence
        evidence_sections.append("\nVERIFIED FAILED PAYOUT EVIDENCE")

        for index, payout in enumerate(
                retrieval_result.get("payout_evidence", []), start=1
        ):
            evidence_sections.append(
                f"""
    Payout {index}
    Incident: {payout.get('incident')}
    Root Cause: {payout.get('root_cause')}
    Transaction: {payout.get('transaction')}
    Partner: {payout.get('partner')}
    Payment Provider: {payout.get('payment_provider')}
    Amount: {payout.get('amount')} {payout.get('currency')}
    Status: {payout.get('status')}
    """
            )

    return "\n".join(evidence_sections)

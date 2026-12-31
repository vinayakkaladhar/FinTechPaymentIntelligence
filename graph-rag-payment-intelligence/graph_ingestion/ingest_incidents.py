import json

from graph_ingestion.neo4j_connection import Neo4jConnection

INCIDENTS_FILE = "data/raw/incidents.json"


def ingest_incidents(db):
    with open(INCIDENTS_FILE, "r") as file:
        incidents = json.load(file)

    query = """
    UNWIND $records AS record

    MERGE (i:Incident {
        incident_id: record.incident_id
    })

    SET i.title = record.title,
        i.severity = record.severity,
        i.status = record.status,
        i.root_cause = record.root_cause,
        i.error_code = record.error_code,
        i.resolution = record.resolution,
        i.incident_time = datetime(
            replace(record.incident_time, ' ', 'T')
        )

    WITH i, record

    MATCH (s:Service {
        service_id: record.affected_service_id
    })
    MERGE (i)-[:AFFECTS]->(s)

    WITH i, record

    OPTIONAL MATCH (d:Deployment {
        deployment_id: record.caused_by_deployment_id
    })
    FOREACH (_ IN CASE WHEN d IS NOT NULL THEN [1] ELSE [] END |
        MERGE (i)-[:CAUSED_BY_DEPLOYMENT]->(d)
    )

    WITH i, record

    UNWIND record.affected_transaction_ids AS transaction_id
    OPTIONAL MATCH (t:Transaction {
        transaction_id: transaction_id
    })
    FOREACH (_ IN CASE WHEN t IS NOT NULL THEN [1] ELSE [] END |
        MERGE (i)-[:IMPACTS_TRANSACTION]->(t)
    )

    WITH i, record

    UNWIND record.affected_partner_ids AS partner_id
    OPTIONAL MATCH (p:Partner {
        partner_id: partner_id
    })
    FOREACH (_ IN CASE WHEN p IS NOT NULL THEN [1] ELSE [] END |
        MERGE (i)-[:IMPACTS_PARTNER]->(p)
    )
    """

    db.execute_query(query, {"records": incidents})

    print(f"Successfully processed {len(incidents)} incidents")


def main():
    db = Neo4jConnection()

    try:
        ingest_incidents(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
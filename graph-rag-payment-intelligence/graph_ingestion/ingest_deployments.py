import json

from graph_ingestion.neo4j_connection import Neo4jConnection

DEPLOYMENTS_FILE = "data/raw/deployments.json"


def ingest_deployments(db):
    with open(DEPLOYMENTS_FILE, "r") as file:
        deployments = json.load(file)

    query = """
    UNWIND $records AS record

    MATCH (service:Service {
        service_id: record.service_id
    })

    MERGE (d:Deployment {
        deployment_id: record.deployment_id
    })

    SET d.previous_version = record.previous_version,
        d.new_version = record.new_version,
        d.change_type = record.change_type,
        d.change_description = record.change_description,
        d.environment = record.environment,
        d.status = record.status,
        d.deployed_at = datetime(
            replace(record.deployed_at, ' ', 'T')
        )

    MERGE (d)-[:DEPLOYED_TO]->(service)
    """

    db.execute_query(query, {"records": deployments})

    print(f"Successfully ingested {len(deployments)} deployments")


def main():
    db = Neo4jConnection()

    try:
        ingest_deployments(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
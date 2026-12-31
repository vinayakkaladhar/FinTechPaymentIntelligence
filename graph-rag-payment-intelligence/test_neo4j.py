import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

uri = os.getenv("NEO4J_URI")
username = os.getenv("NEO4J_USERNAME")
password = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(
    uri,
    auth=(username, password)
)

try:
    driver.verify_connectivity()
    print("Successfully connected to Neo4j!")

    with driver.session() as session:
        result = session.run("RETURN 'PayFlow Graph RAG' AS message")
        print(result.single()["message"])

finally:
    driver.close()
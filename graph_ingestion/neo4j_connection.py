
import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()


class Neo4jConnection:

    def __init__(self):
        self.driver = GraphDatabase.driver(
            os.getenv("NEO4J_URI"),
            auth=(
                os.getenv("NEO4J_USERNAME"),
                os.getenv("NEO4J_PASSWORD")
            )
        )

        self.driver.verify_connectivity()

    def execute_query(self, query, parameters=None):
        with self.driver.session(
                database=os.getenv("NEO4J_DATABASE", "neo4j")
        ) as session:
            result = session.run(query, parameters or {})
            records = list(result)
            return records

    def close(self):
        self.driver.close()

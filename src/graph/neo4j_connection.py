from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Neo4j Aura credentials
URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")

# Create Neo4j driver
driver = GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
)

def test_connection():
    try:
        driver.verify_connectivity()
        print("Successfully connected to Neo4j Aura!")

        with driver.session() as session:
            result = session.run(
                "MATCH (n) RETURN count(n) AS total_nodes"
            )
            record = result.single()

            print(f"Total nodes in database: {record['total_nodes']}")

    except Exception as e:
        print("Connection failed:")
        print(e)

    finally:
        driver.close()


if __name__ == "__main__":
    test_connection()
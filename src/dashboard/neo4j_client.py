import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from neo4j import GraphDatabase


# Project root
BASE_DIR = Path(__file__).resolve().parents[2]

# Load local environment variables
load_dotenv(BASE_DIR / ".env")


# Read credentials from Streamlit Cloud Secrets
# If unavailable, fall back to local .env
def get_secret(key):
    try:
        return st.secrets[key]
    except Exception:
        return os.getenv(key)


URI = get_secret("NEO4J_URI")
USERNAME = get_secret("NEO4J_USERNAME")
PASSWORD = get_secret("NEO4J_PASSWORD")


class Neo4jClient:

    def __init__(self):

        if not all([URI, USERNAME, PASSWORD]):
            raise ValueError(
                "Neo4j credentials are missing. "
                "Check your .env file or Streamlit Secrets."
            )

        self.driver = GraphDatabase.driver(
            URI,
            auth=(USERNAME, PASSWORD)
        )

        self.driver.verify_connectivity()

    def query(self, cypher, parameters=None):

        with self.driver.session() as session:

            result = session.run(
                cypher,
                parameters or {}
            )

            return [record.data() for record in result]

    def close(self):
        self.driver.close()
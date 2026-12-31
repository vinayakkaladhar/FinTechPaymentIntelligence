"""Shared connections and cached queries for the app's pages."""
import os
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

from graph_ingestion.neo4j_connection import Neo4jConnection
from hybrid_retrieval.answer_generator import AnswerGenerator
from hybrid_retrieval.hybrid_retriever import HybridRetriever

CHROMA_FILE = Path("data/chroma_db/chroma.sqlite3")


@st.cache_resource
def get_database():
    return Neo4jConnection()


@st.cache_resource(show_spinner="Loading the search model...")
def get_retriever():
    return HybridRetriever()


@st.cache_resource
def get_generator():
    return AnswerGenerator()


@st.cache_data(ttl=300, show_spinner=False)
def query_graph(query, parameters=None):
    records = get_database().execute_query(query, parameters)
    return pd.DataFrame([record.data() for record in records])


@st.cache_data(ttl=60, show_spinner="Checking connections...")
def service_status():
    """Service name to (is it working, what to show)."""
    status = {}

    try:
        get_database().driver.verify_connectivity()
        status["Neo4j"] = (True, "Connected")
    except Exception:
        status["Neo4j"] = (False, "Can't connect. Check the settings in .env.")

    try:
        with sqlite3.connect(f"file:{CHROMA_FILE}?mode=ro", uri=True) as db:
            count = db.execute("SELECT count(*) FROM embeddings").fetchone()[0]
        status["Chroma"] = (count > 0, f"{count} passages indexed")
    except sqlite3.Error:
        status["Chroma"] = (False, "Search index not found.")

    # Checking that the key works would mean a paid call, so only look for it.
    has_key = bool(os.getenv("GROQ_API_KEY"))
    status["Groq"] = (
        has_key, "API key set" if has_key else "GROQ_API_KEY is missing."
    )

    return status

from src.rag.embeddings import JobEmbeddingModel
from src.dashboard.neo4j_client import Neo4jClient


def semantic_search(query, top_k=5):

    # Generate query embedding
    model = JobEmbeddingModel()
    query_vector = model.encode_query(query)

    # Connect to Neo4j
    client = Neo4jClient()

    try:
        results = client.query(
            """
            CALL db.index.vector.queryNodes(
                'job_embedding_index',
                $top_k,
                $query_vector
            )
            YIELD node, score

            RETURN
                node.jobId AS job_id,
                node.jobTitle AS job_title,
                node.company AS company,
                node.location AS location,
                node.sector AS sector,
                node.sourceUrl AS source_url,
                score

            ORDER BY score DESC
            """,
            {
                "top_k": top_k,
                "query_vector": query_vector
            }
        )

        return results

    finally:
        client.close()


if __name__ == "__main__":

    query = "Data Analyst with Python, SQL and Power BI"

    print("\nSemantic Search Query:")
    print(query)

    results = semantic_search(query, top_k=5)

    print("\nTop 5 Similar Job Offers")
    print("=" * 70)

    for i, job in enumerate(results, 1):

        print(f"\n{i}. {job['job_title']}")
        print(f"Company: {job['company']}")
        print(f"Location: {job['location']}")
        print(f"Sector: {job['sector']}")
        print(f"Similarity score: {job['score']:.4f}")
        print(f"Source: {job['source_url']}")

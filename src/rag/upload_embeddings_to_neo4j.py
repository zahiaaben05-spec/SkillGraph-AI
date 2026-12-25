from pathlib import Path
import numpy as np

from src.dashboard.neo4j_client import Neo4jClient


# ==========================================
# 1. PATHS AND CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

EMBEDDINGS_FILE = (
    BASE_DIR / "data" / "processed" / "jobs_embeddings_v3.npz"
)

BATCH_SIZE = 100


# ==========================================
# 2. LOAD LOCAL EMBEDDINGS
# ==========================================

print("\nLoading embeddings file...")

data = np.load(EMBEDDINGS_FILE, allow_pickle=True)

job_ids = data["job_ids"].astype(str)
embeddings = data["embeddings"]

print("Job IDs:", len(job_ids))
print("Embeddings shape:", embeddings.shape)


# ==========================================
# 3. LOCAL VALIDATION
# ==========================================

assert len(job_ids) == len(embeddings)
assert len(set(job_ids)) == len(job_ids)
assert embeddings.shape[1] == 384
assert np.isfinite(embeddings).all()

print("\nLocal validation passed!")


# ==========================================
# 4. CONNECT TO NEO4J
# ==========================================

print("\nConnecting to Neo4j...")

client = Neo4jClient()

try:

    print("Connected successfully!")

    # ======================================
    # 5. FETCH GRAPH JOB IDS
    # ======================================

    print("\nFetching Job IDs from Neo4j...")

    graph_records = client.query("""
        MATCH (j:Job)
        RETURN j.jobId AS job_id
    """)

    graph_ids = {
        str(record["job_id"])
        for record in graph_records
        if record["job_id"] is not None
    }

    local_ids = set(job_ids)

    print("Neo4j Job IDs:", len(graph_ids))
    print("Local Job IDs:", len(local_ids))

    # ======================================
    # 6. CHECK ID MATCHING
    # ======================================

    missing_in_graph = local_ids - graph_ids
    missing_locally = graph_ids - local_ids

    if missing_in_graph or missing_locally:

        print("\nID MISMATCH DETECTED!")
        print("Local IDs missing in Neo4j:", len(missing_in_graph))
        print("Neo4j IDs missing locally:", len(missing_locally))

        raise ValueError(
            "Upload cancelled. Job IDs do not match."
        )

    print("\nAll Job IDs match perfectly!")

    # ======================================
    # 7. UPLOAD EMBEDDINGS IN BATCHES
    # ======================================

    print("\nUploading embeddings to Neo4j...")

    total_updated = 0

    for start in range(0, len(job_ids), BATCH_SIZE):

        end = min(start + BATCH_SIZE, len(job_ids))

        batch = [
            {
                "job_id": str(job_ids[i]),
                "embedding": embeddings[i].astype(float).tolist()
            }
            for i in range(start, end)
        ]

        result = client.query("""
            UNWIND $rows AS row

            MATCH (j:Job {jobId: row.job_id})

            SET j.embedding = row.embedding

            RETURN count(j) AS updated
        """, {"rows": batch})

        updated = result[0]["updated"] if result else 0

        if updated != len(batch):
            raise RuntimeError(
                f"Batch update mismatch: expected {len(batch)}, "
                f"updated {updated}"
            )

        total_updated += updated

        print(
            f"Progress: {total_updated}/{len(job_ids)} "
            f"jobs updated"
        )

    print("\n======================================")
    print("EMBEDDING UPLOAD COMPLETED!")
    print("======================================")
    print("Total jobs updated:", total_updated)
    print("Vector dimension:", embeddings.shape[1])
    print("Neo4j property: Job.embedding")
    print("======================================")

finally:

    client.close()
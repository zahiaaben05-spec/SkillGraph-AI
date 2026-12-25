from pathlib import Path

import numpy as np
import pandas as pd

from src.rag.embeddings import JobEmbeddingModel


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "data" / "processed" / "jobs_valid_v3.csv"

OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "jobs_embeddings_v3.npz"


# ==========================================
# 2. LOAD JOB DATA
# ==========================================

print("\nLoading job dataset...")

df = pd.read_csv(INPUT_FILE)

print(f"Total jobs loaded: {len(df)}")


# ==========================================
# 3. BUILD ENRICHED TEXT
# ==========================================

def build_job_text(row):

    fields = [
        f"Job Title: {row['job_title']}",
        f"Company: {row['company']}",
        f"Sector: {row['sector']}",
        f"Location: {row['location']}",
        f"Contract Type: {row['contract_type']}",
        f"Education: {row['education']}",
        f"Experience: {row['experience']}",
        f"Job Description: {row['raw_description']}"
    ]

    return "\n".join(
        str(value)
        for value in fields
        if pd.notna(value) and str(value).strip()
    )


print("\nBuilding enriched job texts...")

df["enriched_text"] = df.apply(build_job_text, axis=1)

texts = df["enriched_text"].tolist()

print("Enriched texts created successfully!")


# ==========================================
# 4. GENERATE EMBEDDINGS
# ==========================================

print("\nInitializing embedding model...")

embedding_model = JobEmbeddingModel()

print("\nGenerating embeddings for all jobs...")

embeddings = embedding_model.encode(texts)

print("\nEmbeddings generated successfully!")


# ==========================================
# 5. VALIDATE EMBEDDINGS
# ==========================================

print("\nValidating embeddings...")

print("Embedding shape:", embeddings.shape)
print("Vector dimension:", embeddings.shape[1])

assert embeddings.shape[0] == len(df), "Job count mismatch!"
assert embeddings.shape[1] == 384, "Unexpected embedding dimension!"
assert np.isfinite(embeddings).all(), "Invalid values detected!"


# ==========================================
# 6. SAVE RESULTS
# ==========================================

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

np.savez_compressed(
    OUTPUT_FILE,
    job_ids=df["job_id"].astype(str).to_numpy(),
    embeddings=embeddings,
    texts=df["enriched_text"].to_numpy()
)

print("\n==========================================")
print("JOB EMBEDDINGS PIPELINE COMPLETED!")
print("==========================================")
print(f"Jobs processed: {len(df)}")
print(f"Embedding dimension: {embeddings.shape[1]}")
print(f"Output file: {OUTPUT_FILE}")
print("==========================================")

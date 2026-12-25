import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "processed"

validation_file = DATA_DIR / "job_similarity_validation.csv"
jobs_file = DATA_DIR / "jobs_cleaned.csv"

# ==========================================
# 2. LOAD DATA
# ==========================================

validation = pd.read_csv(validation_file)
jobs = pd.read_csv(jobs_file)

print("=" * 60)
print("SKILLGRAPH AI - IMPROVED JOB SIMILARITY")
print("=" * 60)

# ==========================================
# 3. ORIGINAL RESULTS
# ==========================================

print("\n1. ORIGINAL RESULTS")

print("Total comparisons:", len(validation))

# ==========================================
# 4. APPLY VALIDATION CONDITIONS
# ==========================================

improved = validation.copy()

# Condition 1: Both jobs must have at least 2 extracted skills
improved = improved[
    (improved["job1_total_skills"] >= 2) &
    (improved["job2_total_skills"] >= 2)
]

# Condition 2: At least 2 common skills
improved = improved[
    improved["common_skills_count"] >= 2
]

# Condition 3: Jaccard similarity >= 0.20
improved = improved[
    improved["jaccard_similarity"] >= 0.20
]

# ==========================================
# 5. SORT RESULTS
# ==========================================

improved = improved.sort_values(
    by=["jaccard_similarity", "common_skills_count"],
    ascending=[False, False]
)

# ==========================================
# 6. SAVE IMPROVED RESULTS
# ==========================================

output_file = DATA_DIR / "job_similarity_improved.csv"

improved.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

# ==========================================
# 7. EVALUATION
# ==========================================

print("\n2. IMPROVED RESULTS")

print("Original comparisons:", len(validation))
print("Improved comparisons:", len(improved))

if len(validation) > 0:
    retention = len(improved) / len(validation) * 100
    print("Retained comparisons:", round(retention, 2), "%")

if len(improved) > 0:

    print(
        "\nAverage Jaccard Similarity:",
        round(improved["jaccard_similarity"].mean(), 4)
    )

    print(
        "Average Common Skills:",
        round(improved["common_skills_count"].mean(), 2)
    )

    print(
        "Average Cosine Similarity:",
        round(improved["cosine_similarity"].mean(), 4)
    )

else:
    print("\nNo comparisons satisfy all conditions.")

# ==========================================
# 8. TOP 10 IMPROVED MATCHES
# ==========================================

print("\n3. TOP 10 IMPROVED JOB MATCHES")

columns = [
    "job_title",
    "similar_job_title",
    "jaccard_similarity",
    "common_skills_count",
    "common_skills"
]

if len(improved) > 0:
    print(improved[columns].head(10).to_string(index=False))

# ==========================================
# 9. JOBS WITHOUT VALIDATED MATCHES
# ==========================================

matched_job_ids = improved["job_id"].unique()

all_job_ids = jobs["job_id"].unique()

unmatched_jobs = set(all_job_ids) - set(matched_job_ids)

print("\n4. JOBS WITHOUT VALIDATED MATCHES")

print("Total jobs:", len(all_job_ids))
print("Jobs with validated matches:", len(matched_job_ids))
print("Jobs without validated matches:", len(unmatched_jobs))

# ==========================================
# 10. FINAL SUMMARY
# ==========================================

print("\n" + "=" * 60)
print("IMPROVED JOB SIMILARITY COMPLETED!")
print("=" * 60)

print("Output file:")
print(output_file)
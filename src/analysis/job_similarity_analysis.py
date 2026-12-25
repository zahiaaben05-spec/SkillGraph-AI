import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity


# =====================================
# 1. LOAD DATA
# =====================================

BASE_DIR = Path(__file__).resolve().parents[2]

jobs = pd.read_csv(
    BASE_DIR / "data/processed/jobs_cleaned.csv"
)

skills = pd.read_csv(
    BASE_DIR / "data/processed/job_skills.csv"
)

output_dir = BASE_DIR / "data/processed"
output_dir.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("SKILLGRAPH AI - JOB SIMILARITY ANALYSIS")
print("=" * 60)


# =====================================
# 2. CREATE JOB-SKILL MATRIX
# =====================================

matrix = pd.crosstab(
    skills["job_id"],
    skills["skill"]
)

matrix = (matrix > 0).astype(int)

matrix = matrix.reindex(
    jobs["job_id"],
    fill_value=0
)

print("\n1. JOB-SKILL MATRIX")
print("Shape:", matrix.shape)


# =====================================
# 3. CALCULATE SIMILARITY
# =====================================

print("\n2. CALCULATING JOB SIMILARITY")

similarity_matrix = cosine_similarity(matrix)

similarity_df = pd.DataFrame(
    similarity_matrix,
    index=matrix.index,
    columns=matrix.index
)

print("Similarity matrix shape:", similarity_df.shape)


# =====================================
# 4. CREATE JOB LOOKUP
# =====================================

job_info = jobs[
    ["job_id", "job_title", "company", "wilayas_clean"]
].copy()

job_info = job_info.drop_duplicates(
    subset="job_id"
)

job_lookup = job_info.set_index("job_id")


# =====================================
# 5. EXTRACT TOP SIMILAR JOBS
# =====================================

print("\n3. EXTRACTING TOP SIMILAR JOBS")

similar_jobs = []

TOP_N = 5

for job_id in similarity_df.index:

    scores = similarity_df.loc[job_id].drop(
        index=job_id
    )

    top_matches = scores.sort_values(
        ascending=False
    ).head(TOP_N)

    for similar_job_id, score in top_matches.items():

        similar_jobs.append({

            "job_id": job_id,

            "job_title": job_lookup.loc[
                job_id, "job_title"
            ],

            "company": job_lookup.loc[
                job_id, "company"
            ],

            "similar_job_id": similar_job_id,

            "similar_job_title": job_lookup.loc[
                similar_job_id, "job_title"
            ],

            "similar_company": job_lookup.loc[
                similar_job_id, "company"
            ],

            "similarity_score": round(
                float(score), 4
            )

        })


# =====================================
# 6. SAVE RESULTS
# =====================================

similarity_results = pd.DataFrame(
    similar_jobs
)

similarity_results.to_csv(
    output_dir / "job_similarity_results.csv",
    index=False
)


# =====================================
# 7. DISPLAY EXAMPLES
# =====================================

print("\n4. SIMILARITY EXAMPLES")

for job_id in similarity_df.index[:5]:

    print("\n" + "=" * 45)

    print(
        "JOB:",
        job_lookup.loc[job_id, "job_title"]
    )

    subset = similarity_results[
        similarity_results["job_id"] == job_id
    ]

    print(
        subset[
            [
                "similar_job_title",
                "similarity_score"
            ]
        ].to_string(index=False)
    )


# =====================================
# 8. SUMMARY
# =====================================

print("\n" + "=" * 60)
print("JOB SIMILARITY ANALYSIS COMPLETED!")
print("=" * 60)

print("Total jobs:", len(jobs))
print("Total similarity pairs:", len(similarity_results))

print("\nOUTPUT:")
print("data/processed/job_similarity_results.csv")
# =====================================
# 9. SIMILARITY SCORE EVALUATION
# =====================================

print("\n5. SIMILARITY SCORE EVALUATION")

print(
    similarity_results["similarity_score"].describe()
)

print("\nSimilarity Score Categories:")

print(
    pd.cut(
        similarity_results["similarity_score"],
        bins=[-0.01, 0.25, 0.50, 0.75, 1.00],
        labels=[
            "Very Low",
            "Low",
            "Moderate",
            "High"
        ]
    ).value_counts().sort_index()
)

print("\nEVALUATION COMPLETED!")
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data" / "processed"

jobs_file = DATA_DIR / "jobs_cleaned.csv"
skills_file = DATA_DIR / "job_skills.csv"
similarity_file = DATA_DIR / "job_similarity_results.csv"

# ==========================================
# 2. LOAD DATA
# ==========================================

jobs = pd.read_csv(jobs_file)
skills = pd.read_csv(skills_file)
similarities = pd.read_csv(similarity_file)

print("=" * 60)
print("SKILLGRAPH AI - JOB SIMILARITY VALIDATION")
print("=" * 60)

# ==========================================
# 3. BUILD JOB-SKILL DICTIONARY
# ==========================================

job_skill_dict = (
    skills.groupby("job_id")["skill"]
    .apply(lambda x: set(x.dropna().unique()))
    .to_dict()
)

# ==========================================
# 4. VALIDATE SIMILAR JOB PAIRS
# ==========================================

validation_results = []

for _, row in similarities.iterrows():

    job_id = row["job_id"]
    similar_job_id = row["similar_job_id"]

    skills_1 = job_skill_dict.get(job_id, set())
    skills_2 = job_skill_dict.get(similar_job_id, set())

    common_skills = skills_1.intersection(skills_2)
    unique_skills_1 = skills_1 - skills_2
    unique_skills_2 = skills_2 - skills_1

    union_skills = skills_1.union(skills_2)

    jaccard_score = (
        len(common_skills) / len(union_skills)
        if union_skills else 0
    )

    validation_results.append({

        "job_id": job_id,
        "job_title": row["job_title"],

        "similar_job_id": similar_job_id,
        "similar_job_title": row["similar_job_title"],

        "cosine_similarity": row["similarity_score"],
        "jaccard_similarity": round(jaccard_score, 4),

        "common_skills_count": len(common_skills),
        "common_skills": ", ".join(sorted(common_skills)),

        "job1_only_count": len(unique_skills_1),
        "job1_only_skills": ", ".join(sorted(unique_skills_1)),

        "job2_only_count": len(unique_skills_2),
        "job2_only_skills": ", ".join(sorted(unique_skills_2)),

        "job1_total_skills": len(skills_1),
        "job2_total_skills": len(skills_2)

    })


# ==========================================
# 5. CREATE VALIDATION DATASET
# ==========================================

validation_df = pd.DataFrame(validation_results)

output_file = DATA_DIR / "job_similarity_validation.csv"

validation_df.to_csv(output_file, index=False, encoding="utf-8-sig")

# ==========================================
# 6. VALIDATION SUMMARY
# ==========================================

print("\n1. VALIDATION SUMMARY")

print("Total comparisons:", len(validation_df))

print(
    "Average common skills:",
    round(validation_df["common_skills_count"].mean(), 2)
)

print(
    "Average Jaccard Similarity:",
    round(validation_df["jaccard_similarity"].mean(), 4)
)

print("\n2. COMMON SKILLS DISTRIBUTION")

print(
    validation_df["common_skills_count"]
    .value_counts()
    .sort_index()
)

# ==========================================
# 7. EXAMPLES
# ==========================================

print("\n3. SIMILARITY VALIDATION EXAMPLES")

for _, row in validation_df.head(10).iterrows():

    print("\n" + "-" * 50)

    print("Job:", row["job_title"])
    print("Similar Job:", row["similar_job_title"])

    print("Cosine Similarity:", row["cosine_similarity"])
    print("Jaccard Similarity:", row["jaccard_similarity"])

    print("Common Skills:", row["common_skills"])

    print("Job 1 Only:", row["job1_only_skills"])
    print("Job 2 Only:", row["job2_only_skills"])

# ==========================================
# 8. SAVE RESULTS
# ==========================================

print("\n" + "=" * 60)
print("JOB SIMILARITY VALIDATION COMPLETED!")
print("=" * 60)

print("Output:")
print(output_file)
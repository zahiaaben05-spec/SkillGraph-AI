import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "processed"

jobs_file = DATA_DIR / "jobs_cleaned.csv"
skills_file = DATA_DIR / "job_skills.csv"

# ==========================================
# 2. LOAD DATA
# ==========================================

jobs = pd.read_csv(jobs_file)
skills = pd.read_csv(skills_file)

print("=" * 60)
print("SKILLGRAPH AI - TF-IDF JOB SIMILARITY")
print("=" * 60)

# ==========================================
# 3. BUILD JOB-SKILL DOCUMENTS
# ==========================================

job_skill_dict = (
    skills.groupby("job_id")["skill"]
    .apply(lambda x: sorted(set(x.dropna())))
    .to_dict()
)

jobs["skill_document"] = jobs["job_id"].map(
    lambda job_id: " ".join(job_skill_dict.get(job_id, []))
)

# Keep jobs with at least one extracted skill
jobs_with_skills = jobs[
    jobs["skill_document"].str.strip() != ""
].copy()

print("\n1. DATASET INFORMATION")
print("Total jobs:", len(jobs))
print("Jobs with extracted skills:", len(jobs_with_skills))
print("Unique skills:", skills["skill"].nunique())

# ==========================================
# 4. TF-IDF VECTORIZATION
# ==========================================

vectorizer = TfidfVectorizer(
    tokenizer=str.split,
    preprocessor=None,
    token_pattern=None,
    lowercase=False,
    norm="l2"
)

tfidf_matrix = vectorizer.fit_transform(
    jobs_with_skills["skill_document"]
)

print("\n2. TF-IDF MATRIX")
print("Matrix shape:", tfidf_matrix.shape)

# ==========================================
# 5. CALCULATE COSINE SIMILARITY
# ==========================================

similarity_matrix = cosine_similarity(tfidf_matrix)

print("\n3. SIMILARITY MATRIX")
print("Matrix shape:", similarity_matrix.shape)

# ==========================================
# 6. EXTRACT TOP 5 SIMILAR JOBS
# ==========================================

results = []

job_ids = jobs_with_skills["job_id"].tolist()

for i, job in enumerate(jobs_with_skills.itertuples()):

    scores = similarity_matrix[i].copy()

    # Exclude the job itself
    scores[i] = -1

    top_indices = np.argsort(scores)[::-1][:5]

    for idx in top_indices:

        score = scores[idx]

        if score <= 0:
            continue

        similar_job = jobs_with_skills.iloc[idx]

        results.append({

            "job_id": job.job_id,
            "job_title": job.job_title,
            "company": job.company,

            "similar_job_id": similar_job["job_id"],
            "similar_job_title": similar_job["job_title"],
            "similar_company": similar_job["company"],

            "tfidf_similarity": round(float(score), 4)

        })

tfidf_results = pd.DataFrame(results)

# ==========================================
# 7. SAVE RESULTS
# ==========================================

output_file = DATA_DIR / "tfidf_job_similarity.csv"

tfidf_results.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

# ==========================================
# 8. EVALUATION
# ==========================================

print("\n4. TF-IDF EVALUATION")

print("Total similarity pairs:", len(tfidf_results))

if not tfidf_results.empty:

    print("\nSimilarity Score Statistics:")

    print(
        tfidf_results["tfidf_similarity"].describe()
    )

    print("\nTop 10 TF-IDF Matches:")

    print(
        tfidf_results.sort_values(
            "tfidf_similarity",
            ascending=False
        )[
            [
                "job_title",
                "similar_job_title",
                "tfidf_similarity"
            ]
        ].head(10).to_string(index=False)
    )

# ==========================================
# 9. FINAL SUMMARY
# ==========================================

print("\n" + "=" * 60)
print("TF-IDF JOB SIMILARITY COMPLETED!")
print("=" * 60)

print("Output:")
print(output_file)
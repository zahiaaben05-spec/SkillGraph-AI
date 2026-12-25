import pandas as pd
from pathlib import Path

# ==========================================
# 1. PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "processed"

original_file = DATA_DIR / "job_similarity_validation.csv"
improved_file = DATA_DIR / "job_similarity_improved.csv"
tfidf_file = DATA_DIR / "tfidf_job_similarity.csv"
skills_file = DATA_DIR / "job_skills.csv"

# ==========================================
# 2. LOAD DATA
# ==========================================

original = pd.read_csv(original_file)
improved = pd.read_csv(improved_file)
tfidf = pd.read_csv(tfidf_file)
skills = pd.read_csv(skills_file)

print("=" * 60)
print("SKILLGRAPH AI - MODEL COMPARISON")
print("=" * 60)

# ==========================================
# 3. BUILD SKILL DICTIONARY
# ==========================================

job_skills = (
    skills.groupby("job_id")["skill"]
    .apply(lambda x: set(x.dropna().unique()))
    .to_dict()
)

# ==========================================
# 4. VALIDATE TF-IDF MATCHES
# ==========================================

validation_results = []

for _, row in tfidf.iterrows():

    id1 = row["job_id"]
    id2 = row["similar_job_id"]

    skills1 = job_skills.get(id1, set())
    skills2 = job_skills.get(id2, set())

    common = skills1.intersection(skills2)
    union = skills1.union(skills2)

    jaccard = len(common) / len(union) if union else 0

    validation_results.append({
        "job_id": id1,
        "job_title": row["job_title"],
        "similar_job_id": id2,
        "similar_job_title": row["similar_job_title"],
        "tfidf_similarity": row["tfidf_similarity"],
        "jaccard_similarity": round(jaccard, 4),
        "common_skills_count": len(common),
        "common_skills": ", ".join(sorted(common))
    })

tfidf_validation = pd.DataFrame(validation_results)

# ==========================================
# 5. SAVE VALIDATION
# ==========================================

validation_output = DATA_DIR / "tfidf_similarity_validation.csv"

tfidf_validation.to_csv(
    validation_output,
    index=False,
    encoding="utf-8-sig"
)

# ==========================================
# 6. COMPARE MODELS
# ==========================================

comparison = pd.DataFrame({
    "Model": [
        "Original Cosine",
        "Improved Jaccard",
        "TF-IDF Cosine"
    ],
    "Comparisons": [
        len(original),
        len(improved),
        len(tfidf)
    ],
    "Average Similarity": [
        original["cosine_similarity"].mean(),
        improved["jaccard_similarity"].mean(),
        tfidf["tfidf_similarity"].mean()
    ]
})

print("\n1. MODEL COMPARISON")

print(
    comparison.to_string(index=False)
)

# ==========================================
# 7. TF-IDF VALIDATION STATISTICS
# ==========================================

print("\n2. TF-IDF VALIDATION")

print(
    "Average common skills:",
    round(tfidf_validation["common_skills_count"].mean(), 2)
)

print(
    "Average Jaccard Similarity:",
    round(tfidf_validation["jaccard_similarity"].mean(), 4)
)

print(
    "Matches with only one common skill:",
    (tfidf_validation["common_skills_count"] == 1).sum()
)

print(
    "Matches with at least two common skills:",
    (tfidf_validation["common_skills_count"] >= 2).sum()
)

# ==========================================
# 8. TOP 10 VALIDATED MATCHES
# ==========================================

print("\n3. TOP 10 TF-IDF MATCHES")

top_matches = tfidf_validation.sort_values(
    ["tfidf_similarity", "common_skills_count"],
    ascending=False
)

print(
    top_matches[
        [
            "job_title",
            "similar_job_title",
            "tfidf_similarity",
            "jaccard_similarity",
            "common_skills_count",
            "common_skills"
        ]
    ].head(10).to_string(index=False)
)

# ==========================================
# 9. SAVE MODEL COMPARISON
# ==========================================

comparison["Average Similarity"] = comparison[
    "Average Similarity"
].round(4)

comparison_output = DATA_DIR / "similarity_model_comparison.csv"

comparison.to_csv(
    comparison_output,
    index=False,
    encoding="utf-8-sig"
)

# ==========================================
# 10. FINAL SUMMARY
# ==========================================

print("\n" + "=" * 60)
print("MODEL COMPARISON COMPLETED!")
print("=" * 60)

print("Validation file:", validation_output)
print("Comparison file:", comparison_output)
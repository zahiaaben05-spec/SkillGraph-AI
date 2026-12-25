import pandas as pd
from pathlib import Path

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

print("=" * 55)
print("SKILLGRAPH AI - RECOMMENDATION SYSTEM")
print("=" * 55)


# =====================================
# 2. DEFINE USER PROFILE
# =====================================

user_skills = [
    "Excel",
    "Communication",
    "French",
    "Microsoft Office"
]

print("\nUSER SKILLS:")
print(user_skills)


# =====================================
# 3. PREPARE JOB SKILLS
# =====================================

job_profiles = (
    skills.groupby("job_id")["skill"]
    .apply(lambda x: sorted(set(x)))
    .reset_index(name="required_skills")
)

data = jobs.merge(
    job_profiles,
    on="job_id",
    how="left"
)

data["required_skills"] = data["required_skills"].apply(
    lambda x: x if isinstance(x, list) else []
)


# =====================================
# 4. CALCULATE MATCHING SCORE
# =====================================

def calculate_matching(required_skills):

    required = set(required_skills)
    user = set(user_skills)

    if len(required) == 0:
        return 0, [], []

    matched = sorted(user.intersection(required))
    missing = sorted(required.difference(user))

    score = len(matched) / len(required) * 100

    return round(score, 2), matched, missing


results = data.copy()

results[
    ["matching_score", "matched_skills", "missing_skills"]
] = results["required_skills"].apply(
    lambda x: pd.Series(calculate_matching(x))
)


# =====================================
# 5. RANK JOB RECOMMENDATIONS
# =====================================

recommendations = results[
    results["matching_score"] > 0
].sort_values(
    by="matching_score",
    ascending=False
)

print("\nTOP 20 JOB RECOMMENDATIONS")

print(
    recommendations[
        [
            "job_title",
            "company",
            "wilayas_clean",
            "matching_score",
            "matched_skills"
        ]
    ].head(20).to_string(index=False)
)


# =====================================
# 6. SKILL GAP ANALYSIS
# =====================================

print("\nTOP MISSING SKILLS")

missing_skills = (
    recommendations["missing_skills"]
    .explode()
    .dropna()
    .value_counts()
    .head(20)
)

print(missing_skills)


# =====================================
# 7. SAVE RESULTS
# =====================================

recommendations.to_csv(
    output_dir / "job_recommendations.csv",
    index=False
)

missing_skills.to_csv(
    output_dir / "recommended_skills_to_learn.csv",
    header=["Frequency"]
)

print("\nRECOMMENDATION ANALYSIS COMPLETED!")
print("Files saved successfully.")
# ============================================================
# SKILLGRAPH AI - V3 JOB MATCHING & SKILL GAP ANALYSIS
# ============================================================

from pathlib import Path
import pandas as pd

# ============================================================
# 1. PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR = BASE_DIR / "reports" / "v3" / "job_matching"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

JOBS_FILE = DATA_DIR / "jobs_valid_v3.csv"
SKILLS_FILE = DATA_DIR / "job_skills_v3.csv"


# ============================================================
# 2. USER PROFILE
# ============================================================

# Example profile: you can modify these skills later.

USER_SKILLS = [
    "Excel",
    "Python",
    "SQL",
    "French",
    "Communication"
]

# Normalize user skills
USER_SKILLS = {
    skill.strip().lower()
    for skill in USER_SKILLS
}


# ============================================================
# 3. LOAD DATA
# ============================================================

print("=" * 65)
print("SKILLGRAPH AI - V3 JOB MATCHING")
print("=" * 65)

jobs = pd.read_csv(JOBS_FILE)
skills = pd.read_csv(SKILLS_FILE)

print("\nDATA LOADED")
print("Total jobs:", len(jobs))
print("Job-Skill relationships:", len(skills))
print("User profile skills:", len(USER_SKILLS))


# ============================================================
# 4. PREPARE JOB-SKILL DATA
# ============================================================

skills["skill_normalized"] = (
    skills["skill"]
    .astype(str)
    .str.strip()
    .str.lower()
)

# Remove duplicate Job-Skill relationships
skills = skills.drop_duplicates(
    subset=["job_id", "skill_normalized"]
)

# Group skills by job
job_skill_groups = (
    skills.groupby("job_id")["skill_normalized"]
    .apply(set)
    .to_dict()
)


# ============================================================
# 5. MATCHING CALCULATION
# ============================================================

results = []

for _, job in jobs.iterrows():

    job_id = job["job_id"]

    required_skills = job_skill_groups.get(job_id, set())

    # Jobs without extracted skills cannot be reliably scored
    if len(required_skills) == 0:

        results.append({
            "job_id": job_id,
            "job_title": job["job_title"],
            "company": job["company"],
            "location": job["location"],
            "sector": job["sector"],
            "contract_type": job["contract_type"],
            "total_extracted_skills": 0,
            "matched_skills": "",
            "number_matched": 0,
            "missing_skills": "",
            "number_missing": 0,
            "job_match_score": None,
            "profile_skill_utilization": None,
            "matching_status": "No extracted skills"
        })

        continue

    matched = required_skills.intersection(USER_SKILLS)

    missing = required_skills.difference(USER_SKILLS)

    # Coverage of extracted job skills
    match_score = (
        len(matched) / len(required_skills)
    ) * 100

    # Proportion of user skills found in this job
    profile_utilization = (
        len(matched) / len(USER_SKILLS)
    ) * 100 if USER_SKILLS else 0

    results.append({

        "job_id": job_id,
        "job_title": job["job_title"],
        "company": job["company"],
        "location": job["location"],
        "sector": job["sector"],
        "contract_type": job["contract_type"],

        "total_extracted_skills": len(required_skills),

        "matched_skills": " | ".join(sorted(matched)),
        "number_matched": len(matched),

        "missing_skills": " | ".join(sorted(missing)),
        "number_missing": len(missing),

        "job_match_score": round(match_score, 2),

        "profile_skill_utilization": round(
            profile_utilization, 2
        ),

        "matching_status": "Scored"

    })


# ============================================================
# 6. BUILD RESULTS
# ============================================================

recommendations = pd.DataFrame(results)

scored_jobs = recommendations[
    recommendations["matching_status"] == "Scored"
].copy()

scored_jobs = scored_jobs.sort_values(
    by=["job_match_score", "number_matched", "total_extracted_skills"],
    ascending=[False, False, False]
)

print("\nMATCHING RESULTS")
print("Total jobs:", len(recommendations))
print("Jobs scored:", len(scored_jobs))
print(
    "Jobs without extracted skills:",
    len(recommendations) - len(scored_jobs)
)


# ============================================================
# 7. MATCHING CATEGORIES
# ============================================================

def classify_match(score):

    if score >= 80:
        return "Excellent Match"

    elif score >= 60:
        return "Good Match"

    elif score >= 40:
        return "Moderate Match"

    elif score > 0:
        return "Low Match"

    return "No Match"


scored_jobs["match_category"] = (
    scored_jobs["job_match_score"]
    .apply(classify_match)
)


# ============================================================
# 8. TOP JOB RECOMMENDATIONS
# ============================================================

top_recommendations = scored_jobs.head(20)

print("\nTOP 20 JOB RECOMMENDATIONS")

if len(top_recommendations) > 0:

    print(
        top_recommendations[
            [
                "job_title",
                "company",
                "location",
                "job_match_score",
                "matched_skills",
                "missing_skills"
            ]
        ].to_string(index=False)
    )


# ============================================================
# 9. SKILL GAP ANALYSIS
# ============================================================

missing_skill_records = []

for _, row in scored_jobs.iterrows():

    if row["missing_skills"]:

        missing_list = row["missing_skills"].split(" | ")

        for skill in missing_list:

            missing_skill_records.append({
                "job_id": row["job_id"],
                "job_title": row["job_title"],
                "company": row["company"],
                "missing_skill": skill
            })


skill_gaps = pd.DataFrame(missing_skill_records)

if not skill_gaps.empty:

    skill_gap_frequency = (
        skill_gaps.groupby("missing_skill")
        .agg(
            jobs_requiring_skill=("job_id", "nunique")
        )
        .reset_index()
        .sort_values(
            "jobs_requiring_skill",
            ascending=False
        )
    )

else:

    skill_gap_frequency = pd.DataFrame(
        columns=["missing_skill", "jobs_requiring_skill"]
    )


# ============================================================
# 10. MATCHING STATISTICS
# ============================================================

if not scored_jobs.empty:

    category_statistics = (
        scored_jobs["match_category"]
        .value_counts()
        .reset_index()
    )

    category_statistics.columns = [
        "Match_Category",
        "Number_of_Jobs"
    ]

    score_statistics = scored_jobs[
        "job_match_score"
    ].describe()

else:

    category_statistics = pd.DataFrame()

    score_statistics = pd.Series(dtype=float)


# ============================================================
# 11. SAVE OUTPUTS
# ============================================================

recommendations.to_csv(
    OUTPUT_DIR / "all_job_matching_results_v3.csv",
    index=False
)

top_recommendations.to_csv(
    OUTPUT_DIR / "top_20_recommendations_v3.csv",
    index=False
)

skill_gaps.to_csv(
    OUTPUT_DIR / "job_skill_gaps_v3.csv",
    index=False
)

skill_gap_frequency.to_csv(
    OUTPUT_DIR / "recommended_skills_to_learn_v3.csv",
    index=False
)

category_statistics.to_csv(
    OUTPUT_DIR / "matching_categories_v3.csv",
    index=False
)

score_statistics.to_csv(
    OUTPUT_DIR / "matching_score_statistics_v3.csv"
)


# ============================================================
# 12. FINAL SUMMARY
# ============================================================

print("\n" + "=" * 65)
print("JOB MATCHING SUMMARY")
print("=" * 65)

print("\nUSER PROFILE:")
print(sorted(USER_SKILLS))

print("\nMATCH CATEGORY DISTRIBUTION:")
print(category_statistics.to_string(index=False))

print("\nTOP 20 RECOMMENDED SKILLS TO LEARN:")

if not skill_gap_frequency.empty:
    print(skill_gap_frequency.head(20).to_string(index=False))
else:
    print("No missing skills found.")

print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR)

print("\nV3 JOB MATCHING COMPLETED!")
print("=" * 65)
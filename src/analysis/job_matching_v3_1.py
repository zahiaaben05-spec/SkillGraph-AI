from pathlib import Path
import pandas as pd
import numpy as np

# ============================================================
# 1. PATHS AND CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

JOBS_FILE = BASE_DIR / "data" / "processed" / "jobs_valid_v3.csv"
SKILLS_FILE = BASE_DIR / "data" / "processed" / "job_skills_v3.csv"

OUTPUT_DIR = BASE_DIR / "reports" / "v3" / "job_matching_v3_1"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Temporary test profile
USER_SKILLS = [
    "Excel",
    "Python",
    "SQL",
    "French",
    "Communication"
]

# A job needs at least 4 extracted skills to be considered
# a high-evidence recommendation.
MIN_SKILLS_EVIDENCE = 4

TOP_N = 20


# ============================================================
# 2. HELPER FUNCTIONS
# ============================================================

def normalize_skill(skill):
    """Normalize skill names for matching."""
    if pd.isna(skill):
        return ""
    return str(skill).strip().lower()


def classify_match(score):
    """Classify the job matching score."""

    if pd.isna(score):
        return "No Extracted Skills"

    if score >= 80:
        return "Excellent Match"
    elif score >= 60:
        return "Good Match"
    elif score >= 40:
        return "Moderate Match"
    elif score > 0:
        return "Low Match"
    else:
        return "No Match"


# ============================================================
# 3. LOAD DATA
# ============================================================

print("=" * 60)
print("SKILLGRAPH AI - JOB MATCHING V3.1")
print("=" * 60)

jobs = pd.read_csv(JOBS_FILE)
job_skills = pd.read_csv(SKILLS_FILE)

print("\nDATA LOADED")
print("Total jobs:", len(jobs))
print("Job-Skill records:", len(job_skills))


# ============================================================
# 4. PREPARE USER PROFILE
# ============================================================

user_skills = {
    normalize_skill(skill)
    for skill in USER_SKILLS
    if normalize_skill(skill)
}

print("\nUSER PROFILE")
print("Profile skills:", USER_SKILLS)
print("Number of profile skills:", len(user_skills))


# ============================================================
# 5. PREPARE JOB SKILLS
# ============================================================

job_skills["skill_normalized"] = (
    job_skills["skill"].apply(normalize_skill)
)

job_skills = job_skills[
    job_skills["skill_normalized"] != ""
].copy()

# Remove duplicate job-skill combinations
job_skills = job_skills.drop_duplicates(
    subset=["job_id", "skill_normalized"]
)

# Group skills by job
skills_by_job = (
    job_skills.groupby("job_id")["skill_normalized"]
    .apply(lambda x: sorted(set(x)))
    .to_dict()
)


# ============================================================
# 6. JOB MATCHING
# ============================================================

results = []

for _, job in jobs.iterrows():

    job_id = job["job_id"]

    extracted_skills = skills_by_job.get(job_id, [])

    total_skills = len(extracted_skills)

    if total_skills == 0:

        matched_skills = []
        missing_skills = []

        match_score = np.nan
        profile_utilization = 0

        evidence_status = "No Extracted Skills"

    else:

        job_skill_set = set(extracted_skills)

        matched_skills = sorted(
            job_skill_set.intersection(user_skills)
        )

        missing_skills = sorted(
            job_skill_set.difference(user_skills)
        )

        number_matched = len(matched_skills)

        # Percentage of job skills covered by the user
        match_score = (
            number_matched / total_skills
        ) * 100

        # Percentage of user's profile skills used in the job
        profile_utilization = (
            number_matched / len(user_skills)
        ) * 100

        if total_skills >= MIN_SKILLS_EVIDENCE:
            evidence_status = "High Evidence"
        else:
            evidence_status = "Limited Evidence"

    number_matched = len(matched_skills)
    number_missing = len(missing_skills)

    results.append({

        "job_id": job_id,
        "job_title": job.get("job_title", ""),
        "company": job.get("company", ""),
        "location": job.get("location", ""),
        "sector": job.get("sector", ""),
        "contract_type": job.get("contract_type", ""),

        "total_extracted_skills": total_skills,

        "matched_skills": " | ".join(matched_skills),
        "number_matched": number_matched,

        "missing_skills": " | ".join(missing_skills),
        "number_missing": number_missing,

        "job_match_score": match_score,
        "profile_skill_utilization": profile_utilization,

        "evidence_status": evidence_status,

        "match_category": classify_match(match_score)

    })


# ============================================================
# 7. CREATE RESULTS DATAFRAME
# ============================================================

matching_results = pd.DataFrame(results)

# Sort recommendations:
# 1. Highest matching score
# 2. Highest number of matched skills
# 3. Most extracted skills (stronger evidence)

matching_results = matching_results.sort_values(
    by=[
        "job_match_score",
        "number_matched",
        "total_extracted_skills"
    ],
    ascending=[False, False, False],
    na_position="last"
).reset_index(drop=True)


# ============================================================
# 8. SEPARATE HIGH-EVIDENCE AND LIMITED-EVIDENCE JOBS
# ============================================================

high_evidence = matching_results[
    matching_results["evidence_status"] == "High Evidence"
].copy()

limited_evidence = matching_results[
    matching_results["evidence_status"] == "Limited Evidence"
].copy()

no_skills = matching_results[
    matching_results["evidence_status"] == "No Extracted Skills"
].copy()

# Keep only jobs with at least one matched skill
high_evidence_recommendations = high_evidence[
    high_evidence["number_matched"] > 0
].copy()

limited_evidence_recommendations = limited_evidence[
    limited_evidence["number_matched"] > 0
].copy()


# ============================================================
# 9. SKILL GAP ANALYSIS
# ============================================================

def calculate_skill_gaps(data):

    skill_counts = {}

    for skills in data["missing_skills"].dropna():

        if not skills:
            continue

        for skill in skills.split(" | "):

            if skill:
                skill_counts[skill] = (
                    skill_counts.get(skill, 0) + 1
                )

    gap_df = pd.DataFrame(
        list(skill_counts.items()),
        columns=["skill", "number_of_jobs_requiring_skill"]
    )

    if not gap_df.empty:

        gap_df = gap_df.sort_values(
            by="number_of_jobs_requiring_skill",
            ascending=False
        ).reset_index(drop=True)

    return gap_df


gaps_all = calculate_skill_gaps(matching_results)

gaps_high_evidence = calculate_skill_gaps(high_evidence)


# ============================================================
# 10. MATCHING CATEGORY STATISTICS
# ============================================================

category_stats = (
    matching_results["match_category"]
    .value_counts()
    .reset_index()
)

category_stats.columns = [
    "match_category",
    "number_of_jobs"
]

category_stats["percentage"] = (
    category_stats["number_of_jobs"]
    / len(matching_results)
) * 100


# ============================================================
# 11. MATCHING SCORE STATISTICS
# ============================================================

score_stats = matching_results[
    "job_match_score"
].describe().to_frame(name="job_match_score")

score_stats.to_csv(
    OUTPUT_DIR / "matching_score_statistics_v3_1.csv"
)


# ============================================================
# 12. EVIDENCE STATISTICS
# ============================================================

evidence_stats = (
    matching_results["evidence_status"]
    .value_counts()
    .reset_index()
)

evidence_stats.columns = [
    "evidence_status",
    "number_of_jobs"
]

evidence_stats["percentage"] = (
    evidence_stats["number_of_jobs"]
    / len(matching_results)
) * 100


# ============================================================
# 13. SAVE OUTPUT FILES
# ============================================================

matching_results.to_csv(
    OUTPUT_DIR / "all_job_matching_results_v3_1.csv",
    index=False
)

high_evidence_recommendations.head(TOP_N).to_csv(
    OUTPUT_DIR / "top_20_high_evidence_recommendations_v3_1.csv",
    index=False
)

limited_evidence_recommendations.head(TOP_N).to_csv(
    OUTPUT_DIR / "top_20_limited_evidence_recommendations_v3_1.csv",
    index=False
)

gaps_all.to_csv(
    OUTPUT_DIR / "recommended_skills_to_learn_all_v3_1.csv",
    index=False
)

gaps_high_evidence.to_csv(
    OUTPUT_DIR / "recommended_skills_to_learn_high_evidence_v3_1.csv",
    index=False
)

category_stats.to_csv(
    OUTPUT_DIR / "matching_categories_v3_1.csv",
    index=False
)

evidence_stats.to_csv(
    OUTPUT_DIR / "evidence_statistics_v3_1.csv",
    index=False
)


# ============================================================
# 14. DISPLAY RESULTS
# ============================================================

print("\n" + "=" * 60)
print("JOB MATCHING V3.1 COMPLETED!")
print("=" * 60)

print("\nDATASET SUMMARY")
print("Total jobs:", len(matching_results))
print("Jobs with extracted skills:", len(matching_results) - len(no_skills))
print("Jobs without extracted skills:", len(no_skills))

print("\nEVIDENCE SUMMARY")
print(evidence_stats.to_string(index=False))

print("\nRECOMMENDATION SUMMARY")
print(
    "High-evidence recommendations:",
    len(high_evidence_recommendations)
)

print(
    "Limited-evidence recommendations:",
    len(limited_evidence_recommendations)
)

print("\nMATCHING CATEGORIES")
print(category_stats.to_string(index=False))

print("\nTOP 10 HIGH-EVIDENCE RECOMMENDATIONS")

if not high_evidence_recommendations.empty:

    print(
        high_evidence_recommendations[
            [
                "job_title",
                "company",
                "job_match_score",
                "number_matched",
                "total_extracted_skills",
                "matched_skills"
            ]
        ].head(10).to_string(index=False)
    )

else:
    print("No high-evidence recommendations found.")


print("\nTOP 10 SKILLS TO LEARN - HIGH EVIDENCE")

if not gaps_high_evidence.empty:
    print(gaps_high_evidence.head(10).to_string(index=False))
else:
    print("No skill gaps available.")


print("\nOUTPUT FOLDER:")
print(OUTPUT_DIR)

print("\nAll V3.1 files saved successfully.")

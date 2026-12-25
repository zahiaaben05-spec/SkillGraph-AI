import pandas as pd
from pathlib import Path

# =====================================
# 1. PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data/processed"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("SKILLGRAPH AI - FINAL DATA INTEGRATION")
print("=" * 60)


# =====================================
# 2. LOAD DATASETS
# =====================================

jobs = pd.read_csv(DATA_DIR / "jobs_cleaned.csv")
skills = pd.read_csv(DATA_DIR / "job_skills.csv")

recommendations = pd.read_csv(
    DATA_DIR / "job_recommendations.csv"
)

clustered = pd.read_csv(
    DATA_DIR / "jobs_clustered.csv"
)

print("\n1. DATASETS LOADED")
print("Jobs:", len(jobs))
print("Job-Skill records:", len(skills))
print("Recommendations:", len(recommendations))
print("Clustered jobs:", len(clustered))


# =====================================
# 3. JOB STATISTICS
# =====================================

total_jobs = jobs["job_id"].nunique()

total_companies = jobs["company"].nunique()

total_locations = jobs["wilayas_clean"].nunique()

total_skills = skills["skill"].nunique()

jobs_with_skills = skills["job_id"].nunique()

jobs_without_skills = total_jobs - jobs_with_skills

skill_coverage = (
    jobs_with_skills / total_jobs * 100
    if total_jobs > 0 else 0
)


# =====================================
# 4. SKILL STATISTICS
# =====================================

top_skills = (
    skills.groupby("skill")["job_id"]
    .nunique()
    .sort_values(ascending=False)
    .reset_index(name="job_offers")
)

top_skills.to_csv(
    DATA_DIR / "final_top_skills.csv",
    index=False
)


# =====================================
# 5. COMPANY STATISTICS
# =====================================

top_companies = (
    jobs.groupby("company")["job_id"]
    .nunique()
    .sort_values(ascending=False)
    .reset_index(name="job_offers")
)

top_companies.to_csv(
    DATA_DIR / "final_top_companies.csv",
    index=False
)


# =====================================
# 6. WILAYA STATISTICS
# =====================================

jobs_by_wilaya = (
    jobs.groupby("wilayas_clean")["job_id"]
    .nunique()
    .sort_values(ascending=False)
    .reset_index(name="job_offers")
)

jobs_by_wilaya.to_csv(
    DATA_DIR / "final_jobs_by_wilaya.csv",
    index=False
)


# =====================================
# 7. CONTRACT STATISTICS
# =====================================

contract_stats = (
    jobs["contract_type_clean"]
    .value_counts()
    .reset_index()
)

contract_stats.columns = [
    "contract_type",
    "job_offers"
]

contract_stats.to_csv(
    DATA_DIR / "final_contract_statistics.csv",
    index=False
)


# =====================================
# 8. CLUSTER STATISTICS
# =====================================

cluster_stats = (
    clustered.groupby("cluster")
    .agg(
        total_jobs=("job_id", "nunique"),
        average_skills=("number_of_skills", "mean")
    )
    .reset_index()
)

cluster_stats["average_skills"] = (
    cluster_stats["average_skills"].round(2)
)

cluster_stats.to_csv(
    DATA_DIR / "final_cluster_statistics.csv",
    index=False
)


# =====================================
# 9. RECOMMENDATION STATISTICS
# =====================================

recommendation_stats = (
    recommendations.groupby("job_title")
    .agg(
        matching_score=("matching_score", "max"),
        number_of_companies=("company", "nunique")
    )
    .reset_index()
    .sort_values("matching_score", ascending=False)
)

recommendation_stats.to_csv(
    DATA_DIR / "final_recommendation_statistics.csv",
    index=False
)


# =====================================
# 10. CREATE KPI SUMMARY
# =====================================

kpis = pd.DataFrame({
    "Metric": [
        "Total Jobs",
        "Total Companies",
        "Total Locations",
        "Total Extracted Skills",
        "Job-Skill Relationships",
        "Jobs With Skills",
        "Jobs Without Skills",
        "Skill Coverage (%)",
        "Recommended Jobs",
        "Number of Clusters"
    ],

    "Value": [
        total_jobs,
        total_companies,
        total_locations,
        total_skills,
        len(skills),
        jobs_with_skills,
        jobs_without_skills,
        round(skill_coverage, 2),
        len(recommendations),
        clustered["cluster"].nunique()
    ]
})

kpis.to_csv(
    REPORT_DIR / "skillgraph_kpis.csv",
    index=False
)


# =====================================
# 11. EXPORT MASTER DATASET
# =====================================

master = jobs.merge(
    skills.groupby("job_id")["skill"]
    .apply(lambda x: ", ".join(sorted(set(x))))
    .reset_index(name="extracted_skills"),
    on="job_id",
    how="left"
)

master = master.merge(
    clustered[["job_id", "cluster"]],
    on="job_id",
        how="left"
)

master["extracted_skills"] = (
    master["extracted_skills"].fillna("")
)

master.to_csv(
    DATA_DIR / "skillgraph_master_dataset.csv",
    index=False
)


# =====================================
# 12. FINAL REPORT
# =====================================

print("\n2. FINAL PROJECT KPIs")
print(kpis.to_string(index=False))

print("\n3. TOP 10 SKILLS")
print(top_skills.head(10).to_string(index=False))

print("\n4. TOP 10 COMPANIES")
print(top_companies.head(10).to_string(index=False))

print("\n5. TOP 10 WILAYAS")
print(jobs_by_wilaya.head(10).to_string(index=False))

print("\n6. CLUSTER DISTRIBUTION")
print(cluster_stats.to_string(index=False))

print("\n" + "=" * 60)
print("FINAL DATA INTEGRATION COMPLETED!")
print("=" * 60)

print("\nMain output:")
print("data/processed/skillgraph_master_dataset.csv")
print("reports/skillgraph_kpis.csv")

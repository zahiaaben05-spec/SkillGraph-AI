# ============================================================
# SKILLGRAPH AI - V3 EXPLORATORY DATA ANALYSIS
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ============================================================
# 1. PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

JOBS_FILE = BASE_DIR / "data" / "processed" / "jobs_valid_v3.csv"
SKILLS_FILE = BASE_DIR / "data" / "processed" / "skills_frequency_v3.csv"

OUTPUT_DIR = BASE_DIR / "reports" / "v3"
FIGURES_DIR = OUTPUT_DIR / "figures"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# 2. LOAD DATA
# ============================================================

jobs = pd.read_csv(JOBS_FILE)
skills = pd.read_csv(SKILLS_FILE)

print("=" * 65)
print("SKILLGRAPH AI - V3 EXPLORATORY DATA ANALYSIS")
print("=" * 65)

print("\nDATASET INFORMATION")
print("-" * 40)

print("Total jobs:", len(jobs))
print("Total extracted skills:", len(skills))
print("Unique job IDs:", jobs["job_id"].nunique())

# ============================================================
# 3. GENERAL STATISTICS
# ============================================================

summary = pd.DataFrame({
    "Metric": [
        "Total Valid Jobs",
        "Unique Companies",
        "Unique Locations",
        "Unique Sectors",
        "Unique Skills",
        "Total Job-Skill Relationships"
    ],
    "Value": [
        len(jobs),
        jobs["company"].nunique(),
        jobs["location"].nunique(),
        jobs["sector"].nunique(),
        skills["skill"].nunique(),
        skills["frequency"].sum()
    ]
})

summary.to_csv(
    OUTPUT_DIR / "general_statistics_v3.csv",
    index=False
)

print("\nGENERAL STATISTICS")
print(summary.to_string(index=False))

# ============================================================
# 4. FUNCTION TO CREATE BAR CHARTS
# ============================================================

def create_bar_chart(data, column, title, filename, top_n=15):

    counts = (
        data[column]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .replace("", "Unknown")
        .value_counts()
        .head(top_n)
        .sort_values()
    )

    plt.figure(figsize=(11, 7))

    counts.plot(kind="barh")

    plt.title(title, fontsize=14, fontweight="bold")
    plt.xlabel("Number of Job Offers")
    plt.ylabel(column.replace("_", " ").title())

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    return counts


# ============================================================
# 5. JOBS BY SECTOR
# ============================================================

sector_counts = create_bar_chart(
    jobs,
    "sector",
    "Job Offers by Sector - V3",
    "jobs_by_sector_v3.png",
    15
)

sector_counts.to_csv(OUTPUT_DIR / "jobs_by_sector_v3.csv")

# ============================================================
# 6. JOBS BY LOCATION
# ============================================================

location_counts = create_bar_chart(
    jobs,
    "location",
    "Job Offers by Location - V3",
    "jobs_by_location_v3.png",
    20
)

location_counts.to_csv(OUTPUT_DIR / "jobs_by_location_v3.csv")

# ============================================================
# 7. CONTRACT TYPES
# ============================================================

contract_counts = create_bar_chart(
    jobs,
    "contract_type",
    "Job Offers by Contract Type - V3",
    "contract_types_v3.png",
    10
)

contract_counts.to_csv(OUTPUT_DIR / "contract_types_v3.csv")

# ============================================================
# 8. POSITION LEVELS
# ============================================================

position_counts = create_bar_chart(
    jobs,
    "position_level",
    "Job Offers by Position Level - V3",
    "position_levels_v3.png",
    15
)

position_counts.to_csv(OUTPUT_DIR / "position_levels_v3.csv")

# ============================================================
# 9. EDUCATION REQUIREMENTS
# ============================================================

education_counts = create_bar_chart(
    jobs,
    "education",
    "Education Requirements - V3",
    "education_requirements_v3.png",
    15
)

education_counts.to_csv(OUTPUT_DIR / "education_requirements_v3.csv")

# ============================================================
# 10. EXPERIENCE REQUIREMENTS
# ============================================================

experience_counts = create_bar_chart(
    jobs,
    "experience",
    "Experience Requirements - V3",
    "experience_requirements_v3.png",
    15
)

experience_counts.to_csv(OUTPUT_DIR / "experience_requirements_v3.csv")

# ============================================================
# 11. MONTHLY JOB PUBLICATIONS
# ============================================================

jobs["date_posted"] = pd.to_datetime(
    jobs["date_posted"],
    errors="coerce"
)

monthly_jobs = (
    jobs.dropna(subset=["date_posted"])
    .assign(month=lambda x: x["date_posted"].dt.to_period("M"))
    .groupby("month")
    .size()
    .reset_index(name="total_jobs")
)

monthly_jobs["month"] = monthly_jobs["month"].astype(str)

monthly_jobs.to_csv(
    OUTPUT_DIR / "monthly_job_publications_v3.csv",
    index=False
)

if not monthly_jobs.empty:

    plt.figure(figsize=(13, 6))

    plt.plot(
        monthly_jobs["month"],
        monthly_jobs["total_jobs"],
        marker="o"
    )

    plt.title("Monthly Job Publications - V3", fontsize=14)
    plt.xlabel("Month")
    plt.ylabel("Number of Job Offers")
    plt.xticks(rotation=45)

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "monthly_job_publications_v3.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

# ============================================================
# 12. TOP 20 SKILLS
# ============================================================

top_skills = (
    skills.sort_values("frequency", ascending=False)
    .head(20)
    .sort_values("frequency")
)

plt.figure(figsize=(11, 8))

plt.barh(
    top_skills["skill"],
    top_skills["frequency"]
)

plt.title("Top 20 Most Requested Skills - V3", fontsize=14)
plt.xlabel("Number of Job Offers")
plt.ylabel("Skill")

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "top_20_skills_v3.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ============================================================
# 13. SAVE TOP SKILLS
# ============================================================

skills.sort_values(
    "frequency",
    ascending=False
).to_csv(
    OUTPUT_DIR / "skills_ranking_v3.csv",
    index=False
)

# ============================================================
# 14. FINAL RESULTS
# ============================================================

print("\n" + "=" * 65)
print("V3 EXPLORATORY ANALYSIS COMPLETED!")
print("=" * 65)

print("\nGENERATED FIGURES:")

for file in sorted(FIGURES_DIR.glob("*.png")):
    print("-", file.name)

print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR)

print("\nTOP 10 SKILLS:")
print(
    skills.sort_values(
        "frequency",
        ascending=False
    )[["skill", "frequency"]].head(10).to_string(index=False)
)

print("\nALL ANALYSIS FILES SAVED SUCCESSFULLY!")
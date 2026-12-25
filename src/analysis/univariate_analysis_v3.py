# ============================================================
# SKILLGRAPH AI - V3 UNIVARIATE STATISTICAL ANALYSIS
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ============================================================
# 1. PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

JOBS_FILE = BASE_DIR / "data" / "processed" / "jobs_valid_v3.csv"
SKILLS_FILE = BASE_DIR / "data" / "processed" / "job_skills_v3.csv"

OUTPUT_DIR = BASE_DIR / "reports" / "v3" / "univariate"
FIGURES_DIR = OUTPUT_DIR / "figures"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# 2. LOAD DATA
# ============================================================

jobs = pd.read_csv(JOBS_FILE)
job_skills = pd.read_csv(SKILLS_FILE)

print("=" * 65)
print("SKILLGRAPH AI - V3 UNIVARIATE ANALYSIS")
print("=" * 65)

# ============================================================
# 3. CATEGORICAL VARIABLES ANALYSIS
# ============================================================

categorical_columns = [
    "sector",
    "location",
    "contract_type",
    "position_level",
    "education",
    "experience"
]

all_results = []

for column in categorical_columns:

    print("\n" + "=" * 65)
    print(f"VARIABLE: {column.upper()}")
    print("=" * 65)

    counts = (
        jobs[column]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .replace("", "Unknown")
        .value_counts()
    )

    percentages = (counts / len(jobs) * 100).round(2)

    result = pd.DataFrame({
        "Category": counts.index,
        "Frequency": counts.values,
        "Percentage": percentages.values
    })

    print(result.to_string(index=False))

    result.to_csv(
        OUTPUT_DIR / f"{column}_distribution_v3.csv",
        index=False
    )

    result["Variable"] = column
    all_results.append(result)

# ============================================================
# 4. SKILLS PER JOB
# ============================================================

skills_per_job = (
    job_skills.groupby("job_id")["skill"]
    .nunique()
)

# Include jobs without extracted skills as zero
skills_per_job = (
    jobs[["job_id"]]
    .drop_duplicates()
    .merge(
        skills_per_job.rename("number_of_skills"),
        on="job_id",
        how="left"
    )
)

skills_per_job["number_of_skills"] = (
    skills_per_job["number_of_skills"]
    .fillna(0)
    .astype(int)
)

print("\n" + "=" * 65)
print("SKILLS PER JOB - DESCRIPTIVE STATISTICS")
print("=" * 65)

print(skills_per_job["number_of_skills"].describe())

skills_per_job.to_csv(
    OUTPUT_DIR / "skills_per_job_v3.csv",
    index=False
)

# Histogram

plt.figure(figsize=(10, 6))

plt.hist(
    skills_per_job["number_of_skills"],
    bins=range(
        0,
        int(skills_per_job["number_of_skills"].max()) + 2
    ),
    edgecolor="black"
)

plt.title("Distribution of Extracted Skills per Job - V3")
plt.xlabel("Number of Extracted Skills")
plt.ylabel("Number of Job Offers")

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "skills_per_job_distribution_v3.png",
    dpi=300
)

plt.close()

# ============================================================
# 5. NUMERICAL VARIABLES
# ============================================================

if "number_of_positions" in jobs.columns:

    positions = pd.to_numeric(
        jobs["number_of_positions"],
        errors="coerce"
    )

    print("\n" + "=" * 65)
    print("NUMBER OF POSITIONS - DESCRIPTIVE STATISTICS")
    print("=" * 65)

    print(positions.describe())

    print("\nMissing values:", positions.isna().sum())

    positions.describe().to_csv(
        OUTPUT_DIR / "number_of_positions_statistics_v3.csv"
    )

# ============================================================
# 6. DATE ANALYSIS
# ============================================================

jobs["date_posted"] = pd.to_datetime(
    jobs["date_posted"],
    errors="coerce"
)

print("\n" + "=" * 65)
print("JOB PUBLICATION DATES")
print("=" * 65)

print("Earliest date:", jobs["date_posted"].min())
print("Latest date:", jobs["date_posted"].max())
print("Missing dates:", jobs["date_posted"].isna().sum())

# ============================================================
# 7. COMBINE CATEGORICAL RESULTS
# ============================================================

combined_results = pd.concat(
    all_results,
    ignore_index=True
)

combined_results.to_csv(
    OUTPUT_DIR / "all_categorical_distributions_v3.csv",
    index=False
)

# ============================================================
# 8. FINAL SUMMARY
# ============================================================

print("\n" + "=" * 65)
print("V3 UNIVARIATE ANALYSIS COMPLETED!")
print("=" * 65)

print("\nTotal jobs:", len(jobs))
print("Total jobs with extracted skills:", (skills_per_job["number_of_skills"] > 0).sum())
print("Jobs without extracted skills:", (skills_per_job["number_of_skills"] == 0).sum())

print("\nMean skills per job:", round(skills_per_job["number_of_skills"].mean(), 2))
print("Median skills per job:", skills_per_job["number_of_skills"].median())
print("Maximum skills per job:", skills_per_job["number_of_skills"].max())

print("\nOutput directory:")
print(OUTPUT_DIR)

print("\nGenerated figures:")

for file in sorted(FIGURES_DIR.glob("*.png")):
    print("-", file.name)

print("\nALL RESULTS SAVED SUCCESSFULLY!")
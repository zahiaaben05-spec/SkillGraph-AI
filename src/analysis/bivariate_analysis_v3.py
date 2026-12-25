# ============================================================
# SKILLGRAPH AI - V3 BIVARIATE ANALYSIS
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from scipy.stats import mannwhitneyu, kruskal, chi2_contingency

# ============================================================
# 1. PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

JOBS_FILE = BASE_DIR / "data/processed/jobs_valid_v3.csv"
SKILLS_FILE = BASE_DIR / "data/processed/job_skills_v3.csv"

OUTPUT_DIR = BASE_DIR / "reports/v3/bivariate"
FIGURES_DIR = OUTPUT_DIR / "figures"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# 2. LOAD DATA
# ============================================================

jobs = pd.read_csv(JOBS_FILE)
job_skills = pd.read_csv(SKILLS_FILE)

# Number of unique extracted skills per job
skills_count = (
    job_skills.groupby("job_id")["skill"]
    .nunique()
    .rename("number_of_skills")
)

jobs = jobs.merge(
    skills_count,
    on="job_id",
    how="left"
)

jobs["number_of_skills"] = (
    jobs["number_of_skills"].fillna(0).astype(int)
)

print("=" * 65)
print("SKILLGRAPH AI - V3 BIVARIATE ANALYSIS")
print("=" * 65)

# ============================================================
# 3. SECTOR VS NUMBER OF SKILLS
# ============================================================

sector_data = jobs.dropna(
    subset=["sector", "number_of_skills"]
).copy()

sector_stats = (
    sector_data.groupby("sector")["number_of_skills"]
    .agg(["count", "mean", "median", "std"])
    .sort_values("median", ascending=False)
)

print("\nSECTOR VS NUMBER OF SKILLS")
print(sector_stats)

sector_stats.to_csv(
    OUTPUT_DIR / "sector_vs_skills_statistics_v3.csv"
)

plt.figure(figsize=(13, 7))

sector_data.boxplot(
    column="number_of_skills",
    by="sector",
    rot=70
)

plt.title("Number of Extracted Skills by Sector - V3")
plt.suptitle("")
plt.xlabel("Sector")
plt.ylabel("Number of Extracted Skills")
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "sector_vs_skills_v3.png",
    dpi=300
)

plt.close()

# Kruskal-Wallis test across sectors
groups = [
    group["number_of_skills"].values
    for _, group in sector_data.groupby("sector")
    if len(group) >= 2
]

if len(groups) >= 2:
    statistic, p_value = kruskal(*groups)

    print("\nKRUSKAL-WALLIS: SECTOR VS SKILLS")
    print("H-statistic:", statistic)
    print("P-value:", p_value)

# ============================================================
# 4. CONTRACT TYPE VS NUMBER OF SKILLS
# ============================================================

contract_data = jobs.dropna(
    subset=["contract_type", "number_of_skills"]
).copy()

contract_stats = (
    contract_data.groupby("contract_type")["number_of_skills"]
    .agg(["count", "mean", "median", "std"])
)

print("\nCONTRACT TYPE VS NUMBER OF SKILLS")
print(contract_stats)

contract_stats.to_csv(
    OUTPUT_DIR / "contract_vs_skills_statistics_v3.csv"
)

plt.figure(figsize=(10, 6))

contract_data.boxplot(
    column="number_of_skills",
    by="contract_type",
    rot=30
)

plt.title("Number of Extracted Skills by Contract Type - V3")
plt.suptitle("")
plt.xlabel("Contract Type")
plt.ylabel("Number of Extracted Skills")
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "contract_vs_skills_v3.png",
    dpi=300
)

plt.close()

# Kruskal-Wallis
contract_groups = [
    group["number_of_skills"].values
    for _, group in contract_data.groupby("contract_type")
    if len(group) >= 2
]

if len(contract_groups) >= 2:
    statistic, p_value = kruskal(*contract_groups)

    print("\nKRUSKAL-WALLIS: CONTRACT VS SKILLS")
    print("H-statistic:", statistic)
    print("P-value:", p_value)

# ============================================================
# 5. POSITION LEVEL VS NUMBER OF SKILLS
# ============================================================

position_data = jobs.dropna(
    subset=["position_level", "number_of_skills"]
).copy()

position_stats = (
    position_data.groupby("position_level")["number_of_skills"]
    .agg(["count", "mean", "median", "std"])
    .sort_values("median", ascending=False)
)

print("\nPOSITION LEVEL VS NUMBER OF SKILLS")
print(position_stats)

position_stats.to_csv(
    OUTPUT_DIR / "position_vs_skills_statistics_v3.csv"
)

plt.figure(figsize=(13, 7))

position_data.boxplot(
    column="number_of_skills",
    by="position_level",
    rot=70
)

plt.title("Number of Extracted Skills by Position Level - V3")
plt.suptitle("")
plt.xlabel("Position Level")
plt.ylabel("Number of Extracted Skills")
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "position_vs_skills_v3.png",
    dpi=300
)

plt.close()

# ============================================================
# 6. TOP SKILLS BY SECTOR
# ============================================================

sector_skill = job_skills.merge(
    jobs[["job_id", "sector"]],
    on="job_id",
    how="inner"
)

top_sector_skills = (
    sector_skill.groupby(["sector", "skill"])
    ["job_id"]
    .nunique()
    .reset_index(name="job_count")
)

top_sector_skills = top_sector_skills.sort_values(
    ["sector", "job_count"],
    ascending=[True, False]
)

top_sector_skills.to_csv(
    OUTPUT_DIR / "top_skills_by_sector_v3.csv",
    index=False
)

print("\nTOP 5 SKILLS BY SECTOR")

for sector in top_sector_skills["sector"].unique():

    print("\n", sector)

    print(
        top_sector_skills[
            top_sector_skills["sector"] == sector
        ].head(5)[["skill", "job_count"]].to_string(index=False)
    )

# ============================================================
# 7. CONTRACT TYPE VS SECTOR - CHI-SQUARE TEST
# ============================================================

contingency = pd.crosstab(
    jobs["sector"],
    jobs["contract_type"]
)

chi2, p_value, dof, expected = chi2_contingency(contingency)

print("\nCONTRACT TYPE VS SECTOR")
print("Chi-square:", chi2)
print("P-value:", p_value)
print("Degrees of freedom:", dof)
print("Minimum expected frequency:", expected.min())
print("Cells with expected frequency < 5:",
      (expected < 5).sum(), "/", expected.size)

# Save contingency table
contingency.to_csv(
    OUTPUT_DIR / "sector_contract_contingency_v3.csv"
)

# ============================================================
# 8. FINAL RESULTS
# ============================================================

print("\n" + "=" * 65)
print("V3 BIVARIATE ANALYSIS COMPLETED!")
print("=" * 65)

print("\nOutput directory:")
print(OUTPUT_DIR)

print("\nGenerated figures:")

for file in sorted(FIGURES_DIR.glob("*.png")):
    print("-", file.name)

print("\nAll results saved successfully!")
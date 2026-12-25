import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# =====================================
# 1. LOAD DATA
# =====================================

BASE_DIR = Path(__file__).resolve().parents[2]

jobs = pd.read_csv(
    BASE_DIR / "data" / "processed" / "jobs_cleaned.csv"
)

skills = pd.read_csv(
    BASE_DIR / "data" / "processed" / "job_skills.csv"
)

output_dir = BASE_DIR / "reports" / "figures"
output_dir.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

# =====================================
# 2. MERGE DATASETS
# =====================================

job_skill_count = (
    skills.groupby("job_id")
    .agg(
        number_of_skills=("skill", "nunique")
    )
    .reset_index()
)

data = jobs.merge(job_skill_count, on="job_id", how="left")

data["number_of_skills"] = data["number_of_skills"].fillna(0)

print("=" * 55)
print("SKILLGRAPH AI - BIVARIATE ANALYSIS")
print("=" * 55)


# =====================================
# 3. SECTOR VS SKILLS
# =====================================

sector_skills = (
    data.groupby("sector")["number_of_skills"]
    .mean()
    .sort_values(ascending=False)
    .head(10)
)

print("\n1. AVERAGE SKILLS BY SECTOR")
print(sector_skills)

plt.figure(figsize=(12, 6))
sns.barplot(x=sector_skills.values, y=sector_skills.index)

plt.title("Average Number of Skills Required by Sector")
plt.xlabel("Average Number of Skills")
plt.ylabel("Sector")
plt.tight_layout()

plt.savefig(output_dir / "sector_vs_skills.png", dpi=300)
plt.show()
plt.close()


# =====================================
# 4. CONTRACT TYPE VS SKILLS
# =====================================

print("\n2. CONTRACT TYPE VS NUMBER OF SKILLS")

plt.figure(figsize=(10, 6))

sns.boxplot(
    data=data,
    x="contract_type_clean",
    y="number_of_skills"
)

plt.title("Number of Skills by Contract Type")
plt.xlabel("Contract Type")
plt.ylabel("Number of Skills")
plt.xticks(rotation=20)

plt.tight_layout()
plt.savefig(output_dir / "contract_vs_skills.png", dpi=300)
plt.show()
plt.close()


# =====================================
# 5. POSITION LEVEL VS SKILLS
# =====================================

print("\n3. POSITION LEVEL VS NUMBER OF SKILLS")

level_skills = (
    data.groupby("position_level_clean")["number_of_skills"]
    .mean()
    .sort_values(ascending=False)
    .head(10)
)

print(level_skills)

plt.figure(figsize=(12, 7))

sns.barplot(
    x=level_skills.values,
    y=level_skills.index
)

plt.title("Average Number of Skills by Position Level")
plt.xlabel("Average Number of Skills")
plt.ylabel("Position Level")

plt.tight_layout()
plt.savefig(output_dir / "position_vs_skills.png", dpi=300)
plt.show()
plt.close()


# =====================================
# 6. FINAL RESULTS
# =====================================

print("\nBIVARIATE ANALYSIS COMPLETED!")
print("Charts saved in:", output_dir)
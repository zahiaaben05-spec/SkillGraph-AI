import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
FILE = BASE_DIR / "data" / "processed" / "jobs_valid_v3.csv"

df = pd.read_csv(FILE)

print("=" * 60)
print("SKILLGRAPH AI - DATA QUALITY ANALYSIS V3")
print("=" * 60)

print("\n1. DATASET OVERVIEW")
print("Rows:", len(df))
print("Columns:", len(df.columns))

print("\n2. MISSING VALUES")
missing = df.isnull().sum()
missing = missing[missing > 0].sort_values(ascending=False)
print(missing if len(missing) else "No missing values")

print("\n3. EMPTY TEXT VALUES")
for col in df.select_dtypes(include="object").columns:
    empty = df[col].fillna("").astype(str).str.strip().eq("").sum()
    if empty > 0:
        print(f"{col}: {empty}")

print("\n4. JOB DESCRIPTION LENGTH")
description = df["raw_description"].fillna("").astype(str)
lengths = description.str.len()

print(lengths.describe())

print("\nJobs with empty descriptions:", (lengths == 0).sum())
print("Jobs with descriptions under 100 characters:", (lengths < 100).sum())

print("\n5. DATE QUALITY")
for col in ["date_posted", "expiration_date"]:
    if col in df.columns:
        dates = pd.to_datetime(df[col], errors="coerce", utc=True)
        print(f"{col}:")
        print("  Valid dates:", dates.notna().sum())
        print("  Invalid or missing dates:", dates.isna().sum())

print("\n6. CATEGORICAL DISTRIBUTIONS")
for col in ["sector", "contract_type", "position_level", "education"]:
    if col in df.columns:
        print(f"\n{col}:")
        print(df[col].value_counts(dropna=False).head(15))

print("\n7. FINAL CHECK")
print("Unique job IDs:", df["job_id"].nunique())
print("Unique source URLs:", df["source_url"].nunique())

print("\nDATA QUALITY ANALYSIS COMPLETED")

print("\n8. VERY SHORT JOB DESCRIPTIONS")

short_jobs = df[
    df["raw_description"].fillna("").astype(str).str.len() < 100
]

for _, row in short_jobs.iterrows():
    print("\nJob ID:", row["job_id"])
    print("Title:", row["job_title"])
    print("Company:", row["company"])
    print("Description:", repr(row["raw_description"]))
    print("URL:", row["source_url"])

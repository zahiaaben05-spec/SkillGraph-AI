import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "data" / "processed" / "all_jobs_full_v3.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "jobs_valid_v3.csv"

# Load raw V3 dataset
df = pd.read_csv(INPUT_FILE)

print("=" * 55)
print("V3 DATA CLEANING")
print("=" * 55)

print(f"Original records: {len(df)}")

# Keep only valid job offers
df["validation_status"] = (
    df["validation_status"].astype(str).str.strip().str.lower()
)

jobs = df[df["validation_status"] == "valid"].copy()

# Remove rows without essential identifiers
jobs = jobs.dropna(subset=["job_id", "job_title", "source_url"])

# Normalize text fields
for col in jobs.select_dtypes(include="object").columns:
    jobs[col] = jobs[col].str.strip()

# Check duplicates
duplicate_ids = jobs["job_id"].duplicated().sum()
duplicate_urls = jobs["source_url"].duplicated().sum()

print(f"Valid records: {len(jobs)}")
print(f"Duplicate IDs: {duplicate_ids}")
print(f"Duplicate URLs: {duplicate_urls}")

# Save clean dataset
jobs.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

print("\nCleaning completed!")
print(f"Saved to: {OUTPUT_FILE}")

import pandas as pd  # type: ignore
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Load datasets
jobs_path = BASE_DIR / "data" / "processed" / "jobs_cleaned.csv"
skills_path = BASE_DIR / "data" / "processed" / "job_skills.csv"

jobs = pd.read_csv(jobs_path)
skills = pd.read_csv(skills_path)

print("=" * 50)
print("SKILLGRAPH AI - EXPLORATORY DATA ANALYSIS")
print("=" * 50)

print("\n1. JOBS DATASET")
print("Shape:", jobs.shape)
print("\nColumns:")
print(jobs.columns.tolist())

print("\n2. SKILLS DATASET")
print("Shape:", skills.shape)
print("\nColumns:")
print(skills.columns.tolist())

print("\n3. FIRST 5 JOBS")
print(jobs.head())

print("\n4. FIRST 5 SKILL RECORDS")
print(skills.head())
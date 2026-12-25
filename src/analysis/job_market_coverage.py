import pandas as pd
import ast
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "data" / "processed" / "skillgraph_master_dataset.csv"

df = pd.read_csv(DATA_PATH)

df = df[df["validation_status"] == "valid"].copy()

print("=" * 60)
print("SKILLGRAPH AI - JOB MARKET COVERAGE AUDIT")
print("=" * 60)

print("\nTotal Valid Jobs:", len(df))


# 1. Job titles analysis

categories = {
    "Data Analyst": ["data analyst", "analyste de données", "analyste data"],
    "Data Scientist": ["data scientist"],
    "Business Analyst": ["business analyst", "analyste métier"],
    "BI Analyst": ["bi analyst", "business intelligence"],
    "Data Engineer": ["data engineer", "ingénieur data"],
    "Statistician": ["statisticien", "statisticienne"],
    "Reporting Analyst": ["reporting analyst"],
    "Other Data Roles": ["data", "données", "données statistiques"]
}

print("\n" + "=" * 60)
print("JOB CATEGORIES")
print("=" * 60)

for category, keywords in categories.items():
    mask = df["job_title"].fillna("").str.lower().apply(
        lambda title: any(k in title for k in keywords)
    )

    print(f"{category}: {mask.sum()}")


# 2. Skills analysis

def parse_skills(value):
    if pd.isna(value) or not str(value).strip():
        return []

    if isinstance(value, list):
        return value

    return [
        skill.strip()
        for skill in str(value).split(",")
        if skill.strip()
    ]

df["skills_list"] = df["extracted_skills"].apply(parse_skills)

all_skills = [
    str(skill).strip()
    for skills in df["skills_list"]
    for skill in skills
]

print("\n" + "=" * 60)
print("TOP 30 EXTRACTED SKILLS")
print("=" * 60)

print(pd.Series(all_skills).value_counts().head(30).to_string())
print("\nRAW EXTRACTED SKILLS EXAMPLES:")
print(df["extracted_skills"].head(10).to_list())

print("\nPARSED SKILLS EXAMPLES:")
print(df["skills_list"].head(10).to_list())

print("\nEXTRACTED SKILLS COLUMN TYPE:")
print(df["extracted_skills"].dtype)

print("\nNON-EMPTY SKILLS:")
print(df["skills_list"].apply(len).gt(0).sum())

# 3. Python and SQL coverage

def has_skill(skills, target):
    return any(str(s).strip().lower() == target.lower() for s in skills)

python_count = df["skills_list"].apply(lambda x: has_skill(x, "Python")).sum()
sql_count = df["skills_list"].apply(lambda x: has_skill(x, "SQL")).sum()

both_count = df["skills_list"].apply(
    lambda x: has_skill(x, "Python") and has_skill(x, "SQL")
).sum()

print("\n" + "=" * 60)
print("PYTHON & SQL COVERAGE")
print("=" * 60)

print("Python jobs:", python_count)
print("SQL jobs:", sql_count)
print("Jobs requiring BOTH:", both_count)


# 4. Data-related keywords in titles and descriptions

keywords = [
    "data analyst",
    "data scientist",
    "business analyst",
    "business intelligence",
    "data analysis",
    "analyse de données",
    "analyse des données",
    "power bi",
    "tableau",
    "statistical analysis",
    "python",
    "sql"
]

print("\n" + "=" * 60)
print("DATA-RELATED JOBS FOUND IN TITLES OR DESCRIPTIONS")
print("=" * 60)

text = (
    df["job_title"].fillna("") + " " +
    df["raw_description"].fillna("")
).str.lower()

mask = text.apply(lambda x: any(k in x for k in keywords))

data_jobs = df[mask]

print("Potentially data-related jobs:", len(data_jobs))

for _, row in data_jobs.iterrows():
    print(f"\nJob: {row['job_title']}")
    print(f"Company: {row['company']}")
    print(f"Location: {row['location']}")


print("\n" + "=" * 60)
print("JOB MARKET COVERAGE AUDIT COMPLETED!")
print("=" * 60)
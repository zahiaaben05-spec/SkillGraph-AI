import pandas as pd
import ast
from pathlib import Path

# ==========================================
# 1. LOAD DATA
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "data" / "processed" / "skillgraph_master_dataset.csv"

df = pd.read_csv(DATA_PATH)

print("=" * 60)
print("SKILLGRAPH AI - DATASET AUDIT")
print("=" * 60)

print("\nTotal Jobs:", len(df))


# ==========================================
# 2. PREPARE TEXT
# ==========================================

df["job_title"] = df["job_title"].fillna("").astype(str)
df["raw_description"] = df["raw_description"].fillna("").astype(str)


def parse_skills(value):
    try:
        if pd.isna(value):
            return []

        if isinstance(value, list):
            return value

        return ast.literal_eval(value)

    except:
        return []


df["skills_list"] = df["extracted_skills"].apply(parse_skills)


# ==========================================
# 3. ANALYZE JOB CATEGORIES
# ==========================================

categories = {
    "Data Analyst": ["data analyst", "analyste de données", "analyste data"],
    "Data Scientist": ["data scientist", "scientist data"],
    "Business Analyst": ["business analyst", "analyste métier"],
    "BI Analyst": ["bi analyst", "business intelligence"],
    "Data Engineer": ["data engineer", "ingénieur data"],
    "Statistician": ["statisticien", "statisticienne", "statistique"],
    "Machine Learning": ["machine learning", "deep learning"],
    "Reporting Analyst": ["reporting analyst", "chargé de reporting"]
}

print("\n" + "=" * 60)
print("JOB CATEGORY ANALYSIS")
print("=" * 60)

for category, keywords in categories.items():

    mask = df["job_title"].str.lower().apply(
        lambda title: any(keyword in title for keyword in keywords)
    )

    print(f"{category}: {mask.sum()} jobs")


# ==========================================
# 4. SKILLS ANALYSIS
# ==========================================

all_skills = []

for skills in df["skills_list"]:
    all_skills.extend([str(skill).strip() for skill in skills])

skills_series = pd.Series(all_skills)

print("\n" + "=" * 60)
print("MOST COMMON SKILLS")
print("=" * 60)

print(skills_series.value_counts().head(30).to_string())


# ==========================================
# 5. PYTHON AND SQL ANALYSIS
# ==========================================

def has_skill(skills, target):
    return any(
        str(skill).strip().lower() == target.lower()
        for skill in skills
    )


python_jobs = df[df["skills_list"].apply(
    lambda x: has_skill(x, "Python")
)]

sql_jobs = df[df["skills_list"].apply(
    lambda x: has_skill(x, "SQL")
)]

python_sql_jobs = df[df["skills_list"].apply(
    lambda x: has_skill(x, "Python") and has_skill(x, "SQL")
)]

print("\n" + "=" * 60)
print("PYTHON & SQL COVERAGE")
print("=" * 60)

print("Jobs requiring Python:", len(python_jobs))
print("Jobs requiring SQL:", len(sql_jobs))
print("Jobs requiring BOTH Python and SQL:", len(python_sql_jobs))


# ==========================================
# 6. SEARCH DATA-RELATED JOBS IN DESCRIPTIONS
# ==========================================

keywords = [
    "data analyst",
    "data analysis",
    "analyse de données",
    "analyste de données",
    "business intelligence",
    "power bi",
    "tableau",
    "python",
    "sql",
    "statistical analysis"
]

mask = df.apply(
    lambda row: any(
        keyword in (
            str(row["job_title"]) + " " +
            str(row["raw_description"])
        ).lower()
        for keyword in keywords
    ),
    axis=1
)

data_related = df[mask]

print("\n" + "=" * 60)
print("DATA-RELATED JOBS")
print("=" * 60)

print("Total potentially data-related jobs:", len(data_related))

print("\nJob titles:")

for title in data_related["job_title"].value_counts().index:
    print("-", title)


# ==========================================
# 7. FINAL REPORT
# ==========================================

print("\n" + "=" * 60)
print("DATASET AUDIT COMPLETED!")
print("=" * 60)
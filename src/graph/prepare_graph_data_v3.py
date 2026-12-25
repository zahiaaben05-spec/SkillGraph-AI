from pathlib import Path
import pandas as pd
import uuid
import re

# ============================================================
# 1. PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

JOBS_FILE = BASE_DIR / "data" / "processed" / "jobs_valid_v3.csv"
SKILLS_FILE = BASE_DIR / "data" / "processed" / "job_skills_v3.csv"

OUTPUT_DIR = BASE_DIR / "data" / "processed" / "graph_v3"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. HELPER FUNCTIONS
# ============================================================

def clean_value(value):
    if pd.isna(value):
        return ""
    return str(value).strip()


def normalize_location(value):
    """Normalize location spelling for consistent graph nodes."""

    value = clean_value(value)

    # Normalize spaces
    value = re.sub(r"\s+", " ", value)

    # Normalize capitalization
    value = value.lower()

    return value


def make_id(prefix, value):
    value = clean_value(value).lower()
    unique_value = f"{prefix}_{value}"

    return str(
        uuid.uuid5(uuid.NAMESPACE_URL, unique_value)
    )


def save_csv(dataframe, filename):
    path = OUTPUT_DIR / filename

    dataframe.to_csv(
        path,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"Saved: {filename} ({len(dataframe)} rows)")


# ============================================================
# 3. LOAD DATA
# ============================================================

print("=" * 60)
print("SKILLGRAPH AI - GRAPH DATA PREPARATION V3")
print("=" * 60)

jobs = pd.read_csv(JOBS_FILE)
job_skills = pd.read_csv(SKILLS_FILE)

print("\nDATA LOADED")
print("Jobs:", len(jobs))
print("Job-Skill records:", len(job_skills))


# ============================================================
# 4. CLEAN DATA
# ============================================================

for column in jobs.columns:
    if jobs[column].dtype == "object":
        jobs[column] = jobs[column].apply(clean_value)

job_skills["skill"] = job_skills["skill"].apply(clean_value)
job_skills["job_id"] = job_skills["job_id"].apply(clean_value)

jobs["job_id"] = jobs["job_id"].apply(clean_value)

jobs = jobs[
    (jobs["job_id"] != "") &
    (jobs["job_title"] != "")
].copy()

jobs = jobs.drop_duplicates(subset=["job_id"])

job_skills = job_skills[
    (job_skills["job_id"] != "") &
    (job_skills["skill"] != "")
].copy()

job_skills = job_skills.drop_duplicates(
    subset=["job_id", "skill"]
)

valid_job_ids = set(jobs["job_id"])

job_skills = job_skills[
    job_skills["job_id"].isin(valid_job_ids)
].copy()

print("\nAFTER CLEANING")
print("Valid jobs:", len(jobs))
print("Valid Job-Skill records:", len(job_skills))


# ============================================================
# 5. CREATE JOB NODES
# ============================================================

jobs["job_node_id"] = jobs["job_id"].apply(
    lambda x: make_id("job", x)
)

job_columns = [
    "job_node_id",
    "job_id",
    "job_title",
    "company",
    "location",
    "sector",
    "date_posted",
    "expiration_date",
    "position_level",
    "number_of_positions",
    "contract_type",
    "education",
    "experience",
    "source_url"
]

job_columns = [
    col for col in job_columns if col in jobs.columns
]

nodes_jobs = jobs[job_columns].copy()

nodes_jobs = nodes_jobs.rename(
    columns={"job_node_id": "job_id_graph"}
)


# ============================================================
# 6. CREATE COMPANY NODES
# ============================================================

companies = jobs[
    jobs["company"] != ""
][["company"]].drop_duplicates().copy()

companies["company_id"] = companies["company"].apply(
    lambda x: make_id("company", x)
)

nodes_companies = companies[
    ["company_id", "company"]
].copy()


# ============================================================
# 7. CREATE SKILL NODES
# ============================================================

skills = job_skills[
    ["skill"]
].drop_duplicates().copy()

skills["skill_id"] = skills["skill"].apply(
    lambda x: make_id("skill", x)
)

nodes_skills = skills[
    ["skill_id", "skill"]
].copy()


# ============================================================
# 8. CREATE LOCATION NODES
# ============================================================

jobs["location_normalized"] = jobs["location"].apply(
    normalize_location
)

locations = jobs[
    jobs["location_normalized"] != ""
][["location_normalized"]].drop_duplicates().copy()

locations["wilaya_id"] = locations[
    "location_normalized"
].apply(
    lambda x: make_id("wilaya", x)
)

nodes_wilayas = locations[
    ["wilaya_id", "location_normalized"]
].copy()

nodes_wilayas = nodes_wilayas.rename(
    columns={"location_normalized": "wilaya"}
)


# ============================================================
# 9. CREATE SECTOR NODES
# ============================================================

sectors = jobs[
    jobs["sector"] != ""
][["sector"]].drop_duplicates().copy()

sectors["sector_id"] = sectors["sector"].apply(
    lambda x: make_id("sector", x)
)

nodes_sectors = sectors[
    ["sector_id", "sector"]
].copy()


# ============================================================
# 10. COMPANY -> JOB
# ============================================================

company_job = jobs[
    jobs["company"] != ""
][["job_id", "company"]].copy()

company_job["company_id"] = company_job["company"].apply(
    lambda x: make_id("company", x)
)

company_job["job_id_graph"] = company_job["job_id"].apply(
    lambda x: make_id("job", x)
)

relationships_company_job = company_job[
    ["company_id", "job_id_graph"]
].copy()

relationships_company_job.columns = [
    "company_id",
    "job_id"
]


# ============================================================
# 11. JOB -> SKILL
# ============================================================

relationships_job_skill = job_skills[
    ["job_id", "skill"]
].copy()

relationships_job_skill["job_id_graph"] = (
    relationships_job_skill["job_id"].apply(
        lambda x: make_id("job", x)
    )
)

relationships_job_skill["skill_id"] = (
    relationships_job_skill["skill"].apply(
        lambda x: make_id("skill", x)
    )
)

relationships_job_skill = relationships_job_skill[
    ["job_id_graph", "skill_id"]
].copy()

relationships_job_skill.columns = [
    "job_id",
    "skill_id"
]


# ============================================================
# 12. JOB -> LOCATION
# ============================================================

job_location = jobs[
    jobs["location_normalized"] != ""
][["job_id", "location_normalized"]].copy()

job_location["job_id_graph"] = job_location["job_id"].apply(
    lambda x: make_id("job", x)
)

job_location["wilaya_id"] = job_location[
    "location_normalized"
].apply(
    lambda x: make_id("wilaya", x)
)

relationships_job_wilaya = job_location[
    ["job_id_graph", "wilaya_id"]
].copy()

relationships_job_wilaya.columns = [
    "job_id",
    "wilaya_id"
]


# ============================================================
# 13. JOB -> SECTOR
# ============================================================

job_sector = jobs[
    jobs["sector"] != ""
][["job_id", "sector"]].copy()

job_sector["job_id_graph"] = job_sector["job_id"].apply(
    lambda x: make_id("job", x)
)

job_sector["sector_id"] = job_sector["sector"].apply(
    lambda x: make_id("sector", x)
)

relationships_job_sector = job_sector[
    ["job_id_graph", "sector_id"]
].copy()

relationships_job_sector.columns = [
    "job_id",
    "sector_id"
]


# ============================================================
# 14. SAVE NODE FILES
# ============================================================

print("\nSAVING NODE FILES")

save_csv(nodes_jobs, "nodes_jobs_v3.csv")
save_csv(nodes_companies, "nodes_companies_v3.csv")
save_csv(nodes_skills, "nodes_skills_v3.csv")
save_csv(nodes_wilayas, "nodes_wilayas_v3.csv")
save_csv(nodes_sectors, "nodes_sectors_v3.csv")


# ============================================================
# 15. SAVE RELATIONSHIP FILES
# ============================================================

print("\nSAVING RELATIONSHIP FILES")

save_csv(
    relationships_company_job,
    "relationships_company_job_v3.csv"
)

save_csv(
    relationships_job_skill,
    "relationships_job_skill_v3.csv"
)

save_csv(
    relationships_job_wilaya,
    "relationships_job_wilaya_v3.csv"
)

save_csv(
    relationships_job_sector,
    "relationships_job_sector_v3.csv"
)


# ============================================================
# 16. FINAL SUMMARY
# ============================================================

total_nodes = (
    len(nodes_jobs) +
    len(nodes_companies) +
    len(nodes_skills) +
    len(nodes_wilayas) +
    len(nodes_sectors)
)

total_relationships = (
    len(relationships_company_job) +
    len(relationships_job_skill) +
    len(relationships_job_wilaya) +
    len(relationships_job_sector)
)

print("\n" + "=" * 60)
print("GRAPH DATA PREPARATION V3 COMPLETED!")
print("=" * 60)

print("\nNODES")
print("Jobs:", len(nodes_jobs))
print("Companies:", len(nodes_companies))
print("Skills:", len(nodes_skills))
print("Locations:", len(nodes_wilayas))
print("Sectors:", len(nodes_sectors))
print("TOTAL NODES:", total_nodes)

print("\nRELATIONSHIPS")
print("Company -> Job:", len(relationships_company_job))
print("Job -> Skill:", len(relationships_job_skill))
print("Job -> Location:", len(relationships_job_wilaya))
print("Job -> Sector:", len(relationships_job_sector))
print("TOTAL RELATIONSHIPS:", total_relationships)

print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR)

print("\nAll graph CSV files generated successfully.")

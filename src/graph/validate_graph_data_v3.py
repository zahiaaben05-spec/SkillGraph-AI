from pathlib import Path
import pandas as pd

# ============================================================
# 1. PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]
GRAPH_DIR = BASE_DIR / "data" / "processed" / "graph_v3"

FILES = {
    "jobs": "nodes_jobs_v3.csv",
    "companies": "nodes_companies_v3.csv",
    "skills": "nodes_skills_v3.csv",
    "wilayas": "nodes_wilayas_v3.csv",
    "sectors": "nodes_sectors_v3.csv",
    "company_job": "relationships_company_job_v3.csv",
    "job_skill": "relationships_job_skill_v3.csv",
    "job_wilaya": "relationships_job_wilaya_v3.csv",
    "job_sector": "relationships_job_sector_v3.csv"
}

# ============================================================
# 2. LOAD FILES
# ============================================================

print("=" * 60)
print("SKILLGRAPH AI - GRAPH VALIDATION V3")
print("=" * 60)

data = {}

for key, filename in FILES.items():
    path = GRAPH_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {filename}")

    data[key] = pd.read_csv(path, dtype=str).fillna("")

    print(f"Loaded {filename}: {len(data[key])} rows")


# ============================================================
# 3. CHECK NODE IDS
# ============================================================

print("\n1. NODE ID VALIDATION")

node_checks = {
    "jobs": "job_id_graph",
    "companies": "company_id",
    "skills": "skill_id",
    "wilayas": "wilaya_id",
    "sectors": "sector_id"
}

node_id_sets = {}
all_node_ids_valid = True

for node_type, id_column in node_checks.items():

    df = data[node_type]

    missing = (df[id_column] == "").sum()
    duplicates = df[id_column].duplicated().sum()

    node_id_sets[node_type] = set(df[id_column]) - {""}

    status = "PASS" if missing == 0 and duplicates == 0 else "FAIL"

    if status == "FAIL":
        all_node_ids_valid = False

    print(
        f"{node_type.upper()}: "
        f"Missing IDs={missing}, "
        f"Duplicate IDs={duplicates} --> {status}"
    )


# ============================================================
# 4. CHECK RELATIONSHIP REFERENCES
# ============================================================

print("\n2. RELATIONSHIP VALIDATION")

relationship_checks = {
    "company_job": {
        "source": "company_id",
        "source_nodes": "companies",
        "target": "job_id",
        "target_nodes": "jobs"
    },

    "job_skill": {
        "source": "job_id",
        "source_nodes": "jobs",
        "target": "skill_id",
        "target_nodes": "skills"
    },

    "job_wilaya": {
        "source": "job_id",
        "source_nodes": "jobs",
        "target": "wilaya_id",
        "target_nodes": "wilayas"
    },

    "job_sector": {
        "source": "job_id",
        "source_nodes": "jobs",
        "target": "sector_id",
        "target_nodes": "sectors"
    }
}

relationship_results = []

for relation_name, config in relationship_checks.items():

    df = data[relation_name]

    source_col = config["source"]
    target_col = config["target"]

    valid_sources = node_id_sets[config["source_nodes"]]
    valid_targets = node_id_sets[config["target_nodes"]]

    missing_sources = (
        ~df[source_col].isin(valid_sources)
    ).sum()

    missing_targets = (
        ~df[target_col].isin(valid_targets)
    ).sum()

    duplicates = df.duplicated(
        subset=[source_col, target_col]
    ).sum()

    status = (
        "PASS"
        if missing_sources == 0
        and missing_targets == 0
        and duplicates == 0
        else "FAIL"
    )

    relationship_results.append({
        "relationship": relation_name,
        "rows": len(df),
        "missing_sources": missing_sources,
        "missing_targets": missing_targets,
        "duplicate_relationships": duplicates,
        "status": status
    })

    print(
        f"{relation_name.upper()}: "
        f"Rows={len(df)}, "
        f"Missing sources={missing_sources}, "
        f"Missing targets={missing_targets}, "
        f"Duplicates={duplicates} --> {status}"
    )


# ============================================================
# 5. CHECK DUPLICATE RELATIONSHIPS
# ============================================================

print("\n3. RELATIONSHIP COMPLETENESS")

for relation_name, df in data.items():

    if relation_name.startswith("relationships"):

        print(
            f"{relation_name}: {len(df)} relationships"
        )


# ============================================================
# 6. CHECK JOB COVERAGE
# ============================================================

print("\n4. JOB RELATIONSHIP COVERAGE")

jobs = node_id_sets["jobs"]

for relation_name, job_column in [
    ("company_job", "job_id"),
    ("job_skill", "job_id"),
    ("job_wilaya", "job_id"),
    ("job_sector", "job_id")
]:

    connected_jobs = set(
        data[relation_name][job_column]
    )

    connected_jobs.discard("")

    coverage = len(connected_jobs) / len(jobs) * 100

    print(
        f"{relation_name}: "
        f"{len(connected_jobs)}/{len(jobs)} jobs "
        f"({coverage:.2f}%)"
    )


# ============================================================
# 7. FINAL VALIDATION REPORT
# ============================================================

results_df = pd.DataFrame(relationship_results)

results_df.to_csv(
    GRAPH_DIR / "graph_validation_report_v3.csv",
    index=False
)

nodes_pass = all_node_ids_valid

relationships_pass = (
    results_df["status"] == "PASS"
).all()

print("\n" + "=" * 60)

if nodes_pass and relationships_pass:
    print("GRAPH VALIDATION: PASSED")
    print("Graph V3 is ready for Neo4j import.")
else:
    print("GRAPH VALIDATION: FAILED")
    print("Please inspect the validation results.")

print("=" * 60)

print("\nValidation report saved:")
print(GRAPH_DIR / "graph_validation_report_v3.csv")
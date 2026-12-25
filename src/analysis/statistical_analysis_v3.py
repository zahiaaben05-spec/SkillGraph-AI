# ============================================================
# SKILLGRAPH AI - V3 STATISTICAL ANALYSIS
# ============================================================

from pathlib import Path
from itertools import combinations

import pandas as pd
import numpy as np

from scipy.stats import (
    kruskal,
    mannwhitneyu,
    chi2_contingency
)

# ============================================================
# 1. PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data" / "processed"
CLUSTER_DIR = BASE_DIR / "reports" / "v3" / "clustering"

OUTPUT_DIR = BASE_DIR / "reports" / "v3" / "statistical"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


JOBS_FILE = DATA_DIR / "jobs_valid_v3.csv"
SKILLS_FILE = DATA_DIR / "job_skills_v3.csv"
CLUSTERS_FILE = CLUSTER_DIR / "kmeans_assignments_v3.csv"


# ============================================================
# 2. LOAD DATA
# ============================================================

print("=" * 65)
print("SKILLGRAPH AI - V3 STATISTICAL ANALYSIS")
print("=" * 65)

jobs = pd.read_csv(JOBS_FILE)
skills = pd.read_csv(SKILLS_FILE)
clusters = pd.read_csv(CLUSTERS_FILE)

print("\nDATA LOADED:")
print("Jobs:", len(jobs))
print("Job-Skill relationships:", len(skills))
print("Cluster assignments:", len(clusters))


# ============================================================
# 3. BUILD SKILL COUNT PER JOB
# ============================================================

skill_counts = (
    skills.groupby("job_id")["skill"]
    .nunique()
    .reset_index(name="number_of_skills")
)

analysis = jobs.merge(
    skill_counts,
    on="job_id",
    how="left"
)

analysis["number_of_skills"] = (
    analysis["number_of_skills"]
    .fillna(0)
    .astype(int)
)

print("\nSKILL COUNT:")
print(analysis["number_of_skills"].describe())


# ============================================================
# 4. HELPER FUNCTIONS
# ============================================================

def holm_correction(p_values):
    """
    Holm-Bonferroni correction for multiple comparisons.
    """

    p_values = np.array(p_values, dtype=float)

    n = len(p_values)

    order = np.argsort(p_values)
    sorted_p = p_values[order]

    adjusted = np.zeros(n)

    for i, p in enumerate(sorted_p):
        adjusted[i] = min(1, (n - i) * p)

    # Ensure adjusted p-values are monotonic
    adjusted = np.maximum.accumulate(adjusted)

    final = np.zeros(n)
    final[order] = adjusted

    return final


def run_kruskal(data, group_column, value_column):
    """
    Kruskal-Wallis test for multiple independent groups.
    """

    grouped = [
        group[value_column].dropna().values
        for _, group in data.groupby(group_column)
        if len(group[value_column].dropna()) > 0
    ]

    if len(grouped) < 2:
        return None, None

    statistic, p_value = kruskal(*grouped)

    return statistic, p_value


def pairwise_mannwhitney(data, group_column, value_column):
    """
    Pairwise Mann-Whitney U tests with Holm correction.
    """

    groups = {}

    for name, group in data.groupby(group_column):
        values = group[value_column].dropna().values

        if len(values) >= 2:
            groups[name] = values

    results = []

    for group1, group2 in combinations(groups.keys(), 2):

        values1 = groups[group1]
        values2 = groups[group2]

        statistic, p_value = mannwhitneyu(
            values1,
            values2,
            alternative="two-sided"
        )

        results.append({
            "Group_1": group1,
            "Group_2": group2,
            "N_1": len(values1),
            "N_2": len(values2),
            "Median_1": np.median(values1),
            "Median_2": np.median(values2),
            "U_Statistic": statistic,
            "P_Value": p_value
        })

    if not results:
        return pd.DataFrame()

    results_df = pd.DataFrame(results)

    results_df["P_Adjusted_Holm"] = holm_correction(
        results_df["P_Value"]
    )

    results_df["Significant_0.05"] = (
        results_df["P_Adjusted_Holm"] < 0.05
    )

    return results_df


def cramers_v(chi2, n, rows, columns):
    """
    Bias-corrected Cramer's V.
    """

    if n == 0 or min(rows - 1, columns - 1) <= 0:
        return np.nan

    phi2 = chi2 / n

    phi2_corrected = max(
        0,
        phi2 - ((columns - 1) * (rows - 1)) / (n - 1)
    )

    rows_corrected = (
        rows - ((rows - 1) ** 2) / (n - 1)
    )

    columns_corrected = (
        columns - ((columns - 1) ** 2) / (n - 1)
    )

    denominator = min(
        rows_corrected - 1,
        columns_corrected - 1
    )

    if denominator <= 0:
        return np.nan

    return np.sqrt(phi2_corrected / denominator)


# ============================================================
# 5. SECTOR VS NUMBER OF SKILLS
# ============================================================

print("\n" + "=" * 65)
print("1. SECTOR VS NUMBER OF SKILLS")
print("=" * 65)

sector_stats = (
    analysis.groupby("sector")["number_of_skills"]
    .agg(["count", "mean", "median", "std"])
    .sort_values("count", ascending=False)
)

print("\nDESCRIPTIVE STATISTICS:")
print(sector_stats)

sector_stats.to_csv(
    OUTPUT_DIR / "sector_skill_statistics_v3.csv"
)

sector_h, sector_p = run_kruskal(
    analysis,
    "sector",
    "number_of_skills"
)

print("\nKRUSKAL-WALLIS:")
print("H-statistic:", sector_h)
print("P-value:", sector_p)

sector_posthoc = pairwise_mannwhitney(
    analysis,
    "sector",
    "number_of_skills"
)

sector_posthoc.to_csv(
    OUTPUT_DIR / "sector_posthoc_v3.csv",
    index=False
)

print("\nPOST-HOC COMPARISONS:")
print(sector_posthoc.to_string(index=False))


# ============================================================
# 6. CONTRACT TYPE VS NUMBER OF SKILLS
# ============================================================

print("\n" + "=" * 65)
print("2. CONTRACT TYPE VS NUMBER OF SKILLS")
print("=" * 65)

contract_stats = (
    analysis.groupby("contract_type")["number_of_skills"]
    .agg(["count", "mean", "median", "std"])
    .sort_values("count", ascending=False)
)

print("\nDESCRIPTIVE STATISTICS:")
print(contract_stats)

contract_stats.to_csv(
    OUTPUT_DIR / "contract_skill_statistics_v3.csv"
)

contract_h, contract_p = run_kruskal(
    analysis,
    "contract_type",
    "number_of_skills"
)

print("\nKRUSKAL-WALLIS:")
print("H-statistic:", contract_h)
print("P-value:", contract_p)

contract_posthoc = pairwise_mannwhitney(
    analysis,
    "contract_type",
    "number_of_skills"
)

contract_posthoc.to_csv(
    OUTPUT_DIR / "contract_posthoc_v3.csv",
    index=False
)

print("\nPOST-HOC COMPARISONS:")
print(contract_posthoc.to_string(index=False))


# ============================================================
# 7. CLUSTER VS SECTOR / CONTRACT TYPE
# ============================================================

print("\n" + "=" * 65)
print("3. CLUSTER ASSOCIATIONS")
print("=" * 65)

# Identify the cluster column automatically
cluster_candidates = [
    col for col in clusters.columns
    if "cluster" in col.lower()
]

if not cluster_candidates:
    raise ValueError(
        "No cluster column found in kmeans_assignments_v3.csv"
    )

cluster_column = cluster_candidates[0]

# Identify job ID column
if "job_id" not in clusters.columns:
    raise ValueError(
        "job_id column missing from cluster assignments."
    )

analysis_cluster = analysis.merge(
    clusters[["job_id", cluster_column]],
    on="job_id",
    how="inner"
)

print("\nJobs with cluster assignments:", len(analysis_cluster))


def analyze_categorical_association(data, column, name):

    print("\n" + "-" * 55)
    print(name)

    temp = data[[cluster_column, column]].dropna().copy()

    # Combine categories with fewer than 30 observations
    counts = temp[column].value_counts()

    rare_categories = counts[counts < 30].index

    temp[column] = temp[column].where(
        ~temp[column].isin(rare_categories),
        "Other"
    )

    contingency = pd.crosstab(
        temp[cluster_column],
        temp[column]
    )

    print("\nCONTINGENCY TABLE:")
    print(contingency)

    contingency.to_csv(
        OUTPUT_DIR / f"{name.lower().replace(' ', '_')}_table_v3.csv"
    )

    if contingency.shape[0] < 2 or contingency.shape[1] < 2:
        print("Not enough categories for Chi-square.")
        return

    chi2, p_value, dof, expected = chi2_contingency(
        contingency
    )

    n = contingency.to_numpy().sum()

    v = cramers_v(
        chi2,
        n,
        contingency.shape[0],
        contingency.shape[1]
    )

    percent_expected_below_5 = (
        (expected < 5).sum() / expected.size
    ) * 100

    minimum_expected = expected.min()

    print("\nCHI-SQUARE RESULTS:")
    print("Chi-square:", chi2)
    print("Degrees of freedom:", dof)
    print("P-value:", p_value)
    print("Cramer's V:", v)
    print("Minimum expected frequency:", minimum_expected)
    print("% expected cells below 5:", percent_expected_below_5)

    reliable = (
        minimum_expected >= 1
        and percent_expected_below_5 <= 20
    )

    print(
        "Chi-square assumptions:",
        "Acceptable" if reliable else "Not fully satisfied"
    )

    result = pd.DataFrame([{
        "Variable": column,
        "Chi_Square": chi2,
        "Degrees_of_Freedom": dof,
        "P_Value": p_value,
        "Cramers_V": v,
        "Minimum_Expected": minimum_expected,
        "Percent_Expected_Below_5": percent_expected_below_5,
        "Assumptions_Acceptable": reliable
    }])

    result.to_csv(
        OUTPUT_DIR / f"{name.lower().replace(' ', '_')}_results_v3.csv",
        index=False
    )


analyze_categorical_association(
    analysis_cluster,
    "sector",
    "Cluster vs Sector"
)

analyze_categorical_association(
    analysis_cluster,
    "contract_type",
    "Cluster vs Contract Type"
)


# ============================================================
# 8. POSITION LEVEL DATA QUALITY
# ============================================================

print("\n" + "=" * 65)
print("4. POSITION LEVEL CATEGORY INSPECTION")
print("=" * 65)

position_counts = (
    analysis["position_level"]
    .fillna("Missing")
    .value_counts()
    .reset_index()
)

position_counts.columns = [
    "Position_Level",
    "Number_of_Jobs"
]

position_counts["Percentage"] = (
    position_counts["Number_of_Jobs"]
    / len(analysis) * 100
)

print(position_counts.head(30).to_string(index=False))

position_counts.to_csv(
    OUTPUT_DIR / "position_level_distribution_v3.csv",
    index=False
)


# ============================================================
# 9. FINAL SUMMARY
# ============================================================

summary = pd.DataFrame([
    {
        "Analysis": "Sector vs Number of Skills",
        "Test": "Kruskal-Wallis",
        "Statistic": sector_h,
        "P_Value": sector_p
    },
    {
        "Analysis": "Contract Type vs Number of Skills",
        "Test": "Kruskal-Wallis",
        "Statistic": contract_h,
        "P_Value": contract_p
    }
])

summary.to_csv(
    OUTPUT_DIR / "statistical_summary_v3.csv",
    index=False
)

print("\n" + "=" * 65)
print("V3 STATISTICAL ANALYSIS COMPLETED!")
print("=" * 65)

print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR)

print("\nALL RESULTS SAVED SUCCESSFULLY!")
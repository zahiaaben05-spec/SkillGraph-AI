# ============================================================
# SKILLGRAPH AI - V3 CLUSTERING ANALYSIS
# ============================================================

import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

# ============================================================
# 1. PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

SKILLS_FILE = BASE_DIR / "data" / "processed" / "job_skills_v3.csv"
JOBS_FILE = BASE_DIR / "data" / "processed" / "jobs_valid_v3.csv"

OUTPUT_DIR = BASE_DIR / "reports" / "v3" / "clustering"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# 2. LOAD DATA
# ============================================================

jobs = pd.read_csv(JOBS_FILE)
job_skills = pd.read_csv(SKILLS_FILE)

print("=" * 65)
print("SKILLGRAPH AI - V3 CLUSTERING ANALYSIS")
print("=" * 65)

# ============================================================
# 3. JOB-SKILL MATRIX
# ============================================================

print("\n1. BUILDING JOB-SKILL MATRIX")

# Count distinct jobs for each skill
skill_frequency = job_skills.groupby("skill")["job_id"].nunique()

# Keep skills appearing in at least 10 jobs
# This filtering applies only to clustering features
selected_skills = skill_frequency[
    skill_frequency >= 10
].index

filtered_skills = job_skills[
    job_skills["skill"].isin(selected_skills)
].copy()

# Binary Job-Skill Matrix
job_skill_matrix = pd.crosstab(
    filtered_skills["job_id"],
    filtered_skills["skill"]
)

# Keep jobs that have at least one selected skill
job_skill_matrix = job_skill_matrix.clip(upper=1)

print("Matrix shape:", job_skill_matrix.shape)
print("Jobs:", job_skill_matrix.shape[0])
print("Skills:", job_skill_matrix.shape[1])

print("Rare skills excluded from clustering:",
      len(skill_frequency) - len(selected_skills))

job_skill_matrix.to_csv(
    OUTPUT_DIR / "job_skill_matrix_v3.csv"
)

# ============================================================
# 4. K-MEANS CLUSTERING
# ============================================================

print("\n2. K-MEANS CLUSTERING")

X = job_skill_matrix.values

kmeans_results = []

for k in range(2, 9):

    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    labels = model.fit_predict(X)

    score = silhouette_score(
        X,
        labels,
        metric="cosine",
        sample_size=min(1000, len(X)),
        random_state=42
    )

    cluster_sizes = pd.Series(labels).value_counts()

    kmeans_results.append({
        "Algorithm": "KMeans",
        "K": k,
        "Silhouette": score,
        "Smallest_Cluster": cluster_sizes.min(),
        "Largest_Cluster": cluster_sizes.max(),
        "Number_of_Clusters": len(cluster_sizes)
    })

    print(
        f"K={k} | Silhouette={score:.4f} | "
        f"Cluster sizes={sorted(cluster_sizes.tolist())}"
    )

kmeans_results_df = pd.DataFrame(kmeans_results)

kmeans_results_df.to_csv(
    OUTPUT_DIR / "kmeans_evaluation_v3.csv",
    index=False
)

# ============================================================
# 5. BEST K-MEANS MODEL
# ============================================================

best_k = int(
    kmeans_results_df.sort_values(
        "Silhouette",
        ascending=False
    ).iloc[0]["K"]
)

print("\nBest K according to Silhouette:", best_k)

best_kmeans = KMeans(
    n_clusters=best_k,
    random_state=42,
    n_init=10
)

kmeans_labels = best_kmeans.fit_predict(X)

kmeans_assignments = pd.DataFrame({
    "job_id": job_skill_matrix.index,
    "KMeans_Cluster": kmeans_labels
})

kmeans_assignments.to_csv(
    OUTPUT_DIR / "kmeans_assignments_v3.csv",
    index=False
)

# ============================================================
# 6. AGGLOMERATIVE CLUSTERING
# ============================================================

print("\n3. AGGLOMERATIVE CLUSTERING")

# Use a reproducible sample to control computation time
sample_size = min(1500, len(job_skill_matrix))

sample_matrix = job_skill_matrix.sample(
    n=sample_size,
    random_state=42
)

X_sample = sample_matrix.values

agglo_results = []

for k in range(2, 9):

    model = AgglomerativeClustering(
        n_clusters=k,
        metric="cosine",
        linkage="average"
    )

    labels = model.fit_predict(X_sample)

    score = silhouette_score(
        X_sample,
        labels,
        metric="cosine",
        sample_size=min(1000, len(X_sample)),
        random_state=42
    )

    cluster_sizes = pd.Series(labels).value_counts()

    agglo_results.append({
        "Algorithm": "Agglomerative",
        "K": k,
        "Silhouette": score,
        "Smallest_Cluster": cluster_sizes.min(),
        "Largest_Cluster": cluster_sizes.max(),
        "Number_of_Clusters": len(cluster_sizes)
    })

    print(
        f"K={k} | Silhouette={score:.4f} | "
        f"Cluster sizes={sorted(cluster_sizes.tolist())}"
    )

agglo_results_df = pd.DataFrame(agglo_results)

agglo_results_df.to_csv(
    OUTPUT_DIR / "agglomerative_evaluation_v3.csv",
    index=False
)

# ============================================================
# 7. AGGLOMERATIVE BEST MODEL
# ============================================================

best_agglo_k = int(
    agglo_results_df.sort_values(
        "Silhouette",
        ascending=False
    ).iloc[0]["K"]
)

best_agglo = AgglomerativeClustering(
    n_clusters=best_agglo_k,
    metric="cosine",
    linkage="average"
)

agglo_labels = best_agglo.fit_predict(X_sample)

agglo_assignments = pd.DataFrame({
    "job_id": sample_matrix.index,
    "Agglomerative_Cluster": agglo_labels
})

agglo_assignments.to_csv(
    OUTPUT_DIR / "agglomerative_assignments_sample_v3.csv",
    index=False
)

# ============================================================
# 8. CLUSTER PROFILES - KMEANS
# ============================================================

print("\n4. K-MEANS CLUSTER PROFILES")

profile_data = job_skill_matrix.copy()

profile_data["cluster"] = kmeans_labels

cluster_profiles = []

for cluster in sorted(profile_data["cluster"].unique()):

    cluster_data = profile_data[
        profile_data["cluster"] == cluster
    ].drop(columns="cluster")

    mean_frequency = cluster_data.mean().sort_values(
        ascending=False
    )

    print(f"\nCLUSTER {cluster}")
    print("Number of jobs:", len(cluster_data))

    print("Top 10 skills:")

    print(
        mean_frequency.head(10).round(3).to_string()
    )

    for skill, frequency in mean_frequency.head(10).items():

        cluster_profiles.append({
            "Cluster": cluster,
            "Skill": skill,
            "Job_Proportion": frequency,
            "Number_of_Jobs": len(cluster_data)
        })

profiles_df = pd.DataFrame(cluster_profiles)

profiles_df.to_csv(
    OUTPUT_DIR / "kmeans_cluster_profiles_v3.csv",
    index=False
)

# ============================================================
# 9. CLUSTER SIZE DISTRIBUTION
# ============================================================

cluster_sizes = (
    kmeans_assignments["KMeans_Cluster"]
    .value_counts()
    .sort_index()
    .rename_axis("Cluster")
    .reset_index(name="Number_of_Jobs")
)

cluster_sizes["Percentage"] = (
    cluster_sizes["Number_of_Jobs"]
    / len(kmeans_assignments) * 100
).round(2)

cluster_sizes.to_csv(
    OUTPUT_DIR / "kmeans_cluster_sizes_v3.csv",
    index=False
)

# ============================================================
# 10. FINAL COMPARISON
# ============================================================

comparison = pd.concat(
    [kmeans_results_df, agglo_results_df],
    ignore_index=True
)

comparison.to_csv(
    OUTPUT_DIR / "clustering_comparison_v3.csv",
    index=False
)

print("\n" + "=" * 65)
print("V3 CLUSTERING ANALYSIS COMPLETED!")
print("=" * 65)

print("\nK-MEANS RESULTS:")
print(kmeans_results_df.to_string(index=False))

print("\nAGGLOMERATIVE RESULTS:")
print(agglo_results_df.to_string(index=False))

print("\nBest K-Means K:", best_k)
print("Best Agglomerative K:", best_agglo_k)

print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR)

print("\nALL RESULTS SAVED SUCCESSFULLY!")
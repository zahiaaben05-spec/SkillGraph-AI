import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

jobs = pd.read_csv(
    BASE_DIR / "data/processed/jobs_cleaned.csv"
)

skills = pd.read_csv(
    BASE_DIR / "data/processed/job_skills.csv"
)

output_dir = BASE_DIR / "reports/figures"
output_dir.mkdir(parents=True, exist_ok=True)

# Create job-skill matrix
matrix = pd.crosstab(
    skills["job_id"],
    skills["skill"]
)

matrix = (matrix > 0).astype(int)

matrix = matrix.reindex(
    jobs["job_id"],
    fill_value=0
)

# Number of skills per job
skill_counts = matrix.sum(axis=1)

print("=" * 55)
print("CLUSTERING DIAGNOSTICS")
print("=" * 55)

print("\n1. SKILLS PER JOB")

print(skill_counts.describe())

print("\nFrequency distribution:")

print(
    skill_counts.value_counts().sort_index()
)

print("\n2. RARE SKILLS")

skill_frequency = matrix.sum().sort_values()

print(skill_frequency.head(15))

print("\n3. MOST COMMON SKILLS")

print(skill_frequency.tail(15).sort_values(ascending=False))

# Histogram
plt.figure(figsize=(9, 5))

plt.hist(
    skill_counts,
    bins=10,
    edgecolor="black"
)

plt.title("Distribution of Extracted Skills per Job")
plt.xlabel("Number of Skills")
plt.ylabel("Number of Jobs")

plt.tight_layout()

plt.savefig(
    output_dir / "skills_per_job_distribution.png",
    dpi=300
)

plt.close()

print("\nDiagnostic chart saved!")

print("\nDIAGNOSTICS COMPLETED!")
# =====================================
# 4. RARE SKILL FILTERING ANALYSIS
# =====================================

print("\n4. RARE SKILL FILTERING")

# Keep skills appearing in at least 3 jobs
filtered_matrix = matrix.loc[
    :,
    matrix.sum(axis=0) >= 3
]

print("Original number of skills:", matrix.shape[1])

print("Remaining skills:", filtered_matrix.shape[1])

print(
    "Removed rare skills:",
    matrix.shape[1] - filtered_matrix.shape[1]
)

print("\nFiltered matrix shape:")
print(filtered_matrix.shape)

print("\nSkills removed:")

print(
    matrix.columns[
        matrix.sum(axis=0) < 3
    ].tolist()
)

print("\nRARE SKILL ANALYSIS COMPLETED!")
# =====================================
# 5. CLUSTERING AFTER RARE SKILL FILTERING
# =====================================

from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import silhouette_score
from sklearn.metrics import pairwise_distances

print("\n5. CLUSTERING WITH FILTERED SKILLS")

# Keep jobs having at least one remaining skill
has_remaining_skills = filtered_matrix.sum(axis=1) > 0

X_filtered = filtered_matrix.loc[
    has_remaining_skills
].astype(bool).values

print("Jobs retained:", len(X_filtered))
print("Remaining skills:", X_filtered.shape[1])

# Jaccard distance
distance_matrix = pairwise_distances(
    X_filtered,
    metric="jaccard"
)

print("\nCLUSTER EVALUATION")

for k in range(2, 7):

    model = AgglomerativeClustering(
        n_clusters=k,
        metric="precomputed",
        linkage="average"
    )

    labels = model.fit_predict(distance_matrix)

    sizes = pd.Series(labels).value_counts()

    score = silhouette_score(
        distance_matrix,
        labels,
        metric="precomputed"
    )

    print(
        f"K={k} | "
        f"Silhouette={score:.4f} | "
        f"Smallest Cluster={sizes.min()} | "
        f"Largest Cluster={sizes.max()}"
    )

    print("Cluster sizes:", sorted(sizes.tolist()))

print("\nFILTERED CLUSTERING TEST COMPLETED!")
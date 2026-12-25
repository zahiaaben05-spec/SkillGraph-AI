import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

from itertools import combinations
from pathlib import Path

# =====================================
# 1. LOAD DATA
# =====================================

BASE_DIR = Path(__file__).resolve().parents[2]

jobs = pd.read_csv(
    BASE_DIR / "data/processed/jobs_cleaned.csv"
)

skills = pd.read_csv(
    BASE_DIR / "data/processed/job_skills.csv"
)

output_dir = BASE_DIR / "reports/figures"
output_dir.mkdir(parents=True, exist_ok=True)

results_dir = BASE_DIR / "data/processed"
results_dir.mkdir(parents=True, exist_ok=True)

print("=" * 55)
print("SKILLGRAPH AI - GRAPH ANALYTICS")
print("=" * 55)


# =====================================
# 2. BUILD JOB-SKILL GRAPH
# =====================================

G = nx.Graph()

for _, row in jobs.iterrows():

    job_id = str(row["job_id"])

    G.add_node(
        f"Job_{job_id}",
        node_type="Job",
        title=row["job_title"]
    )

for _, row in skills.iterrows():

    job_node = f"Job_{row['job_id']}"
    skill_node = f"Skill_{row['skill']}"

    G.add_node(
        skill_node,
        node_type="Skill",
        skill=row["skill"],
        category=row["category"]
    )

    G.add_edge(job_node, skill_node)

print("\n1. GRAPH STRUCTURE")
print("Number of nodes:", G.number_of_nodes())
print("Number of edges:", G.number_of_edges())


# =====================================
# 3. NODE DEGREE ANALYSIS
# =====================================

print("\n2. TOP CONNECTED NODES")

degree_results = []

for node, degree in G.degree():

    degree_results.append({
        "node": node,
        "node_type": G.nodes[node]["node_type"],
        "degree": degree
    })

degree_df = pd.DataFrame(degree_results)

degree_df = degree_df.sort_values(
    "degree",
    ascending=False
)

print(degree_df.head(20).to_string(index=False))

degree_df.to_csv(
    results_dir / "graph_node_degree.csv",
    index=False
)


# =====================================
# 4. SKILL CO-OCCURRENCE GRAPH
# =====================================

skill_graph = nx.Graph()

for job_id, group in skills.groupby("job_id"):

    job_skills = sorted(group["skill"].dropna().unique())

    for skill in job_skills:
        skill_graph.add_node(skill)

    for skill1, skill2 in combinations(job_skills, 2):

        if skill_graph.has_edge(skill1, skill2):
            skill_graph[skill1][skill2]["weight"] += 1

        else:
            skill_graph.add_edge(
                skill1,
                skill2,
                weight=1
            )

print("\n3. SKILL NETWORK")
print("Skill nodes:", skill_graph.number_of_nodes())
print("Skill connections:", skill_graph.number_of_edges())


# =====================================
# 5. WEIGHTED DEGREE CENTRALITY
# =====================================

weighted_degree = dict(
    skill_graph.degree(weight="weight")
)

centrality_df = pd.DataFrame(
    weighted_degree.items(),
    columns=["skill", "weighted_degree"]
)

centrality_df = centrality_df.sort_values(
    "weighted_degree",
    ascending=False
)

print("\n4. MOST CONNECTED SKILLS")

print(
    centrality_df.head(20).to_string(index=False)
)

centrality_df.to_csv(
    results_dir / "skill_network_centrality.csv",
    index=False
)


# =====================================
# 6. BETWEENNESS CENTRALITY
# =====================================

betweenness = nx.betweenness_centrality(
    skill_graph,
    weight=None
)

betweenness_df = pd.DataFrame(
    betweenness.items(),
    columns=["skill", "betweenness_centrality"]
)

betweenness_df = betweenness_df.sort_values(
    "betweenness_centrality",
    ascending=False
)

print("\n5. SKILLS WITH HIGH BETWEENNESS")

print(
    betweenness_df.head(15).to_string(index=False)
)

betweenness_df.to_csv(
    results_dir / "skill_betweenness.csv",
    index=False
)


# =====================================
# 7. SAVE TOP SKILL NETWORK
# =====================================

top_skills = centrality_df.head(15)["skill"].tolist()

subgraph = skill_graph.subgraph(top_skills).copy()

plt.figure(figsize=(12, 9))

pos = nx.spring_layout(
    subgraph,
    seed=42,
    k=0.8
)

nx.draw_networkx(
    subgraph,
    pos,
    with_labels=True,
    node_size=1800,
    font_size=8,
    width=1.2
)

plt.title("Top 15 Skills - Co-occurrence Network")
plt.axis("off")
plt.tight_layout()

plt.savefig(
    output_dir / "skill_cooccurrence_network.png",
    dpi=300
)

plt.close()


# =====================================
# 8. SAVE NETWORK EDGES
# =====================================

edges = nx.to_pandas_edgelist(skill_graph)

edges.to_csv(
    results_dir / "skill_network_edges.csv",
    index=False
)


# =====================================
# 9. EXPORT GRAPH
# =====================================

nx.write_graphml(
    G,
    results_dir / "job_skill_network.graphml"
)

print("\nGRAPH ANALYTICS COMPLETED!")
print("All results saved successfully.")
import math
from src.rag.hybrid_retrieval import HybridRetriever
from src.dashboard.neo4j_client import Neo4jClient


# =========================================================
# 1. TEST QUERIES
# =========================================================

TEST_QUERIES = [
    {
        "query": "Data Analyst with Python and SQL",
        "skills": ["Python", "SQL"],
    },
    {
        "query": "Business Analyst with Excel and Power BI",
        "skills": ["Excel", "Power BI"],
    },
    {
        "query": "Python Developer",
        "skills": ["Python"],
    },
    {
        "query": "Database Administrator with SQL",
        "skills": ["SQL"],
    },
    {
        "query": "Data Analyst with Statistics and Excel",
        "skills": ["Statistics", "Excel"],
    },
]

TOP_K = 10


# =========================================================
# 2. RETRIEVE SKILLS FROM NEO4J
# =========================================================

def enrich_results_with_skills(neo4j, results):

    job_ids = [
        result.get("job_id")
        for result in results
        if result.get("job_id") is not None
    ]

    if not job_ids:
        return results

    query = """
    UNWIND $job_ids AS job_id

    MATCH (j:Job {jobId: job_id})
    OPTIONAL MATCH (j)-[:REQUIRES_SKILL]->(s:Skill)

    RETURN
        j.jobId AS job_id,
        collect(DISTINCT s.skill) AS skills
    """

    records = neo4j.query(
        query,
        {"job_ids": job_ids}
    )

    skills_by_job = {
        record["job_id"]: record["skills"]
        for record in records
    }

    for result in results:
        job_id = result.get("job_id")

        result["skills"] = skills_by_job.get(
            job_id, []
        )

    return results


# =========================================================
# 3. RELEVANCE JUDGMENT
# =========================================================

def is_relevant(result, required_skills):

    job_skills = {
        skill.lower()
        for skill in result.get("skills", [])
        if skill
    }

    required = {
        skill.lower()
        for skill in required_skills
    }

    return required.issubset(job_skills)


# =========================================================
# 4. EVALUATION METRICS
# =========================================================

def precision_at_k(results, required_skills, k):

    top_results = results[:k]

    if not top_results:
        return 0.0

    relevant_count = sum(
        is_relevant(result, required_skills)
        for result in top_results
    )

    return relevant_count / k


def reciprocal_rank(results, required_skills):

    for rank, result in enumerate(results, start=1):

        if is_relevant(result, required_skills):
            return 1 / rank

    return 0.0


def ndcg_at_k(results, required_skills, k):

    dcg = 0.0

    for rank, result in enumerate(results[:k], start=1):

        relevance = int(
            is_relevant(result, required_skills)
        )

        dcg += relevance / math.log2(rank + 1)

    total_relevant = sum(
        is_relevant(result, required_skills)
        for result in results
    )

    ideal_relevant = min(total_relevant, k)

    idcg = sum(
        1 / math.log2(rank + 1)
        for rank in range(1, ideal_relevant + 1)
    )

    if idcg == 0:
        return 0.0

    return dcg / idcg


# =========================================================
# 5. EVALUATE ONE RETRIEVAL METHOD
# =========================================================

def evaluate_method(results, required_skills):

    return {
        "Precision@5": precision_at_k(
            results, required_skills, 5
        ),

        "Precision@10": precision_at_k(
            results, required_skills, 10
        ),

        "MRR": reciprocal_rank(
            results, required_skills
        ),

        "NDCG@10": ndcg_at_k(
            results, required_skills, 10
        ),
    }


# =========================================================
# 6. MAIN EVALUATION
# =========================================================

def main():

    print("\n" + "=" * 65)
    print("SKILLGRAPH AI — RETRIEVAL EVALUATION")
    print("=" * 65)

    retriever = HybridRetriever()
    neo4j = Neo4jClient()

    vector_metrics_all = []
    hybrid_metrics_all = []

    try:

        for index, test in enumerate(TEST_QUERIES, start=1):

            query = test["query"]
            skills = test["skills"]

            print("\n" + "-" * 65)
            print(f"TEST {index}/{len(TEST_QUERIES)}")
            print(f"Query: {query}")
            print(f"Required skills: {skills}")
            print("-" * 65)

            # -----------------------------
            # VECTOR SEARCH
            # -----------------------------

            vector_results = retriever.vector_search(
                query=query,
                top_k=TOP_K
            )

            vector_results = enrich_results_with_skills(
                neo4j,
                vector_results
            )

            # -----------------------------
            # HYBRID SEARCH
            # -----------------------------

            hybrid_results = retriever.hybrid_search(
                query=query,
                skills=skills,
                top_k=TOP_K
            )

            hybrid_results = enrich_results_with_skills(
                neo4j,
                hybrid_results
            )

            # -----------------------------
            # METRICS
            # -----------------------------

            vector_metrics = evaluate_method(
                vector_results,
                skills
            )

            hybrid_metrics = evaluate_method(
                hybrid_results,
                skills
            )

            vector_metrics_all.append(vector_metrics)
            hybrid_metrics_all.append(hybrid_metrics)

            print("\nVECTOR SEARCH")

            for metric, value in vector_metrics.items():
                print(f"{metric}: {value:.4f}")

            print("\nHYBRID SEARCH")

            for metric, value in hybrid_metrics.items():
                print(f"{metric}: {value:.4f}")

            # -----------------------------
            # TOP 5 HYBRID RESULTS
            # -----------------------------

            print("\nTOP 5 HYBRID RESULTS")

            for rank, result in enumerate(
                hybrid_results[:5], start=1
            ):

                relevant = is_relevant(result, skills)

                print(
                    f"{rank}. {result.get('job_title', 'Unknown')} "
                    f"| Relevant: {relevant}"
                )

                print(
                    f"   Skills: {result.get('skills', [])}"
                )

        # =================================================
        # 7. AVERAGE RESULTS
        # =================================================

        print("\n\n" + "=" * 65)
        print("FINAL AVERAGE RESULTS")
        print("=" * 65)

        metric_names = [
            "Precision@5",
            "Precision@10",
            "MRR",
            "NDCG@10"
        ]

        print(
            f"\n{'Metric':<15}"
            f"{'Vector Search':<20}"
            f"{'Hybrid Search':<20}"
        )

        print("-" * 55)

        for metric in metric_names:

            vector_average = sum(
                item[metric]
                for item in vector_metrics_all
            ) / len(vector_metrics_all)

            hybrid_average = sum(
                item[metric]
                for item in hybrid_metrics_all
            ) / len(hybrid_metrics_all)

            print(
                f"{metric:<15}"
                f"{vector_average:<20.4f}"
                f"{hybrid_average:<20.4f}"
            )

        print("\nEvaluation completed successfully!")

    finally:

        retriever.close()
        neo4j.close()


if __name__ == "__main__":
    main()
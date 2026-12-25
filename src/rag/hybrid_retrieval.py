from src.rag.embeddings import JobEmbeddingModel
from src.dashboard.neo4j_client import Neo4jClient


class HybridRetriever:

    def __init__(self):

        print("Initializing Hybrid Retriever...")

        self.embedding_model = JobEmbeddingModel()
        self.client = Neo4jClient()

        print("Hybrid Retriever initialized successfully!")

    # ==========================================
    # 1. VECTOR SEARCH
    # ==========================================

    def vector_search(
        self,
        query,
        top_k=10,
        location=None,
        sector=None
    ):

        query_vector = self.embedding_model.encode_query(query)

        candidates = max(top_k * 10, 100)

        results = self.client.query(
            """
            CALL db.index.vector.queryNodes(
                'job_embedding_index',
                $candidates,
                $query_vector
            )
            YIELD node, score

            WHERE
                (
                    $location IS NULL
                    OR toLower(coalesce(node.location, ''))
                    CONTAINS toLower($location)
                )
                AND
                (
                    $sector IS NULL
                    OR toLower(coalesce(node.sector, ''))
                    CONTAINS toLower($sector)
                )

            RETURN
                node.jobId AS job_id,
                node.jobTitle AS job_title,
                node.company AS company,
                node.location AS location,
                node.sector AS sector,
                node.contractType AS contract_type,
                node.sourceUrl AS source_url,
                score AS vector_score

            ORDER BY vector_score DESC

            LIMIT $top_k
            """,
            {
                "candidates": candidates,
                "top_k": top_k,
                "query_vector": query_vector,
                "location": location,
                "sector": sector
            }
        )

        return results

    # ==========================================
    # 2. GRAPH SEARCH
    # ==========================================

    def graph_search(
        self,
        skills=None,
        location=None,
        sector=None
    ):

        skills = skills or []

        results = self.client.query(
            """
            MATCH (j:Job)

            OPTIONAL MATCH
                (j)-[:REQUIRES_SKILL]->(s:Skill)

            WITH
                j,
                collect(DISTINCT s.skill) AS job_skills

            WHERE
                (
                    size($skills) = 0
                    OR any(
                        skill IN job_skills
                        WHERE toLower(skill) IN
                        [x IN $skills | toLower(x)]
                    )
                )
                AND
                (
                    $location IS NULL
                    OR toLower(coalesce(j.location, ''))
                    CONTAINS toLower($location)
                )
                AND
                (
                    $sector IS NULL
                    OR toLower(coalesce(j.sector, ''))
                    CONTAINS toLower($sector)
                )

            RETURN
                j.jobId AS job_id,
                j.jobTitle AS job_title,
                j.company AS company,
                j.location AS location,
                j.sector AS sector,
                j.contractType AS contract_type,
                j.sourceUrl AS source_url,
                job_skills AS skills,

                size([
                    skill IN job_skills
                    WHERE toLower(skill) IN
                    [x IN $skills | toLower(x)]
                ]) AS matched_skills

            ORDER BY
                matched_skills DESC,
                job_id ASC

            LIMIT 100
            """,
            {
                "skills": skills,
                "location": location,
                "sector": sector
            }
        )

        return results

    # ==========================================
    # 3. ENRICH ALL RESULTS WITH GRAPH SKILLS
    # ==========================================

    def enrich_with_skills(self, jobs, requested_skills=None):

        if not jobs:
            return jobs

        requested_skills = requested_skills or []

        job_ids = [
            job["job_id"]
            for job in jobs
            if job.get("job_id") is not None
        ]

        if not job_ids:
            return jobs

        records = self.client.query(
            """
            UNWIND $job_ids AS job_id

            MATCH (j:Job {jobId: job_id})

            OPTIONAL MATCH
                (j)-[:REQUIRES_SKILL]->(s:Skill)

            RETURN
                j.jobId AS job_id,
                collect(DISTINCT s.skill) AS skills
            """,
            {
                "job_ids": job_ids
            }
        )

        skills_by_job = {
            record["job_id"]: record["skills"]
            for record in records
        }

        requested_lower = {
            skill.strip().lower()
            for skill in requested_skills
            if isinstance(skill, str)
        }

        for job in jobs:

            job_id = job.get("job_id")

            extracted_skills = skills_by_job.get(
                job_id, []
            )

            job["skills"] = extracted_skills

            # Actual overlap between requested and extracted skills

            matched_names = [
                skill
                for skill in extracted_skills
                if isinstance(skill, str)
                and skill.strip().lower() in requested_lower
            ]

            job["matched_skill_names"] = matched_names

            # Number of requested skills found in the extracted list

            job["matched_skills"] = len(matched_names)

        return jobs

    # ==========================================
    # 4. HYBRID RETRIEVAL — RRF
    # ==========================================

    def hybrid_search(
        self,
        query,
        skills=None,
        location=None,
        sector=None,
        top_k=10
    ):

        skills = skills or []

        print("\nRunning Vector Search...")

        vector_results = self.vector_search(
            query=query,
            top_k=top_k,
            location=location,
            sector=sector
        )

        print("Vector results:", len(vector_results))

        print("\nRunning Graph Search...")

        graph_results = self.graph_search(
            skills=skills,
            location=location,
            sector=sector
        )

        print("Graph results:", len(graph_results))

        # --------------------------------------
        # STEP 1: MERGE RESULTS
        # --------------------------------------

        merged = {}

        for rank, job in enumerate(vector_results, start=1):

            job_id = job["job_id"]

            merged[job_id] = {
                **job,
                "vector_rank": rank,
                "graph_rank": None,
                "graph_matched_skills": 0,
                "matched_skills": 0,
                "matched_skill_names": [],
                "skills": []
            }

        # --------------------------------------
        # STEP 2: ADD GRAPH RESULTS
        # --------------------------------------

        for rank, job in enumerate(graph_results, start=1):

            job_id = job["job_id"]

            if job_id in merged:

                merged[job_id].update({

                    "graph_rank": rank,

                    "graph_matched_skills": job.get(
                        "matched_skills", 0
                    )

                })

            else:

                merged[job_id] = {

                    **job,

                    "vector_score": None,
                    "vector_rank": None,

                    "graph_rank": rank,

                    "graph_matched_skills": job.get(
                        "matched_skills", 0
                    ),

                    "matched_skills": 0,
                    "matched_skill_names": [],

                    "skills": []

                }

        # --------------------------------------
        # STEP 3: ENRICH ALL MERGED JOBS
        # --------------------------------------

        results = list(merged.values())

        print("\nEnriching retrieved jobs with Neo4j skills...")

        results = self.enrich_with_skills(
            results,
            requested_skills=skills
        )

        print("Skills enrichment completed.")

        # --------------------------------------
        # STEP 4: RECIPROCAL RANK FUSION
        # --------------------------------------

        k = 60

        for job in results:

            rrf_score = 0.0

            vector_rank = job.get("vector_rank")
            graph_rank = job.get("graph_rank")

            if vector_rank is not None:

                rrf_score += 1 / (k + vector_rank)

            if graph_rank is not None:

                rrf_score += 1 / (k + graph_rank)

            job["rrf_score"] = rrf_score

        # --------------------------------------
        # STEP 5: FINAL RANKING
        # --------------------------------------

        results.sort(
            key=lambda job: (
                job["rrf_score"],
                job.get("matched_skills", 0),
                job.get("vector_score") or 0
            ),
            reverse=True
        )

        return results[:top_k]

    # ==========================================
    # 5. CLOSE CONNECTION
    # ==========================================

    def close(self):

        self.client.close()


# ==============================================
# 6. TEST
# ==============================================

if __name__ == "__main__":

    retriever = HybridRetriever()

    try:

        results = retriever.hybrid_search(
            query="Data Analyst with Python and SQL",
            skills=["Python", "SQL"],
            location="Alger",
            top_k=10
        )

        print("\n" + "=" * 85)
        print("SKILLGRAPH AI — IMPROVED HYBRID SEARCH")
        print("=" * 85)

        for i, job in enumerate(results, start=1):

            print(f"\n{i}. {job['job_title']}")

            print(f"Company: {job.get('company')}")
            print(f"Location: {job.get('location')}")
            print(f"Sector: {job.get('sector')}")

            print(f"Vector Score: {job.get('vector_score')}")

            print(f"Extracted Skills: {job.get('skills', [])}")

            print(
                "Requested Skills Found:",
                job.get("matched_skill_names", [])
            )

            print(
                "Number of Matched Skills:",
                job.get("matched_skills", 0)
            )

            print(
                "Graph Search Matched Skills:",
                job.get("graph_matched_skills", 0)
            )

            print(f"Vector Rank: {job.get('vector_rank')}")
            print(f"Graph Rank: {job.get('graph_rank')}")

            print(f"RRF Score: {job['rrf_score']:.6f}")

            print(f"Source: {job.get('source_url')}")

            print("-" * 85)

    finally:

        retriever.close()
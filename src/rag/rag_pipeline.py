import os
from google import genai
from google.genai import types

from src.rag.hybrid_retrieval import HybridRetriever


DEFAULT_TOP_K = 5
MODEL_NAME = "gemini-3.5-flash-lite"


class SkillGraphRAG:

    def __init__(self):
        print("Initializing SkillGraph AI RAG Pipeline...")

        self.retriever = HybridRetriever()

        print("RAG Pipeline initialized successfully!")

    # --------------------------------------------------
    # 1. RETRIEVE JOBS
    # --------------------------------------------------

    def retrieve_jobs(
        self,
        question,
        skills=None,
        location=None,
        sector=None,
        top_k=DEFAULT_TOP_K
    ):

        print("\nRetrieving relevant jobs...")

        jobs = self.retriever.hybrid_search(
            query=question,
            skills=skills or [],
            location=location,
            sector=sector,
            top_k=top_k
        )

        print(f"Retrieved {len(jobs)} jobs.")

        return jobs

    # --------------------------------------------------
    # 2. ANALYZE SKILL OVERLAP
    # --------------------------------------------------

    def analyze_skill_overlap(self, job, requested_skills):

        # Prefer the overlap already calculated by HybridRetriever
        if "matched_skill_names" in job:
            return job.get("matched_skill_names", [])

        extracted_skills = job.get("skills", [])

        extracted_lower = {
            skill.strip().lower()
            for skill in extracted_skills
            if isinstance(skill, str)
        }

        return [
            skill
            for skill in requested_skills
            if skill.strip().lower() in extracted_lower
        ]

    # --------------------------------------------------
    # 3. BUILD CONTEXT
    # --------------------------------------------------

    def build_context(self, jobs, requested_skills=None):

        if not jobs:
            return "No relevant job offers were retrieved."

        requested_skills = requested_skills or []

        context = []

        for index, job in enumerate(jobs, start=1):

            extracted_skills = job.get("skills", [])

            skill_overlap = self.analyze_skill_overlap(
                job,
                requested_skills
            )

            # Keep graph retrieval indicator separate
            graph_matched = job.get(
                "graph_matched_skills",
                0
            )

            job_info = f"""
JOB {index}

Title: {job.get('job_title', 'Not available')}

Company: {job.get('company', 'Not available')}

Location: {job.get('location', 'Not available')}

Sector: {job.get('sector', 'Not available')}

Contract: {job.get('contract_type', 'Not available')}

Extracted Skills:
{', '.join(extracted_skills) if extracted_skills else 'No extracted skills available'}

User Requested Skills:
{', '.join(requested_skills) if requested_skills else 'No specific skills supplied'}

Requested Skills Found in Extracted Skills:
{', '.join(skill_overlap) if skill_overlap else 'None identified'}

Number of Requested Skills Found:
{len(skill_overlap)}

Graph Search Matched Skills:
{graph_matched}

Vector Similarity:
{job.get('vector_score', 'Not available')}

Vector Rank:
{job.get('vector_rank', 'Not available')}

Graph Rank:
{job.get('graph_rank', 'Not available')}

RRF Ranking Score:
{job.get('rrf_score', 'Not available')}

Source URL:
{job.get('source_url', 'Not available')}
"""

            context.append(job_info)

        return "\n".join(context)

    # --------------------------------------------------
    # 4. GENERATE ANSWER WITH GEMINI
    # --------------------------------------------------

    def generate_answer(self, question, context):

        prompt = f"""
You are SkillGraph AI, a career intelligence assistant
specialized in the Algerian job market.

You must answer using ONLY the retrieved job information
provided below for factual claims about job offers.

STRICT EVIDENCE RULES:

1. Never invent a job, company, location, skill,
   contract type, statistic or source link.

2. Extracted Skills are skills identified in the collected
   job-offer data. They are NOT automatically mandatory
   job requirements.

3. Never write "this job requires Python" simply because
   Python appears in Extracted Skills.

4. Use this wording instead:
   "Python was identified among the extracted skills
   associated with this offer."

5. If a requested skill is not listed for a job, say:
   "This skill was not identified in the extracted data."
   Do not conclude that the real job does not require it.

6. Requested Skills Found in Extracted Skills represents
   the overlap between the user's requested skills and
   the extracted skills of that job.

7. Graph Search Matched Skills is a retrieval indicator.
   It is NOT a candidate suitability score.

8. Vector Similarity, Vector Rank, Graph Rank and
   RRF Ranking Score are retrieval indicators only.
   They are NOT accuracy, probability or fit percentages.

9. Never rank candidates or claim job suitability
   based only on Vector Similarity or RRF.

10. Do not claim that all retrieved jobs require
    every skill mentioned in the user's question.

11. Discuss each job using its own extracted evidence.
    Do not transfer skills from one job to another.

12. Include the job title, company and location
    when this information is available.

13. Include the original source URL when available.

14. If the evidence is insufficient, say so clearly.
    Do not fill missing information with assumptions.

15. Distinguish retrieved evidence from general
    career advice.

16. The dataset is a collected sample of Emploitic
    job offers. It does not represent the entire
    Algerian labor market.

ANSWER STRUCTURE:

- Start with a short summary of the search results.
- Present the most relevant retrieved offers.
- For each offer, explain which requested skills
  were identified in its extracted skills.
- Clearly mention evidence limitations.
- End with a short practical recommendation if relevant.

LANGUAGE:
Answer in the same language as the user's question:
English, French or Arabic.

USER QUESTION:
{question}

RETRIEVED JOB INFORMATION:
{context}

Now produce an accurate, concise and evidence-based answer.
"""

        # Get API key from Streamlit Secrets or local environment
        api_key = None

        try:
            import streamlit as st
            api_key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing. "
                "Configure it in Streamlit Secrets or local environment."
            )

        # Initialize Gemini client
        client = genai.Client(api_key=api_key)

        # Generate grounded answer
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.1
            )
        )

        if not response.text:
            return "Gemini returned an empty response."

        return response.text.strip()

    # --------------------------------------------------
    # 5. MAIN ASK FUNCTION
    # --------------------------------------------------

    def ask(
        self,
        question,
        skills=None,
        location=None,
        sector=None,
        top_k=DEFAULT_TOP_K
    ):

        print("\n" + "=" * 65)
        print("SKILLGRAPH AI — HYBRID RAG")
        print("=" * 65)

        print(f"\nQuestion: {question}")

        requested_skills = skills or []

        # Retrieve jobs
        jobs = self.retrieve_jobs(
            question=question,
            skills=requested_skills,
            location=location,
            sector=sector,
            top_k=top_k
        )

        # Handle empty results
        if not jobs:

            answer = (
                "I could not retrieve relevant job offers "
                "from the available dataset. "
                "Try modifying your search criteria."
            )

            print("\n" + answer)

            return {
                "question": question,
                "answer": answer,
                "jobs": []
            }

        # Build evidence context
        context = self.build_context(
            jobs,
            requested_skills
        )

        # Generate answer
        print("\nGenerating grounded answer with Gemini...")

        answer = self.generate_answer(
            question,
            context
        )

        print("\n" + "=" * 65)
        print("GENERATED ANSWER")
        print("=" * 65)

        print(answer)

        return {
            "question": question,
            "answer": answer,
            "jobs": jobs,
            "context": context
        }

    # --------------------------------------------------
    # 6. CLOSE CONNECTIONS
    # --------------------------------------------------

    def close(self):

        self.retriever.close()


# ------------------------------------------------------
# TEST
# ------------------------------------------------------

if __name__ == "__main__":

    rag = SkillGraphRAG()

    try:

        result = rag.ask(
            question="Find Data Analyst jobs requiring Python and SQL in Algeria.",
            skills=["Python", "SQL"],
            top_k=5
        )

    finally:

        rag.close()

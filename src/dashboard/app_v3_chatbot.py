import math
import sys
import html
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from neo4j_client import Neo4jClient


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="SkillGraph AI | Algeria Job Intelligence",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# 2. BRANDING / CSS
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #F5F7FC; }
[data-testid="stSidebar"] { background: #101C36; }
[data-testid="stSidebar"] * { color: white !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding: 3px 0; }
[data-testid="stSidebar"] hr { border-color: #33415F; }

.hero {
    background: linear-gradient(120deg, #101C36, #174B91, #087EAA);
    padding: 34px 38px; border-radius: 18px; color: white; margin-bottom: 24px;
    box-shadow: 0 8px 24px rgba(16,28,54,.12);
}
.hero h1 { font-size: 38px; font-weight: 800; margin: 0 0 5px 0; color: white; }
.hero p { font-size: 15px; color: #DCEBFF; margin: 5px 0; }
.kpi-card {
    background: white; padding: 20px 22px; border-radius: 15px;
    border-left: 5px solid #168BCE; box-shadow: 0 3px 15px rgba(0,0,0,.05);
    min-height: 105px; margin-bottom: 12px;
}
.kpi-title { color: #64748B; font-size: 13px; font-weight: 600; }
.kpi-value { color: #101C36; font-size: 29px; font-weight: 800; margin-top: 7px; }
.section-title { color: #101C36; font-size: 23px; font-weight: 800; margin: 22px 0 13px; }
.info-card {
    background: white; padding: 19px; border-radius: 15px;
    box-shadow: 0 3px 15px rgba(0,0,0,.05); margin-bottom: 12px;
}
.small-muted { color: #64748B; font-size: 13px; }
.footer { text-align: center; color: #64748B; padding: 25px; margin-top: 35px; }
div[data-testid="stMetric"] {
    background: white; padding: 14px 17px; border-radius: 13px;
    box-shadow: 0 3px 15px rgba(0,0,0,.04);
}
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] { background: white; border-radius: 8px 8px 0 0; }

/* Hybrid AI assistant */
.assistant-hero {
    background: radial-gradient(circle at 90% 10%, rgba(0,210,255,.22), transparent 30%),
                linear-gradient(120deg,#0B1630,#123B73,#087EAA);
    padding: 35px; border-radius: 22px; color: white; margin-bottom: 25px;
    box-shadow: 0 12px 35px rgba(10,40,90,.15);
}
.assistant-hero h1 { color: white; font-size: 36px; font-weight: 800; margin: 12px 0; }
.assistant-hero p { color: #D8E8FA; font-size: 15px; max-width: 750px; line-height: 1.7; }
.assistant-badge { color: #8DEBFF; font-size: 11px; font-weight: 800; letter-spacing: 1.5px; }
.assistant-tech span {
    display: inline-block; background: rgba(255,255,255,.12);
    border: 1px solid rgba(255,255,255,.15); padding: 7px 11px;
    margin: 5px 5px 0 0; border-radius: 8px; font-size: 10px;
    font-weight: 700; color: #EAF8FF;
}
.rag-job-card {
    background: white; border: 1px solid #E3ECF8; border-left: 4px solid #168BCE;
    border-radius: 14px; padding: 18px; margin: 12px 0;
    box-shadow: 0 4px 16px rgba(15,40,80,.05);
}
.rag-job-number { color: #168BCE; font-size: 10px; font-weight: 800; letter-spacing: 1px; }
.rag-job-card h3 { color: #102344; font-size: 18px; margin: 7px 0; }
.rag-company { color: #087EAA; font-weight: 700; font-size: 14px; }
.rag-meta { color: #64748B; font-size: 12px; margin: 7px 0; }
.rag-skill {
    display: inline-block; background: #EAF5FF; color: #145A91;
    border-radius: 20px; padding: 5px 9px; margin: 3px;
    font-size: 11px; font-weight: 600;
}
.rag-score { color: #64748B; font-size: 11px; margin-top: 10px; }
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. PROJECT PATH + NEO4J CONNECTION
# =========================================================
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


@st.cache_resource
def get_neo4j_client():
    try:
        client = Neo4jClient()
        return client, None
    except Exception as exc:
        return None, str(exc)


@st.cache_resource(show_spinner=False)
def get_rag_pipeline():
    """Create the existing Hybrid RAG pipeline once per Streamlit session."""
    from src.rag.rag_pipeline import SkillGraphRAG
    return SkillGraphRAG()


db, db_error = get_neo4j_client()


def query(cypher, parameters=None):
    """Run a read query safely and return records as dictionaries."""
    if db is None:
        return []
    try:
        return db.query(cypher, parameters or {})
    except Exception as exc:
        st.error(f"Neo4j query error: {exc}")
        return []


# =========================================================
# 4. CACHED DATA ACCESS FUNCTIONS
# =========================================================
@st.cache_data(ttl=300, show_spinner=False)
def load_graph_statistics():
    nodes = query("""
        MATCH (n)
        RETURN labels(n)[0] AS node_type, count(n) AS total
        ORDER BY node_type
    """)
    rels = query("""
        MATCH ()-[r]->()
        RETURN type(r) AS relationship_type, count(r) AS total
        ORDER BY total DESC
    """)
    return {"nodes": nodes, "relationships": rels}


@st.cache_data(ttl=300, show_spinner=False)
def load_top_skills(limit=20):
    return query("""
        MATCH (j:Job)-[:REQUIRES_SKILL]->(s:Skill)
        RETURN s.skill AS skill, count(DISTINCT j) AS job_count
        ORDER BY job_count DESC
        LIMIT $limit
    """, {"limit": int(limit)})


@st.cache_data(ttl=300, show_spinner=False)
def load_sectors():
    return query("""
        MATCH (j:Job)-[:BELONGS_TO]->(s:Sector)
        RETURN s.sector AS sector, count(DISTINCT j) AS total_jobs
        ORDER BY total_jobs DESC
    """)


@st.cache_data(ttl=300, show_spinner=False)
def load_contracts():
    return query("""
        MATCH (j:Job)
        WHERE j.contractType IS NOT NULL
        RETURN j.contractType AS contract, count(j) AS total
        ORDER BY total DESC
    """)


@st.cache_data(ttl=300, show_spinner=False)
def load_top_companies(limit=15):
    return query("""
        MATCH (c:Company)-[:POSTED_JOB]->(j:Job)
        RETURN c.company AS company, count(DISTINCT j) AS total_jobs
        ORDER BY total_jobs DESC
        LIMIT $limit
    """, {"limit": int(limit)})


@st.cache_data(ttl=300, show_spinner=False)
def load_top_locations(limit=20):
    return query("""
        MATCH (j:Job)-[:LOCATED_IN]->(w:Wilaya)
        RETURN w.wilaya AS location, count(DISTINCT j) AS total_jobs
        ORDER BY total_jobs DESC
        LIMIT $limit
    """, {"limit": int(limit)})


@st.cache_data(ttl=300, show_spinner=False)
def load_jobs(limit=500):
    return query("""
        MATCH (j:Job)
        OPTIONAL MATCH (c:Company)-[:POSTED_JOB]->(j)
        OPTIONAL MATCH (j)-[:BELONGS_TO]->(sec:Sector)
        OPTIONAL MATCH (j)-[:LOCATED_IN]->(w:Wilaya)
        RETURN elementId(j) AS job_key,
               j.jobTitle AS title,
               coalesce(c.company, j.company, 'Not specified') AS company,
               coalesce(sec.sector, j.sector, 'Not specified') AS sector,
               coalesce(w.wilaya, j.location, 'Not specified') AS location,
               j.contractType AS contract,
               j.positionLevel AS position_level,
               j.education AS education,
               j.experience AS experience,
               j.sourceUrl AS source_url
        ORDER BY title
        LIMIT $limit
    """, {"limit": int(limit)})


@st.cache_data(ttl=300, show_spinner=False)
def load_job_skills(job_key):
    return query("""
        MATCH (j:Job)-[:REQUIRES_SKILL]->(s:Skill)
        WHERE elementId(j) = $job_key
        RETURN s.skill AS skill
        ORDER BY skill
    """, {"job_key": job_key})


@st.cache_data(ttl=300, show_spinner=False)
def load_analyst_jobs(limit=300):
    return query("""
        MATCH (j:Job)
        WHERE j.jobTitle IS NOT NULL AND (
            toLower(j.jobTitle) CONTAINS 'analyst' OR
            toLower(j.jobTitle) CONTAINS 'analyste' OR
            toLower(j.jobTitle) CONTAINS 'analytique' OR
            toLower(j.jobTitle) CONTAINS 'reporting' OR
            toLower(j.jobTitle) CONTAINS 'analyse data' OR
            toLower(j.jobTitle) CONTAINS 'data analyst'
        )
        OPTIONAL MATCH (c:Company)-[:POSTED_JOB]->(j)
        OPTIONAL MATCH (j)-[:REQUIRES_SKILL]->(s:Skill)
        OPTIONAL MATCH (j)-[:BELONGS_TO]->(sec:Sector)
        OPTIONAL MATCH (j)-[:LOCATED_IN]->(w:Wilaya)
        RETURN elementId(j) AS job_key,
               j.jobTitle AS title,
               coalesce(c.company, j.company, 'Not specified') AS company,
               coalesce(sec.sector, j.sector, 'Not specified') AS sector,
               coalesce(w.wilaya, j.location, 'Not specified') AS location,
               collect(DISTINCT s.skill) AS skills
        ORDER BY title
        LIMIT $limit
    """, {"limit": int(limit)})


@st.cache_data(ttl=300, show_spinner=False)
def load_sector_skill_profile(sector_name, limit=12):
    return query("""
        MATCH (j:Job)-[:BELONGS_TO]->(sec:Sector)
        MATCH (j)-[:REQUIRES_SKILL]->(s:Skill)
        WHERE sec.sector = $sector
        RETURN s.skill AS skill, count(DISTINCT j) AS job_count
        ORDER BY job_count DESC
        LIMIT $limit
    """, {"sector": sector_name, "limit": int(limit)})


@st.cache_data(ttl=300, show_spinner=False)
def load_skill_cooccurrence(skill_name, limit=15):
    return query("""
        MATCH (j:Job)-[:REQUIRES_SKILL]->(s1:Skill)
        MATCH (j)-[:REQUIRES_SKILL]->(s2:Skill)
        WHERE s1.skill = $skill AND s2.skill <> $skill
        RETURN s2.skill AS related_skill, count(DISTINCT j) AS cooccurrence
        ORDER BY cooccurrence DESC
        LIMIT $limit
    """, {"skill": skill_name, "limit": int(limit)})


@st.cache_data(ttl=300, show_spinner=False)
def load_skill_network_stats():
    return query("""
        MATCH (j:Job)-[:REQUIRES_SKILL]->(s1:Skill)
        MATCH (j)-[:REQUIRES_SKILL]->(s2:Skill)
        WHERE s1 <> s2
        WITH s1, s2, count(DISTINCT j) AS weight
        RETURN s1.skill AS skill,
               count(DISTINCT s2) AS connected_skills,
               sum(weight) AS cooccurrence_sum
        ORDER BY connected_skills DESC, cooccurrence_sum DESC
        LIMIT 30
    """)


@st.cache_data(ttl=300, show_spinner=False)
def load_relationship_counts():
    return query("""
        MATCH ()-[r]->()
        RETURN type(r) AS relationship, count(r) AS total
        ORDER BY total DESC
    """)


@st.cache_data(ttl=300, show_spinner=False)
def load_graph_sample(skill_name, limit=25):
    return query("""
        MATCH (c:Company)-[:POSTED_JOB]->(j:Job)-[:REQUIRES_SKILL]->(s:Skill)
        WHERE s.skill = $skill
        RETURN c.company AS company,
               j.jobTitle AS title,
               s.skill AS skill
        LIMIT $limit
    """, {"skill": skill_name, "limit": int(limit)})


@st.cache_data(ttl=300, show_spinner=False)
def load_matching_jobs(candidate_skills, minimum_evidence=4, limit=300):
    if not candidate_skills:
        return []
    return query("""
        MATCH (j:Job)-[:REQUIRES_SKILL]->(s:Skill)
        WITH j, collect(DISTINCT s.skill) AS job_skills
        WHERE size(job_skills) >= $minimum_evidence
        WITH j, job_skills,
             [x IN job_skills WHERE x IN $candidate_skills] AS matched
        WHERE size(matched) > 0
        OPTIONAL MATCH (c:Company)-[:POSTED_JOB]->(j)
        OPTIONAL MATCH (j)-[:BELONGS_TO]->(sec:Sector)
        OPTIONAL MATCH (j)-[:LOCATED_IN]->(w:Wilaya)
        RETURN elementId(j) AS job_key,
               j.jobTitle AS title,
               coalesce(c.company, j.company, 'Not specified') AS company,
               coalesce(sec.sector, j.sector, 'Not specified') AS sector,
               coalesce(w.wilaya, j.location, 'Not specified') AS location,
               job_skills,
               matched,
               size(matched) AS matched_count,
               size(job_skills) AS evidence_count,
               round(100.0 * size(matched) / size(job_skills), 1) AS match_score
        ORDER BY match_score DESC, matched_count DESC
        LIMIT $limit
    """, {
        "candidate_skills": candidate_skills,
        "minimum_evidence": int(minimum_evidence),
        "limit": int(limit),
    })


@st.cache_data(ttl=300, show_spinner=False)
def load_similarity_candidates(job_key, limit=25):
    return query("""
        MATCH (j1:Job)-[:REQUIRES_SKILL]->(s:Skill)<-[:REQUIRES_SKILL]-(j2:Job)
        WHERE elementId(j1) = $job_key AND elementId(j2) <> $job_key
        WITH j1, j2, collect(DISTINCT s.skill) AS common_skills
        WHERE size(common_skills) >= 2
        OPTIONAL MATCH (j1)-[:REQUIRES_SKILL]->(s1:Skill)
        WITH j1, j2, common_skills, collect(DISTINCT s1.skill) AS skills1
        OPTIONAL MATCH (j2)-[:REQUIRES_SKILL]->(s2:Skill)
        WITH j1, j2, common_skills, skills1, collect(DISTINCT s2.skill) AS skills2
        OPTIONAL MATCH (c2:Company)-[:POSTED_JOB]->(j2)
        WITH j2, common_skills, skills1, skills2, c2,
             size(common_skills) AS intersection_size,
             size(skills1) + size(skills2) - size(common_skills) AS union_size
        RETURN j2.jobTitle AS similar_title,
               coalesce(c2.company, j2.company, 'Not specified') AS company,
               common_skills,
               intersection_size,
               CASE WHEN union_size = 0 THEN 0
                    ELSE round(100.0 * intersection_size / union_size, 1)
               END AS jaccard_percent
        ORDER BY jaccard_percent DESC, intersection_size DESC
        LIMIT $limit
    """, {"job_key": job_key, "limit": int(limit)})


@st.cache_data(ttl=300, show_spinner=False)
def load_gap_skills(candidate_skills, limit=25):
    if not candidate_skills:
        return []
    return query("""
        MATCH (j:Job)-[:REQUIRES_SKILL]->(s:Skill)
        WITH j, collect(DISTINCT s.skill) AS skills
        WHERE size(skills) >= 4 AND any(x IN skills WHERE x IN $candidate_skills)
        UNWIND skills AS skill
        WITH skill, count(DISTINCT j) AS job_count
        WHERE NOT skill IN $candidate_skills
        RETURN skill, job_count
        ORDER BY job_count DESC
        LIMIT $limit
    """, {"candidate_skills": candidate_skills, "limit": int(limit)})


# =========================================================
# 5. SMALL REUSABLE UI HELPERS
# =========================================================
def show_kpi(title, value):
    if isinstance(value, (int, float)):
        display_value = f"{value:,.0f}"
    else:
        display_value = str(value)
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{display_value}</div>
    </div>
    """, unsafe_allow_html=True)


def section(title):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def show_empty(message="No records found for this selection."):
    st.info(message)


def chart_layout(fig, height=430):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=15, r=15, t=65, b=20),
        font=dict(family="DM Sans, sans-serif", color="#24324B"),
        paper_bgcolor="white",
        plot_bgcolor="white",
    )
    return fig


def render_rag_job_cards(jobs, key_prefix="rag"):
    """Render retrieved offers with source links and extracted-skill evidence.

    key_prefix keeps Streamlit widget keys unique across chat history and the
    currently displayed response.
    """
    if not jobs:
        st.info("No job offers were retrieved for this question.")
        return

    for index, job in enumerate(jobs, 1):
        title = html.escape(
         str(job.get("job_title") or job.get("title") or "Untitled offer")
        )
        company = html.escape(str(job.get("company") or "Not specified"))
        location = html.escape(str(job.get("location") or "Not specified"))
        sector = html.escape(str(job.get("sector") or "Not specified"))

        skills = job.get("skills") or []
        skills_html = "".join(
            f'<span class="rag-skill">{html.escape(str(skill))}</span>'
            for skill in skills
        )

        similarity = job.get("vector_score")
        score_text = (
            f"Semantic similarity: {similarity:.3f}"
            if isinstance(similarity, (int, float))
            else "Retrieved from the knowledge graph"
        )

        st.markdown(f"""
        <div class="rag-job-card">
            <div class="rag-job-number">RETRIEVED OFFER {index}</div>
            <h3>{title}</h3>
            <div class="rag-company">{company}</div>
            <div class="rag-meta">{location} · {sector}</div>
            <div>{skills_html}</div>
            <div class="rag-score">{score_text}</div>
        </div>
        """, unsafe_allow_html=True)

        source_url = job.get("source_url")
        if source_url and str(source_url).startswith(("https://", "http://")):
            st.link_button(
                "View original Emploitic offer",
                source_url,
                key=f"{key_prefix}_source_{index}_{abs(hash(str(source_url)))}"
            )


# =========================================================
# 6. LOAD LIVE GRAPH COUNTS
# =========================================================
graph_stats = load_graph_statistics() if db else {"nodes": [], "relationships": []}


def node_count(label):
    return next(
        (x["total"] for x in graph_stats["nodes"] if x["node_type"] == label),
        0
    )


TOTAL_JOBS = node_count("Job")
TOTAL_COMPANIES = node_count("Company")
TOTAL_SKILLS = node_count("Skill")
TOTAL_LOCATIONS = node_count("Wilaya")
TOTAL_SECTORS = node_count("Sector")
TOTAL_NODES = sum(x["total"] for x in graph_stats["nodes"])
TOTAL_RELATIONSHIPS = sum(x["total"] for x in graph_stats["relationships"])


# =========================================================
# 7. SIDEBAR
# =========================================================
PAGES = [
    "Executive Overview",
    "Job Market Explorer",
    "Skills Intelligence",
    "Sector Intelligence",
    "Data Analyst Career Hub",
    "Neo4j Explorer",
    "Job Similarity",
    "Smart Job Matching",
    "Skill Gap Analyzer",
    "AI Career Assistant",
]

with st.sidebar:
    st.markdown("# 🚀 SkillGraph AI")
    st.caption("ALGERIA JOB MARKET INTELLIGENCE")
    st.markdown("---")
    page = st.radio("NAVIGATION", PAGES, label_visibility="visible")
    st.markdown("---")

    if db is not None:
        st.success("Neo4j Aura Connected")
    else:
        st.error("Neo4j Connection Failed")
        st.caption(db_error or "Check your .env file and Neo4j Aura status.")

    st.caption("Data Partner")
    st.write("Emploitic")
    st.caption("Developed by")
    st.write("BENAZIBA ZAHIA")
    st.caption("Institution")
    st.write("ENSSEA")
    st.markdown("---")
    if st.button("🔄 Refresh dashboard data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.caption("Data refresh interval: 5 minutes")


# =========================================================
# 8. EXECUTIVE OVERVIEW
# =========================================================
if page == "Executive Overview":
    st.markdown("""
    <div class="hero">
        <h1>SkillGraph AI</h1>
        <p><b>Algeria Job Market & Career Intelligence</b></p>
        <p>Explore employment trends, discover in-demand skills and understand career opportunities through data analytics and AI-powered retrieval.</p>
    </div>
    """, unsafe_allow_html=True)

    section("Platform Overview")
    cols = st.columns(4)
    for col, (label, value) in zip(cols, [
        ("Job Offers", TOTAL_JOBS),
        ("Companies", TOTAL_COMPANIES),
        ("Skills Identified", TOTAL_SKILLS),
        ("Location Values", TOTAL_LOCATIONS),
    ]):
        with col:
            show_kpi(label, value)

    cols = st.columns(2)
    for col, (label, value) in zip(cols, [
        ("Sectors Covered", TOTAL_SECTORS),
        ("AI Career Assistant", "Hybrid RAG"),
    ]):
        with col:
            show_kpi(label, value)

    section("Market Intelligence")
    col1, col2 = st.columns(2)
    with col1:
        rows = load_top_skills(10)
        if rows:
            df = pd.DataFrame(rows).sort_values("job_count")
            fig = px.bar(
                df, x="job_count", y="skill", orientation="h",
                title="Top 10 Most Mentioned Skills",
                color="job_count", color_continuous_scale="Blues"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(chart_layout(fig, 440), use_container_width=True)
        else:
            show_empty()
    with col2:
        rows = load_sectors()
        if rows:
            df = pd.DataFrame(rows)
            fig = px.pie(
                df, names="sector", values="total_jobs",
                title="Job Offers by Sector", hole=.48
            )
            st.plotly_chart(chart_layout(fig, 440), use_container_width=True)
        else:
            show_empty()

    section("Market Highlights")
    col1, col2, col3 = st.columns(3)
    top_companies = load_top_companies(1)
    top_locations = load_top_locations(1)
    top_skill = load_top_skills(1)

    with col1:
        if top_skill:
            show_kpi("Most Mentioned Skill", top_skill[0]["skill"])
        else:
            show_kpi("Most Mentioned Skill", "N/A")
    with col2:
        if top_companies:
            show_kpi("Leading Employer in Sample", top_companies[0]["company"])
        else:
            show_kpi("Leading Employer in Sample", "N/A")
    with col3:
        if top_locations:
            show_kpi("Most Represented Location Value", top_locations[0]["location"])
        else:
            show_kpi("Most Represented Location Value", "N/A")

    st.caption(
        "Counts are live database counts. Location values are raw source labels, "
        "not a verified official wilaya classification. The collected offers are "
        "a project dataset, not a census of the Algerian labour market."
    )


# =========================================================
# 9. JOB MARKET EXPLORER
# =========================================================
elif page == "Job Market Explorer":
    st.title("🔎 Job Market Explorer")
    st.write("Explore employers, sectors, raw location values, contracts and individual job offers.")

    col1, col2 = st.columns(2)
    with col1:
        rows = load_top_companies(15)
        if rows:
            df = pd.DataFrame(rows).sort_values("total_jobs")
            fig = px.bar(
                df, x="total_jobs", y="company", orientation="h",
                title="Top 15 Companies by Number of Offers",
                color="total_jobs", color_continuous_scale="Blues"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(chart_layout(fig, 560), use_container_width=True)
    with col2:
        rows = load_top_locations(20)
        if rows:
            df = pd.DataFrame(rows).sort_values("total_jobs")
            fig = px.bar(
                df, x="total_jobs", y="location", orientation="h",
                title="Top 20 Job Location Values",
                color="total_jobs", color_continuous_scale="Teal"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(chart_layout(fig, 560), use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        rows = load_contracts()
        if rows:
            df = pd.DataFrame(rows)
            fig = px.pie(
                df, names="contract", values="total",
                title="Contract Taxonomy Distribution", hole=.45
            )
            st.plotly_chart(chart_layout(fig, 390), use_container_width=True)
    with col2:
        rows = load_sectors()
        if rows:
            df = pd.DataFrame(rows)
            fig = px.bar(df, x="sector", y="total_jobs", title="Offers by Sector")
            fig.update_layout(xaxis_tickangle=-30)
            st.plotly_chart(chart_layout(fig, 390), use_container_width=True)

    section("Search Job Offers")
    jobs = load_jobs(1000)
    if jobs:
        df = pd.DataFrame(jobs)
        q = st.text_input("Search by job title or company", key="market_search")
        sectors = ["All"] + sorted(df["sector"].dropna().astype(str).unique().tolist())
        selected_sector = st.selectbox("Filter by sector", sectors)
        if q:
            df = df[
                df["title"].fillna("").str.contains(q, case=False) |
                df["company"].fillna("").str.contains(q, case=False)
            ]
        if selected_sector != "All":
            df = df[df["sector"] == selected_sector]
        st.caption(f"Showing {len(df):,} records from the loaded sample (maximum 1,000).")
        st.dataframe(
            df.drop(columns=["job_key"], errors="ignore"),
            use_container_width=True, hide_index=True
        )
    else:
        show_empty("No job records could be loaded from Neo4j.")


# =========================================================
# 10. SKILLS INTELLIGENCE
# =========================================================
elif page == "Skills Intelligence":
    st.title("🧠 Skills Intelligence")
    st.write("Explore skill frequency, co-occurrence and the connectivity of skills across job descriptions.")

    limit = st.slider("Number of skills to display", 5, 30, 20)
    rows = load_top_skills(limit)
    if rows:
        df = pd.DataFrame(rows)
        col1, col2 = st.columns([1.4, 1])
        with col1:
            fig = px.bar(
                df.sort_values("job_count"), x="job_count", y="skill",
                orientation="h", text="job_count",
                title=f"Top {limit} Skill Mentions",
                color="job_count", color_continuous_scale="Blues"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(chart_layout(fig, 650), use_container_width=True)
        with col2:
            st.subheader("Skill frequency table")
            st.dataframe(df, use_container_width=True, hide_index=True, height=600)

    section("Skill Co-occurrence Explorer")
    skill_options = [x["skill"] for x in load_top_skills(62)]
    if skill_options:
        selected_skill = st.selectbox("Choose a skill", skill_options)
        related = load_skill_cooccurrence(selected_skill, 15)
        if related:
            rdf = pd.DataFrame(related).sort_values("cooccurrence")
            fig = px.bar(
                rdf, x="cooccurrence", y="related_skill", orientation="h",
                title=f"Skills appearing with {selected_skill}"
            )
            st.plotly_chart(chart_layout(fig, 460), use_container_width=True)
            st.caption(
                "Co-occurrence means two skills were extracted from the same job offer; "
                "it does not prove one skill requires the other."
            )

    section("Most Connected Skills")
    network_stats = load_skill_network_stats()
    if network_stats:
        ndf = pd.DataFrame(network_stats)
        fig = px.bar(
            ndf.head(15).sort_values("connected_skills"),
            x="connected_skills", y="skill", orientation="h",
            title="Top Skills by Number of Distinct Co-occurring Skills"
        )
        st.plotly_chart(chart_layout(fig, 470), use_container_width=True)
        st.dataframe(ndf, use_container_width=True, hide_index=True)


# =========================================================
# 11. SECTOR INTELLIGENCE
# =========================================================
elif page == "Sector Intelligence":
    st.title("🏢 Sector Intelligence")
    sectors = load_sectors()
    if sectors:
        df = pd.DataFrame(sectors)
        col1, col2 = st.columns([1.3, 1])
        with col1:
            fig = px.bar(
                df.sort_values("total_jobs"), x="total_jobs", y="sector",
                orientation="h", title="Job Offers by Sector",
                color="total_jobs", color_continuous_scale="Blues"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(chart_layout(fig, 520), use_container_width=True)
        with col2:
            st.subheader("Sector distribution")
            st.dataframe(df, use_container_width=True, hide_index=True)

        section("Skills by Sector")
        sector_choice = st.selectbox("Select a sector", df["sector"].tolist())
        skill_rows = load_sector_skill_profile(sector_choice, 15)
        if skill_rows:
            sdf = pd.DataFrame(skill_rows).sort_values("job_count")
            fig = px.bar(
                sdf, x="job_count", y="skill", orientation="h",
                title=f"Most Mentioned Skills — {sector_choice}"
            )
            st.plotly_chart(chart_layout(fig, 500), use_container_width=True)
            st.dataframe(pd.DataFrame(skill_rows), use_container_width=True, hide_index=True)

        contracts = load_contracts()
        if contracts:
            st.caption(
                "Contract categories reflect the source dataset's taxonomy and should "
                "not be interpreted as verified legal contract durations."
            )
    else:
        show_empty()


# =========================================================
# 12. DATA ANALYST CAREER HUB
# =========================================================
elif page == "Data Analyst Career Hub":
    st.title("📊 Data Analyst Career Hub")
    st.write("Explore offers whose titles mention analyst, analyse data, analytique or reporting.")

    rows = load_analyst_jobs(300)
    if rows:
        df = pd.DataFrame(rows)
        df["skills_text"] = df["skills"].apply(
            lambda values: ", ".join(values) if isinstance(values, list) else ""
        )
        c1, c2, c3 = st.columns(3)
        with c1:
            show_kpi("Related offers", len(df))
        with c2:
            show_kpi("Companies represented", df["company"].nunique())
        with c3:
            skill_mentions = sum(len(x) for x in df["skills"] if isinstance(x, list))
            show_kpi("Extracted skill mentions", skill_mentions)

        search = st.text_input("Search title, company or skill", key="analyst_search")
        company_options = ["All"] + sorted(df["company"].dropna().unique().tolist())
        company_filter = st.selectbox("Company filter", company_options)
        filtered = df.copy()
        if search:
            mask = (
                filtered["title"].fillna("").str.contains(search, case=False) |
                filtered["company"].fillna("").str.contains(search, case=False) |
                filtered["skills_text"].str.contains(search, case=False)
            )
            filtered = filtered[mask]
        if company_filter != "All":
            filtered = filtered[filtered["company"] == company_filter]

        st.dataframe(
            filtered[["title", "company", "sector", "location", "skills_text"]]
            .rename(columns={"skills_text": "extracted_skills"}),
            use_container_width=True, hide_index=True
        )

        section("Most Mentioned Skills in These Title-Selected Offers")
        skill_counts = {}
        for skill_list in df["skills"]:
            if isinstance(skill_list, list):
                for skill in skill_list:
                    if skill:
                        skill_counts[skill] = skill_counts.get(skill, 0) + 1
        if skill_counts:
            skill_df = pd.DataFrame(
                [{"skill": k, "offers": v} for k, v in skill_counts.items()]
            ).sort_values("offers", ascending=False).head(20)
            fig = px.bar(
                skill_df.sort_values("offers"), x="offers", y="skill",
                orientation="h", title="Top Skills in Analyst-Related Offers"
            )
            st.plotly_chart(chart_layout(fig, 550), use_container_width=True)
    else:
        show_empty("No analyst-related titles found. Check the jobTitle property and title filters.")

    st.caption(
        "This is a title-keyword selection, not a complete official classification of "
        "Data Analyst occupations. It may miss relevant roles with other titles and "
        "may include adjacent analytical roles."
    )


# =========================================================
# 13. NEO4J EXPLORER — GRAPH + CAREER CLUSTERS TABS
# =========================================================
elif page == "Neo4j Explorer":
    st.title("🕸️ Neo4j Explorer")
    st.write(
        "Explore the knowledge graph structure and consult the exploratory "
        "career-clustering results."
    )

    graph_tab, clusters_tab = st.tabs(["Graph Explorer", "Career Clusters"])

    with graph_tab:
        st.subheader("Knowledge Graph Overview")
        cols = st.columns(3)
        for col, (label, value) in zip(cols, [
            ("Nodes", TOTAL_NODES),
            ("Relationships", TOTAL_RELATIONSHIPS),
            ("Skills", TOTAL_SKILLS),
        ]):
            with col:
                show_kpi(label, value)

        rels = load_relationship_counts()
        if rels:
            rdf = pd.DataFrame(rels)
            fig = px.bar(
                rdf, x="relationship", y="total", color="relationship",
                title="Relationship Types in Neo4j"
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(chart_layout(fig, 390), use_container_width=True)
            st.dataframe(rdf, use_container_width=True, hide_index=True)

        section("Explore a Skill Subgraph")
        skill_names = [x["skill"] for x in load_top_skills(62)]
        if skill_names:
            chosen = st.selectbox(
                "Choose a skill to visualize", skill_names, key="graph_skill"
            )
            max_edges = st.slider(
                "Maximum job connections", 5, 40, 18, key="graph_limit"
            )
            sample = load_graph_sample(chosen, max_edges)
            if sample:
                nodes = {}
                edges = []
                for row in sample:
                    company = str(row.get("company") or "Unknown company")
                    title = str(row.get("title") or "Untitled job")
                    skill = str(row.get("skill") or chosen)
                    company_id = "C:" + company
                    job_id = "J:" + title + "|" + company
                    skill_id = "S:" + skill
                    nodes[company_id] = ("Company", company)
                    nodes[job_id] = ("Job", title)
                    nodes[skill_id] = ("Skill", skill)
                    edges.extend([(company_id, job_id), (job_id, skill_id)])

                node_ids = list(nodes.keys())
                count = max(len(node_ids), 1)
                positions = {}
                for idx, node_id in enumerate(node_ids):
                    angle = 2 * math.pi * idx / count
                    positions[node_id] = (math.cos(angle), math.sin(angle))

                edge_x, edge_y = [], []
                for source, target in edges:
                    x0, y0 = positions[source]
                    x1, y1 = positions[target]
                    edge_x.extend([x0, x1, None])
                    edge_y.extend([y0, y1, None])

                edge_trace = go.Scatter(
                    x=edge_x, y=edge_y, mode="lines",
                    line=dict(width=1, color="#AAB7C8"),
                    hoverinfo="none"
                )
                node_x, node_y, node_text, node_hover = [], [], [], []
                for node_id in node_ids:
                    x, y = positions[node_id]
                    kind, label = nodes[node_id]
                    node_x.append(x)
                    node_y.append(y)
                    node_text.append(label[:34])
                    node_hover.append(f"{kind}: {label}")

                node_trace = go.Scatter(
                    x=node_x, y=node_y, mode="markers+text",
                    text=node_text, textposition="top center",
                    hovertext=node_hover, hoverinfo="text",
                    marker=dict(
                        size=19,
                        color=[
                            "#168BCE" if nodes[n][0] == "Company"
                            else "#16A6A1" if nodes[n][0] == "Job"
                            else "#F2A541" for n in node_ids
                        ],
                        line=dict(width=1, color="white")
                    )
                )
                fig = go.Figure(data=[edge_trace, node_trace])
                fig.update_layout(
                    title=f"Company–Job–Skill sample around {chosen}",
                    template="plotly_white", height=620,
                    showlegend=False, hovermode="closest",
                    xaxis=dict(visible=False), yaxis=dict(visible=False),
                    margin=dict(l=10, r=10, t=55, b=10)
                )
                st.plotly_chart(fig, use_container_width=True)
                st.caption(
                    "This is a limited visual sample, not the complete graph. "
                    "Repeated titles from different employers are kept as separate job samples."
                )
            else:
                show_empty("No connected jobs found for this skill.")

    with clusters_tab:
        st.subheader("Career Clusters")
        st.write(
            "Exploratory KMeans profiles derived from the V3 job-skill binary matrix."
        )

        cluster_data = [
            {"cluster": "C0 — Administrative & Office", "jobs": 569,
             "profile": "Excel, Microsoft Office, Word, Communication, Accounting"},
            {"cluster": "C1 — Maintenance & Industrial", "jobs": 585,
             "profile": "Maintenance, Communication, Logistics, HSE, Leadership"},
            {"cluster": "C2 — General Communication & Management", "jobs": 804,
             "profile": "Communication, Negotiation, Leadership, Customer Service, French"},
            {"cluster": "C3 — Sales & Customer Relations", "jobs": 575,
             "profile": "Sales, Communication, Negotiation, Customer Service, Leadership"},
            {"cluster": "C4 — Business Operations & Support", "jobs": 707,
             "profile": "Accounting, Logistics, Leadership, HSE, Recruitment, Inventory"},
            {"cluster": "C5 — Multilingual Communication", "jobs": 665,
             "profile": "French, English, Arabic, Communication, Negotiation"},
        ]

        cdf = pd.DataFrame(cluster_data)
        cols = st.columns(3)
        for col, row in zip(cols * 2, cluster_data):
            with col:
                st.markdown(f"""
                <div class="info-card">
                    <div style="font-size:13px;color:#64748B;font-weight:700;">{row['cluster']}</div>
                    <div style="font-size:28px;color:#101C36;font-weight:800;margin:8px 0;">{row['jobs']:,}</div>
                    <div style="font-size:13px;color:#334155;">{row['profile']}</div>
                </div>
                """, unsafe_allow_html=True)

        fig = px.bar(
            cdf, x="cluster", y="jobs",
            title="Exploratory KMeans Cluster Sizes",
            text="jobs", color="jobs", color_continuous_scale="Blues"
        )
        fig.update_layout(coloraxis_showscale=False, xaxis_tickangle=-25)
        st.plotly_chart(chart_layout(fig, 440), use_container_width=True)

        st.warning(
            "These are descriptive interpretations of the six-cluster KMeans solution. "
            "Silhouette score = 0.2526 (modest separation). Cluster assignments are not "
            "stored as Neo4j relationships in the current graph, so this tab presents "
            "the model summary rather than pretending the clusters are live graph labels."
        )
        st.caption(
            "Cluster sizes total 3,905 jobs included in the clustering matrix; jobs "
            "without extracted skills and the five short descriptions excluded from "
            "NLP are not part of this matrix."
        )


# =========================================================
# 14. JOB SIMILARITY
# =========================================================
elif page == "Job Similarity":
    st.title("🔗 Job Similarity")
    st.write(
        "Find offers that share extracted skills with a selected job. "
        "Similarity uses the Jaccard index."
    )

    jobs = load_jobs(1000)
    if jobs:
        options = {
            f"{row.get('title') or 'Untitled'} — {row.get('company') or 'Unknown'} [{row['job_key']}]":
            row["job_key"]
            for row in jobs
        }
        selected_label = st.selectbox("Select a job offer", list(options.keys()))
        selected_key = options[selected_label]
        selected_skills = load_job_skills(selected_key)
        skills = [x["skill"] for x in selected_skills]
        st.write(
            "**Extracted skills:**",
            ", ".join(skills) if skills else "No extracted skills"
        )

        if st.button("Find similar jobs", type="primary"):
            if len(skills) < 2:
                st.warning(
                    "This job has fewer than two extracted skills; "
                    "similarity results may not be informative."
                )
            else:
                similar = load_similarity_candidates(selected_key, 25)
                if similar:
                    sdf = pd.DataFrame(similar)
                    sdf["common_skills"] = sdf["common_skills"].apply(
                        lambda x: ", ".join(x) if isinstance(x, list) else ""
                    )
                    st.dataframe(sdf, use_container_width=True, hide_index=True)
                    if not sdf.empty:
                        fig = px.bar(
                            sdf.head(15).sort_values("jaccard_percent"),
                            x="jaccard_percent", y="similar_title",
                            orientation="h", color="jaccard_percent",
                            title="Top Similar Offers by Jaccard Similarity",
                            labels={
                                "jaccard_percent": "Jaccard similarity (%)",
                                "similar_title": "Job title"
                            }
                        )
                        st.plotly_chart(chart_layout(fig, 520), use_container_width=True)
                else:
                    show_empty(
                        "No similar offers with at least two shared extracted skills were found."
                    )
    else:
        show_empty("Job list unavailable.")

    st.caption(
        "Skill similarity does not compare degrees, experience, seniority, salary, "
        "location preferences or contract preferences. Duplicate or near-duplicate "
        "postings may appear."
    )


# =========================================================
# 15. SMART JOB MATCHING
# =========================================================
elif page == "Smart Job Matching":
    st.title("🎯 Smart Job Matching")
    st.write(
        "Compare a candidate's skill profile with job-offer skills extracted in V3."
    )

    available_skills = [x["skill"] for x in load_top_skills(62)]
    defaults = ["Python", "SQL", "Excel", "French", "Communication"]
    defaults = [x for x in defaults if x in available_skills]
    candidate_skills = st.multiselect(
        "Select your skills",
        options=available_skills,
        default=defaults,
    )
    min_evidence = st.select_slider(
        "Minimum number of extracted skills in a job (evidence filter)",
        options=[1, 2, 3, 4, 5, 6],
        value=4
    )

    if st.button("Calculate job matches", type="primary"):
        if not candidate_skills:
            st.warning("Select at least one skill.")
        else:
            with st.spinner("Comparing your skills with Neo4j job offers..."):
                matches = load_matching_jobs(candidate_skills, min_evidence, 300)

            if matches:
                df = pd.DataFrame(matches)
                c1, c2, c3 = st.columns(3)
                with c1:
                    show_kpi("Offers returned", len(df))
                with c2:
                    show_kpi(
                        "Offers with 60%+ score",
                        int((df["match_score"] >= 60).sum())
                    )
                with c3:
                    show_kpi("Minimum evidence", min_evidence)

                df["matched"] = df["matched"].apply(
                    lambda x: ", ".join(x) if isinstance(x, list) else ""
                )
                df["job_skills"] = df["job_skills"].apply(
                    lambda x: ", ".join(x) if isinstance(x, list) else ""
                )
                display = df.rename(columns={
                    "match_score": "skill_overlap_score",
                    "matched": "matched_skills",
                    "job_skills": "extracted_job_skills",
                    "matched_count": "number_of_matches",
                    "evidence_count": "number_of_extracted_skills",
                })
                st.dataframe(
                    display[[
                        "title", "company", "sector", "location",
                        "skill_overlap_score", "number_of_matches",
                        "number_of_extracted_skills", "matched_skills"
                    ]],
                    use_container_width=True, hide_index=True
                )
                fig = px.histogram(
                    df, x="match_score", nbins=10,
                    title="Distribution of Skill-Overlap Scores",
                    labels={"match_score": "Skill-overlap score (%)"}
                )
                st.plotly_chart(chart_layout(fig, 380), use_container_width=True)
            else:
                show_empty(
                    "No offers matched this profile under the selected evidence filter."
                )

    st.caption(
        "Score = matched extracted skills / all extracted skills in the offer × 100. "
        "The 4-skill evidence threshold is a project heuristic, not a validated hiring "
        "threshold. This score does not assess degree, experience, seniority, salary "
        "or personal preferences."
    )


# =========================================================
# 16. SKILL GAP ANALYZER
# =========================================================
elif page == "Skill Gap Analyzer":
    st.title("📈 Skill Gap Analyzer")
    st.write(
        "Identify additional skills appearing in offers that overlap with a candidate's current profile."
    )

    available_skills = [x["skill"] for x in load_top_skills(62)]
    defaults = ["Python", "SQL", "Excel", "French", "Communication"]
    defaults = [x for x in defaults if x in available_skills]
    profile = st.multiselect(
        "Your current skills", available_skills,
        default=defaults, key="gap_profile"
    )

    if st.button("Analyze skill gaps", type="primary"):
        if not profile:
            st.warning("Select at least one current skill.")
        else:
            rows = load_gap_skills(profile, 30)
            if rows:
                df = pd.DataFrame(rows)
                fig = px.bar(
                    df.sort_values("job_count"),
                    x="job_count", y="skill", orientation="h",
                    title="Additional Skills in Related Job Offers",
                    color="job_count", color_continuous_scale="Teal"
                )
                fig.update_layout(coloraxis_showscale=False)
                st.plotly_chart(chart_layout(fig, 600), use_container_width=True)
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                show_empty(
                    "No additional skills found for this profile with the current evidence filter."
                )

    st.caption(
        "These are skills co-mentioned in offers containing at least one selected "
        "profile skill and at least four extracted skills overall. They are not ranked "
        "by learning priority or proven prerequisites."
    )


# =========================================================
# 17. AI CAREER ASSISTANT — HYBRID RAG
# =========================================================
elif page == "AI Career Assistant":
    st.markdown("""
    <div class="assistant-hero">
        <div class="assistant-badge">SKILLGRAPH AI · INTELLIGENT CAREER SUPPORT</div>
        <h1>AI Career Assistant</h1>
        <p>
            Explore job opportunities, understand skill demand, compare career options
            and receive recommendations powered by the SkillGraph AI Hybrid RAG system.
        </p>
        <div class="assistant-tech">
            <span>NEO4J KNOWLEDGE GRAPH</span>
            <span>SEMANTIC VECTOR SEARCH</span>
            <span>GOOGLE GEMINI API</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Your career conversation")
    st.caption(
        "Ask in English, French or Arabic about job offers, skills, sectors, "
        "companies or career recommendations."
    )

    # Session state for persistent chat history.
    if "rag_messages" not in st.session_state:
        st.session_state.rag_messages = [{
            "role": "assistant",
            "content": (
                "Hello! I'm your SkillGraph AI Career Assistant. "
                "I can help you explore job opportunities, identify relevant skills, "
                "compare offers and discover career paths. What would you like to explore today?"
            ),
            "jobs": []
        }]

    # Suggested prompts
    suggestions = [
        "Find Data Analyst jobs requiring Python and SQL",
        "What opportunities are available for a Business Analyst?",
        "Which skills should I develop for Data Analytics?",
        "Find jobs matching Excel, Python and French",
    ]
    suggestion_cols = st.columns(2)
    for idx, suggestion in enumerate(suggestions):
        with suggestion_cols[idx % 2]:
            if st.button(
                suggestion,
                key=f"rag_suggestion_{idx}",
                use_container_width=True
            ):
                st.session_state.rag_pending_question = suggestion

    st.markdown("---")

    # Display previous messages and retrieved offers.
    for message_index, message in enumerate(st.session_state.rag_messages):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant" and message.get("jobs"):
                with st.expander(
                    f"Retrieved job offers ({len(message['jobs'])})",
                    expanded=False
                ):
                    render_rag_job_cards(message["jobs"], key_prefix=f"rag_history_{message_index}")

    pending_question = st.session_state.pop("rag_pending_question", None)
    typed_question = st.chat_input(
        "Ask about jobs, skills, companies or career opportunities..."
    )
    question = typed_question or pending_question

    if question:
        st.session_state.rag_messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        try:
            with st.chat_message("assistant"):
                with st.spinner(
                    "Hybrid RAG is searching job offers and preparing your answer..."
                ):
                    rag = get_rag_pipeline()

                    # Skill vocabulary comes from the actual Skill nodes in Neo4j.
                    vocabulary_rows = load_top_skills(100)
                    vocabulary = [
                        row["skill"] for row in vocabulary_rows if row.get("skill")
                    ]
                    question_lower = question.lower()
                    requested_skills = [
                        skill for skill in vocabulary
                        if skill.lower() in question_lower
                    ]

                    # Use the existing, previously tested RAG pipeline unchanged.
                    result = rag.ask(
                        question=question,
                        skills=requested_skills,
                        top_k=5
                    )

                    answer = result.get(
                        "answer",
                        "I could not generate an answer for this question."
                    )
                    retrieved_jobs = result.get("jobs") or []

                st.markdown(answer)

                if retrieved_jobs:
                    with st.expander(
                        f"Retrieved job offers ({len(retrieved_jobs)})",
                        expanded=True
                    ):
                        render_rag_job_cards(retrieved_jobs, key_prefix=f"rag_current_{len(st.session_state.rag_messages)}")

            st.session_state.rag_messages.append({
                "role": "assistant",
                "content": answer,
                "jobs": retrieved_jobs
            })

        except Exception as exc:
            error_message = (
                f"I could not connect to the Hybrid RAG pipeline: {exc}\n\n"
                "Please check that Neo4j Aura is reachable and "
                "that the GEMINI_API_KEY is correctly configured."
            )
            with st.chat_message("assistant"):
                st.error(error_message)

            st.session_state.rag_messages.append({
                "role": "assistant",
                "content": error_message,
                "jobs": []
            })

    st.markdown("---")
    clear_col, info_col = st.columns([1, 4])
    with clear_col:
        if st.button("🗑️ Clear conversation", key="clear_rag_chat"):
            st.session_state.rag_messages = [{
                "role": "assistant",
                "content": "Conversation cleared. What would you like to explore?",
                "jobs": []
            }]
            st.rerun()
    with info_col:
        st.caption(
            "Hybrid retrieval combines graph-based and semantic vector search. "
            "AI-generated recommendations should be interpreted alongside the "
            "retrieved offer details; extracted skills are evidence from descriptions, "
            "not necessarily mandatory requirements."
        )


# =========================================================
# 18. FOOTER
# =========================================================
st.markdown("""
<div class="footer">
    <b>SkillGraph AI</b><br>
    Algeria Job Market & Career Intelligence<br>
    Developed by BENAZIBA ZAHIA<br>
    ENSSEA — École Nationale Supérieure de Statistique et d'Économie Appliquée<br>
    Data Partner: Emploitic
</div>
""", unsafe_allow_html=True)


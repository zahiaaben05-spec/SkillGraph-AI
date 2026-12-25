# SkillGraph AI 🇩🇿
### Algeria Job Market & Career Intelligence Platform

**SkillGraph AI** is a data-driven platform designed to explore the Algerian job market, identify in-demand skills, analyze employment trends, and provide intelligent career recommendations using Knowledge Graphs and Hybrid Retrieval-Augmented Generation (RAG).

The project combines **Data Engineering, Natural Language Processing, Graph Databases, Machine Learning, and Generative AI** to transform unstructured job descriptions into structured career intelligence.

---

## 🚀 Live Application

🔗 **Live Dashboard:** `(https://skillgraph-ai-ekhpvbjwe8fjuw8cuutjxy.streamlit.app/)`

---

## 🎯 Project Objectives

- Analyze job market trends in Algeria.
- Identify the most requested technical and professional skills.
- Explore relationships between companies, jobs, skills, sectors, and locations.
- Discover emerging skill patterns and career clusters.
- Recommend relevant job opportunities.
- Identify skill gaps between candidates' profiles and job requirements.
- Build an AI-powered career assistant using Hybrid RAG.

---

## 📊 Dataset Overview

The project dataset was collected from an Algerian online job-offer platform.

| Metric | Value |
|---|---:|
| Unique job offer URLs collected | 4,591 |
| Processed job offers | 4,544 |
| Valid job offers | 4,543 |
| Job description fields analyzed | 4,538 |
| Jobs with at least one extracted skill | 3,905 |
| Unique extracted skills | 62 |
| Job-skill relationships | 12,734 |
| Skill extraction coverage | 86.05% |

**Data note:** The dataset represents the collected job offers within the project's collection scope and period. It should not be interpreted as a statistically representative sample of the entire Algerian labor market.

Raw job-level data is not included in this public repository.

---

## 🛠️ Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy, SciPy |
| Data Visualization | Plotly, Matplotlib, Seaborn |
| Natural Language Processing | Python, Dictionary-based Skill Extraction |
| Machine Learning | Scikit-learn |
| Graph Database | Neo4j Aura |
| Embeddings | Sentence Transformers |
| Generative AI | Qwen 2.5 (1.5B) |
| RAG Architecture | Hybrid Retrieval-Augmented Generation |
| Dashboard | Streamlit |
| Version Control | Git & GitHub |

---

## 🧠 Project Architecture

The project follows a multi-stage data and AI pipeline:

1. **Data Collection:** Collection of job-offer information.
2. **Data Cleaning:** Validation, preprocessing, and standardization.
3. **NLP Processing:** Extraction of skills from job descriptions.
4. **Exploratory Data Analysis:** Statistical analysis and visualization.
5. **Knowledge Graph Construction:** Modeling relationships using Neo4j.
6. **Vector Embeddings:** Generating semantic representations of job descriptions.
7. **Hybrid RAG:** Combining semantic vector retrieval and graph-based retrieval.
8. **Career Intelligence:** Delivering recommendations and insights through an interactive dashboard.

---

## 🕸️ Knowledge Graph

The project uses Neo4j to represent the relationships within the job market.

**Node labels:**
- Company
- Job
- Skill
- Wilaya
- Sector

**Relationship types:**
- `POSTED_JOB`
- `REQUIRES_SKILL`
- `LOCATED_IN`
- `BELONGS_TO`

### Graph Statistics

| Metric | Value |
|---|---:|
| Total Nodes | 6,134 |
| Total Relationships | 26,363 |
| Job Nodes | 4,543 |
| Company Nodes | 991 |
| Skill Nodes | 62 |
| Location Nodes | 529 |
| Sector Nodes | 9 |

*Location values represent raw collected location strings and are not all independently verified as official wilayas.*

---

## 🤖 Hybrid RAG Career Assistant

SkillGraph AI integrates a Hybrid RAG architecture to answer career-related questions using both semantic and graph-based retrieval.

### How it works

1. User submits a career-related question.
2. The vector retrieval component identifies semantically similar job descriptions.
3. The Neo4j graph retrieval component explores relevant skills and job relationships.
4. Reciprocal Rank Fusion (RRF) combines the retrieval results.
5. The retrieved context is passed to the Qwen language model.
6. The assistant generates a contextual response.

**Embedding Model:** `paraphrase-multilingual-MiniLM-L12-v2`

**Embedding Dimensions:** 384

**Language Model:** `Qwen 2.5 (1.5B)`

**Ranking Method:** Reciprocal Rank Fusion (RRF), k = 60.

---

## 📈 Dashboard Features

The Streamlit dashboard provides several analytical modules:

| Module | Description |
|---|---|
| Executive Overview | General overview of the collected job market data |
| Job Market Explorer | Explore job offers and market characteristics |
| Skills Intelligence | Analyze extracted and requested skills |
| Sector Intelligence | Explore sector-level employment patterns |
| Data Analyst Career Hub | Insights related to Data Analyst career opportunities |
| Neo4j Explorer | Explore the knowledge graph and career clusters |
| Job Similarity | Identify semantically similar job offers |
| Smart Job Matching | Match job opportunities with candidate profiles |
| Skill Gap Analyzer | Identify missing skills and learning priorities |
| AI Career Assistant | Ask career-related questions using Hybrid RAG |

---

## 📂 Repository Structure

```text
SkillGraph-AI/
│
├── src/
│   ├── NLP/
│   │   └── extract_skills.py
│   │
│   ├── analysis/
│   │   ├── exploratory_analysis_v3.py
│   │   ├── statistical_analysis_v3.py
│   │   ├── clustering_analysis_v3.py
│   │   ├── job_matching_v3.py
│   │   └── ...
│   │
│   ├── dashboard/
│   │   ├── app_v3.py
│   │   ├── app_v3_chatbot.py
│   │   └── neo4j_client.py
│   │
│   ├── graph/
│   │   ├── prepare_graph_data_v3.py
│   │   ├── validate_graph_data_v3.py
│   │   └── import_relationships_v3.py
│   │
│   ├── processing/
│   │   └── clean_jobs_v3.py
│   │
│   └── rag/
│       ├── embeddings.py
│       ├── vector_search.py
│       ├── hybrid_retrieval.py
│       └── rag_pipeline.py
│
├── requirements.txt
├── .gitignore
├── README.md
└── LICENSE
```

---

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/zahiaaben05-spec/SkillGraph-AI.git
cd SkillGraph-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```powershell
.venv\Scripts\activate
```

**Mac/Linux:**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Neo4j credentials

Create a `.env` file in the project root:

```env
NEO4J_URI=your_neo4j_uri
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_neo4j_password
```

Never commit your `.env` file or expose database credentials.

### 5. Run the dashboard

```bash
streamlit run src/dashboard/app_v3_chatbot.py
```

**Additional requirement:** The AI Career Assistant currently uses a Qwen model through an Ollama endpoint. A compatible accessible model endpoint must be configured for the assistant to work outside the local development environment.

---

## ⚠️ Methodological Limitations

- The dataset covers collected job offers, not the entire Algerian labor market.
- Skill extraction relies on a predefined dictionary and may miss skills expressed through alternative terminology.
- Skill mention frequency does not necessarily measure the actual intensity of employer demand.
- Graph location values are based on collected raw strings.
- Career clusters are exploratory and should not be interpreted as definitive occupational classifications.
- Hybrid retrieval evaluation was conducted on a limited set of five test queries and has not been independently human-validated.
- Vector similarity scores represent semantic similarity, not prediction accuracy.
- The Qwen model is not fine-tuned on the project dataset.

---

## 🔮 Future Improvements

- Expand the dataset with additional job sources.
- Improve multilingual skill extraction for Arabic, French, and English.
- Integrate external labor market indicators.
- Improve recommendation evaluation with human feedback.
- Expand the knowledge graph with education, certifications, and occupations.
- Deploy the language model through a scalable hosted inference service.
- Develop personalized career pathways and learning recommendations.

---

## 👩‍💻 Author

**BENAZIBA ZAHIA**

Master's Student in Statistics, Forecasting and Applied Economics  
ENSSEA — Algeria

**Areas of Interest:**
- Data Science & Analytics
- Big Data
- Natural Language Processing
- Knowledge Graphs
- Machine Learning
- Generative AI

---

## 📄 License

See the [LICENSE](LICENSE) file for licensing information.

---

*SkillGraph AI — Turning Job Market Data into Career Intelligence.*

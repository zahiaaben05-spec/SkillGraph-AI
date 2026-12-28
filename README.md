# SkillGraph AI 🇩🇿
### Algeria Job Market & Career Intelligence Platform

**SkillGraph AI** is an AI-powered platform designed to analyze the Algerian job market, identify in-demand skills, explore relationships between companies and job opportunities, and support data-driven career decisions.

The platform combines **Data Engineering, Exploratory Data Analysis, Natural Language Processing, Machine Learning, Knowledge Graphs, and Generative AI** to transform unstructured job descriptions into structured labor market intelligence.

By integrating **Neo4j Knowledge Graphs** with a **Hybrid Retrieval-Augmented Generation (RAG)** architecture, SkillGraph AI enables users to explore job opportunities, discover skill relationships, identify skill gaps, and interact with an AI-powered Career Assistant.

---

## 🚀 Live Application

**Live Dashboard:**  
https://skillgraph-ai-ekhpvbjwe8fjuw8cuutjxy.streamlit.app/

**GitHub Repository:**  
https://github.com/zahiaaben05-spec/SkillGraph-AI

---

## 🎯 Project Objectives

The main objectives of SkillGraph AI are to:

- Analyze job market characteristics and recruitment patterns in Algeria.
- Identify the most frequently requested professional and technical skills.
- Explore relationships between companies, job offers, skills, sectors, and locations.
- Discover skill combinations and emerging career patterns.
- Analyze job similarities and career clusters.
- Match candidate profiles with relevant job opportunities.
- Identify missing skills and potential learning priorities.
- Develop an AI-powered career assistant using Hybrid RAG.
- Transform job market data into actionable career intelligence.

---

## 📊 Dataset Overview

The project dataset was collected from an Algerian online job-offer platform and processed through a structured data pipeline.

### Dataset Statistics

| Metric | Value |
|---|---:|
| Unique job offer URLs collected | 4,591 |
| Processed job offers | 4,544 |
| Valid job offers | 4,543 |
| Job descriptions analyzed | 4,538 |
| Jobs with at least one extracted skill | 3,905 |
| Unique extracted skills | 62 |
| Job-skill relationships | 12,734 |
| Skill extraction coverage | 86.05% |

**Data considerations:**

- The dataset represents the collected job offers within the project's collection scope and period.
- It should not be interpreted as a statistically representative sample of the entire Algerian labor market.
- Raw job-level data is not included in this public repository.
- Skill extraction results depend on the predefined vocabulary and the quality of job descriptions.

---

## 🛠️ Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Statistical Analysis | SciPy, Scikit-learn |
| Data Visualization | Plotly, Matplotlib, Seaborn |
| Natural Language Processing | Python, Dictionary-based Skill Extraction |
| Machine Learning | Scikit-learn |
| Graph Database | Neo4j Aura |
| Graph Query Language | Cypher |
| Embeddings | Sentence Transformers |
| Vector Retrieval | Neo4j Vector Index |
| Generative AI | Google Gemini API |
| RAG Architecture | Hybrid Retrieval-Augmented Generation |
| Dashboard | Streamlit |
| Version Control | Git & GitHub |

---

## 🏗️ Project Architecture

SkillGraph AI follows a multi-stage data engineering and AI pipeline.

### End-to-End Workflow

1. **Data Collection**  
   Collection of job-offer information from an Algerian employment platform.

2. **Data Cleaning and Preprocessing**  
   Validation, duplicate handling, missing-value processing, and data standardization.

3. **Natural Language Processing**  
   Extraction and structuring of professional and technical skills from job descriptions.

4. **Exploratory Data Analysis**  
   Statistical analysis of job offers, companies, sectors, locations, and requested skills.

5. **Machine Learning and Career Analysis**  
   Job similarity analysis, clustering, and candidate-job matching.

6. **Knowledge Graph Construction**  
   Modeling relationships between companies, jobs, skills, locations, and sectors using Neo4j.

7. **Semantic Embeddings**  
   Generating multilingual vector representations of job descriptions.

8. **Hybrid Retrieval**  
   Combining semantic vector search with graph-based retrieval using Reciprocal Rank Fusion.

9. **Generative AI Integration**  
   Using Google Gemini to generate contextual answers from retrieved job market information.

10. **Interactive Dashboard**  
    Delivering analytical insights and career intelligence through Streamlit.

---

## 🧹 Data Processing & NLP

Job descriptions contain unstructured information, making it difficult to analyze professional requirements directly.

To address this challenge, the project implements a preprocessing and skill extraction pipeline.

### Skill Extraction

A dictionary-based NLP approach is used to identify technical and professional skills from job descriptions.

The extraction process includes:

- Text preprocessing.
- Skill vocabulary matching.
- Skill normalization.
- Extraction of unique skills.
- Construction of job-skill relationships.

### Extraction Results

| Indicator | Result |
|---|---:|
| Job descriptions analyzed | 4,538 |
| Descriptions with extracted skills | 3,905 |
| Unique skills identified | 62 |
| Job-skill relationships | 12,734 |
| Extraction coverage | 86.05% |

The extracted skills provide the foundation for subsequent statistical analysis, graph construction, job matching, and career recommendations.

---

## 📈 Exploratory Data Analysis & Market Intelligence

Exploratory Data Analysis was conducted to understand the structure and characteristics of the collected job offers.

The analysis explores:

- Distribution of job offers across sectors.
- Geographic distribution of recruitment.
- Company recruitment activity.
- Most frequently mentioned skills.
- Relationships between professional skills.
- Job market patterns and career opportunities.

### Analytical Dimensions

| Dimension | Analytical Focus |
|---|---|
| Job Titles | Distribution of advertised positions |
| Companies | Recruitment activity |
| Skills | Frequency and co-occurrence |
| Sectors | Sector-level recruitment patterns |
| Locations | Geographic distribution |
| Contracts | Employment contract characteristics |

The results provide an overview of the collected job offers and help identify patterns that can support career exploration.

**Important:** Skill frequency represents mentions in the collected dataset, not necessarily the actual intensity of labor market demand.

---

## 🕸️ Neo4j Knowledge Graph

A Knowledge Graph was developed using **Neo4j Aura** to represent relationships between different entities in the Algerian job market.

Instead of treating job offers as isolated records, the graph connects companies, jobs, skills, locations, and sectors.

### Graph Data Model

**Node Labels:**

- `Company`
- `Job`
- `Skill`
- `Wilaya`
- `Sector`

**Relationship Types:**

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

### Graph Capabilities

The Knowledge Graph supports queries such as:

- Which companies recruit for jobs requiring Python?
- Which skills are frequently associated with SQL?
- Which sectors request specific technical skills?
- What skills are required by analytical positions?
- Which companies publish similar job opportunities?
- What skills are missing from a candidate profile?

**Location note:** Location nodes represent raw collected location strings. They have not all been independently verified as official Algerian wilayas.

---

## 💼 Data Analyst Career Intelligence

One of the project's analytical focuses is exploring opportunities and skill requirements related to Data Analyst and other analytical positions.

The Neo4j graph enables targeted exploration of job offers based on job titles and associated skills.

### Selected Skill Indicators

The graph analysis identified the following counts in the selected analytical job sample:

| Skill | Number of Offers |
|---|---:|
| Data Analysis | 67 |
| SQL | 48 |
| Power BI | 45 |
| Python | 42 |

These figures refer to the selected analytical job sample and should not be interpreted as counts across all collected job offers.

### Skill Combinations

The graph analysis also explores combinations of technical skills.

Examples include:

| Skill Combination | Number of Offers |
|---|---:|
| Python + SQL | 11 |
| Power BI + Data Analysis | 10 |
| Power BI + SQL | 5 |
| All Four Selected Skills | 3 |

These combinations help identify recurring skill profiles in the selected analytical job sample.

### Skill Gap Analysis

A candidate profile can be compared with job requirements to identify missing skills.

For example, an illustrative profile containing:

- Python
- SQL
- Excel
- French
- Communication

can be compared with job offers requiring Python and SQL to identify additional skills frequently associated with those opportunities.

The resulting skill gaps can support learning prioritization and career development.

---

## 🤖 Embeddings & Hybrid RAG

SkillGraph AI integrates semantic search and graph-based retrieval to improve job discovery and career-related question answering.

### 1. Semantic Embeddings

Job descriptions are transformed into numerical vector representations using:

`paraphrase-multilingual-MiniLM-L12-v2`

| Parameter | Value |
|---|---|
| Embedding Model | paraphrase-multilingual-MiniLM-L12-v2 |
| Embedding Dimensions | 384 |
| Number of Job Embeddings | 4,543 |
| Vector Storage | Neo4j |
| Vector Index | `job_embedding_index` |

These embeddings allow the system to identify semantically similar job descriptions, even when they do not contain exactly the same keywords.

### 2. Hybrid Retrieval Architecture

The retrieval pipeline combines two complementary approaches:

**Vector Retrieval**

Identifies job descriptions that are semantically similar to the user's query.

**Graph Retrieval**

Uses Neo4j and Cypher queries to retrieve job opportunities connected to requested skills.

**Reciprocal Rank Fusion (RRF)**

Combines the rankings from both retrieval components.

The RRF method uses:

`RRF Score = Σ 1 / (k + rank)`

Where:

- `rank` represents the position of a result in a retrieval list.
- `k = 60` is the ranking constant.

The hybrid retrieval approach combines semantic relevance with structured graph relationships.

**Implementation note:** Graph retrieval currently matches jobs associated with any of the requested skills, rather than requiring every requested skill to be present.

---

## 🧠 AI Career Assistant

The platform integrates a generative AI assistant powered by the **Google Gemini API**.

The assistant uses retrieved job information as context to generate career-related responses.

### How It Works

1. The user submits a career-related question.
2. The system identifies relevant skills from the query.
3. Vector retrieval searches for semantically similar job descriptions.
4. Graph retrieval explores job-skill relationships in Neo4j.
5. Reciprocal Rank Fusion combines the retrieval results.
6. The retrieved job information is passed to the Gemini model.
7. Gemini generates a contextual response based on the retrieved information.

### AI Configuration

| Component | Configuration |
|---|---|
| Language Model | Gemini 3.5 Flash Lite |
| Provider | Google Gemini API |
| Retrieval Architecture | Hybrid RAG |
| Vector Database | Neo4j |
| Ranking Method | Reciprocal Rank Fusion |
| RRF Constant | 60 |

### Example Questions

- Find Data Analyst jobs requiring Python and SQL in Algeria.
- Which companies are looking for candidates with Power BI skills?
- What additional skills are associated with SQL-related jobs?
- Find job opportunities related to Data Analysis.
- Which skills should I develop for a Data Analyst career?

The assistant is designed to ground its answers in retrieved project data rather than inventing job opportunities or company information.

---

## 📊 Hybrid Retrieval Evaluation

A preliminary retrieval evaluation was conducted using five test queries.

| Metric | Vector Retrieval | Hybrid Retrieval |
|---|---:|---:|
| Precision@5 | 0.44 | 0.92 |

The preliminary results suggest that combining semantic and graph-based retrieval improved the relevance of the retrieved results for the selected test queries.

**Evaluation limitations:**

- The evaluation covers only five test queries.
- Relevance judgments were based on a preliminary heuristic approach.
- Results have not been independently validated through a larger human evaluation.
- These results should be interpreted as preliminary evidence, not a general performance guarantee.

---

## 📈 Career Clustering

The project also explores job clusters to identify groups of related professional opportunities.

An exploratory clustering analysis was conducted with six clusters.

| Parameter | Result |
|---|---:|
| Number of Clusters (K) | 6 |
| Silhouette Score | 0.2526 |

The clustering results provide an exploratory view of similarities between job opportunities.

The clusters should not be interpreted as definitive occupational classifications.

---

## 🖥️ Dashboard Features

The interactive Streamlit dashboard provides access to different analytical and AI-powered modules.

| Module | Description |
|---|---|
| Executive Overview | General overview of the collected job market data |
| Job Market Explorer | Explore job offers and their characteristics |
| Skills Intelligence | Analyze extracted and requested skills |
| Sector Intelligence | Explore sector-level recruitment patterns |
| Data Analyst Career Hub | Explore opportunities and skill requirements for analytical careers |
| Neo4j Explorer | Explore graph entities and relationships |
| Job Similarity | Identify similar job opportunities |
| Smart Job Matching | Compare job opportunities with candidate profiles |
| Skill Gap Analyzer | Identify missing skills and learning priorities |
| AI Career Assistant | Ask career-related questions using Hybrid RAG and Gemini |

---

## 📂 Repository Structure

The repository contains the main application, data processing modules, graph components, and RAG implementation.

```text
SkillGraph-AI/
│
├── src/
│   │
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

### 1. Clone the Repository

```bash
git clone https://github.com/zahiaaben05-spec/SkillGraph-AI.git
cd SkillGraph-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment:

**Windows:**

```powershell
.venv\Scripts\activate
```

**Mac/Linux:**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
NEO4J_URI=your_neo4j_uri
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_neo4j_password

GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder values with your own credentials.

**Security warning:** Never commit your `.env` file, API keys, or database credentials to GitHub.

### 5. Run the Dashboard

```bash
streamlit run src/dashboard/app_v3_chatbot.py
```

The application will be available locally through the Streamlit URL displayed in your terminal.

### Cloud Deployment Configuration

For Streamlit Cloud deployment, configure the required credentials in the application's Secrets settings.

Example:

```toml
NEO4J_URI = "your_neo4j_uri"
NEO4J_USERNAME = "neo4j"
NEO4J_PASSWORD = "your_neo4j_password"

GEMINI_API_KEY = "your_gemini_api_key"
```

Do not publish real credentials in the repository.

---

## ⚠️ Methodological Limitations

Several limitations should be considered when interpreting the project's results:

- The dataset covers collected job offers and does not represent the entire Algerian labor market.
- Skill extraction relies on a predefined dictionary and may miss skills expressed through alternative terminology.
- Skill mention frequency does not necessarily measure the actual intensity of employer demand.
- The collected location strings have not all been independently verified as official wilayas.
- Career clusters are exploratory and should not be considered definitive occupational classifications.
- Hybrid retrieval evaluation was conducted on only five test queries.
- The retrieval evaluation has not been independently human-validated.
- Vector similarity scores represent semantic similarity, not prediction accuracy.
- Graph retrieval currently uses an OR-based skill matching strategy.
- The Gemini model is not fine-tuned on the project dataset.
- AI responses depend on the quality and relevance of the retrieved context.

---
## 📄 Project Report

The complete technical and methodological report of SkillGraph AI V3 is available below:

📘 [Download the Full Project Report (PDF)](rapport/Rapport_Final_SkillGraph_AI_V3.pdf)
---
## 🔮 Future Improvements

- Expand the dataset with additional job sources.
- Improve multilingual skill extraction for Arabic, French, and English.
- Integrate external labor market indicators.
- Improve recommendation evaluation with human feedback.
- Expand the knowledge graph with education, certifications, and occupations.
- Deploy the language model through a scalable hosted inference service.
- Develop personalized career pathways and learning recommendations.

## 📸 Application Screenshots

### Dashboard Overview
![Dashboard](assets/dashboard_overview.png)

### Skills Intelligence
![Skills Intelligence](assets/skills_intelligence.png)

### Neo4j Knowledge Graph
![Neo4j Graph](assets/neo4j_graph.png)

### AI Career Assistant
![AI Career Assistant](assets/ai_career_assistant.png)
---

## 👩‍💻 Author

**BENAZIBA ZAHIA**

Master's Student in Statistics, Forecasting and Applied Economics  
ENSSEA — Algeria

**Areas of Interest:**

- Data Science & Analytics
- Big Data Engineering
- Statistical Analysis
- Natural Language Processing
- Knowledge Graphs
- Machine Learning
- Generative AI
- Predictive Analytics

---

## 📄 License

See the [LICENSE](LICENSE) file for licensing information.

---

*SkillGraph AI — Turning Job Market Data into Career Intelligence.* 🇩🇿

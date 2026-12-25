import pandas as pd
import re
import unicodedata
from pathlib import Path


# ============================================================
# 1. FILE PATHS - V3
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "data" / "processed" / "jobs_valid_v3.csv"

OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_SKILLS = OUTPUT_DIR / "job_skills_v3.csv"
OUTPUT_FREQUENCY = OUTPUT_DIR / "skills_frequency_v3.csv"


# ============================================================
# 2. SKILLS DICTIONARY
# ============================================================

SKILLS_DICTIONARY = {

    # DATA & ANALYTICS
    "Python": {
        "category": "Programming",
        "aliases": ["python"]
    },
    "R": {
        "category": "Programming",
        "aliases": ["r language", "r programming"]
    },
    "SQL": {
        "category": "Database",
        "aliases": ["sql"]
    },
    "Excel": {
        "category": "Data Analysis",
        "aliases": ["excel", "microsoft excel"]
    },
    "Power BI": {
        "category": "Data Visualization",
        "aliases": ["power bi", "powerbi"]
    },
    "Tableau": {
        "category": "Data Visualization",
        "aliases": ["tableau"]
    },
    "SPSS": {
        "category": "Statistics",
        "aliases": ["spss"]
    },
    "Statistics": {
        "category": "Statistics",
        "aliases": ["statistics", "statistiques"]
    },
    "Data Analysis": {
        "category": "Data Analysis",
        "aliases": [
            "data analysis",
            "analyse de données",
            "analyse des données"
        ]
    },
    "Machine Learning": {
        "category": "Artificial Intelligence",
        "aliases": [
            "machine learning",
            "apprentissage automatique"
        ]
    },
    "Artificial Intelligence": {
        "category": "Artificial Intelligence",
        "aliases": [
            "artificial intelligence",
            "intelligence artificielle"
        ]
    },

    # PROGRAMMING & IT
    "Java": {
        "category": "Programming",
        "aliases": ["java"]
    },
    "JavaScript": {
        "category": "Programming",
        "aliases": ["javascript"]
    },
    "PHP": {
        "category": "Programming",
        "aliases": ["php"]
    },
    "HTML": {
        "category": "Web Development",
        "aliases": ["html"]
    },
    "CSS": {
        "category": "Web Development",
        "aliases": ["css"]
    },
    "WordPress": {
        "category": "Web Development",
        "aliases": ["wordpress"]
    },
    "Cybersecurity": {
        "category": "IT",
        "aliases": ["cybersecurity", "cybersécurité"]
    },
    "Networking": {
        "category": "IT",
        "aliases": ["networking", "réseaux informatiques"]
    },

    # MARKETING & COMMUNICATION
    "Digital Marketing": {
        "category": "Marketing",
        "aliases": ["digital marketing", "marketing digital"]
    },
    "Social Media Management": {
        "category": "Marketing",
        "aliases": [
            "social media management",
            "gestion des réseaux sociaux",
            "animer les réseaux sociaux"
        ]
    },
    "SEO": {
        "category": "Marketing",
        "aliases": ["seo", "référencement naturel"]
    },
    "SEM": {
        "category": "Marketing",
        "aliases": ["sem"]
    },
    "Content Creation": {
        "category": "Marketing",
        "aliases": [
            "content creation",
            "création de contenu",
            "concevoir et publier du contenu"
        ]
    },
    "Community Management": {
        "category": "Marketing",
        "aliases": [
            "community management",
            "community manager"
        ]
    },
    "Google Ads": {
        "category": "Marketing",
        "aliases": ["google ads", "adwords"]
    },
    "Meta Ads": {
        "category": "Marketing",
        "aliases": ["meta ads", "facebook ads"]
    },
    "Market Research": {
        "category": "Marketing",
        "aliases": [
            "market research",
            "étude de marché",
            "études de marché"
        ]
    },

    # DESIGN & CREATIVE TOOLS
    "Canva": {
        "category": "Design",
        "aliases": ["canva"]
    },
    "Photoshop": {
        "category": "Design",
        "aliases": ["photoshop", "adobe photoshop"]
    },
    "Illustrator": {
        "category": "Design",
        "aliases": ["illustrator", "adobe illustrator"]
    },
    "CapCut": {
        "category": "Design",
        "aliases": ["capcut", "cap cut"]
    },
    "Video Editing": {
        "category": "Design",
        "aliases": [
            "video editing",
            "montage vidéo",
            "montage video"
        ]
    },

    # MANAGEMENT & BUSINESS
    "Project Management": {
        "category": "Management",
        "aliases": [
            "project management",
            "gestion de projet"
        ]
    },
    "Team Management": {
        "category": "Management",
        "aliases": [
            "team management",
            "management d'équipe",
            "gestion d'équipe"
        ]
    },
    "Leadership": {
        "category": "Management",
        "aliases": ["leadership"]
    },
    "Communication": {
        "category": "Soft Skills",
        "aliases": ["communication"]
    },
    "Negotiation": {
        "category": "Business",
        "aliases": ["negotiation", "négociation"]
    },
    "Sales": {
        "category": "Commercial",
        "aliases": ["sales", "vente", "commercialisation"]
    },
    "Customer Service": {
        "category": "Commercial",
        "aliases": [
            "customer service",
            "service client",
            "relation client"
        ]
    },

    # FINANCE & ACCOUNTING
    "Accounting": {
        "category": "Finance",
        "aliases": ["accounting", "comptabilité"]
    },
    "Financial Analysis": {
        "category": "Finance",
        "aliases": [
            "financial analysis",
            "analyse financière"
        ]
    },
    "Budget Management": {
        "category": "Finance",
        "aliases": [
            "budget management",
            "gestion budgétaire",
            "gestion du budget"
        ]
    },
    "Financial Reporting": {
        "category": "Finance",
        "aliases": [
            "financial reporting",
            "reporting financier"
        ]
    },

    # HUMAN RESOURCES
    "Recruitment": {
        "category": "Human Resources",
        "aliases": ["recruitment", "recrutement"]
    },
    "Human Resources Management": {
        "category": "Human Resources",
        "aliases": [
            "human resources management",
            "gestion des ressources humaines"
        ]
    },

    # LOGISTICS & INDUSTRY
    "Supply Chain Management": {
        "category": "Logistics",
        "aliases": [
            "supply chain management",
            "gestion de la chaîne logistique"
        ]
    },
    "Inventory Management": {
        "category": "Logistics",
        "aliases": [
            "inventory management",
            "gestion des stocks"
        ]
    },
    "Logistics": {
        "category": "Logistics",
        "aliases": ["logistics", "logistique"]
    },
    "Quality Management": {
        "category": "Quality",
        "aliases": [
            "quality management",
            "management de la qualité",
            "gestion de la qualité"
        ]
    },
    "HSE": {
        "category": "Health & Safety",
        "aliases": [
            "hse",
            "hygiène sécurité environnement",
            "hygiène et sécurité"
        ]
    },
    "Maintenance": {
        "category": "Industrial",
        "aliases": ["maintenance"]
    },
    "Production Management": {
        "category": "Industrial",
        "aliases": [
            "production management",
            "gestion de production"
        ]
    },

    # QUALITY & FOOD SAFETY
    "HACCP": {
        "category": "Quality & Food Safety",
        "aliases": ["haccp"]
    },
    "Food Safety": {
        "category": "Quality & Food Safety",
        "aliases": [
            "food safety",
            "food hygiene",
            "sécurité sanitaire des aliments"
        ]
    },
    "Auditing": {
        "category": "Quality Management",
        "aliases": [
            "audit",
            "auditing",
            "techniques d'audit",
            "méthodologies d'audit"
        ]
    },
    "Regulatory Compliance": {
        "category": "Compliance",
        "aliases": [
            "regulatory compliance",
            "conformité réglementaire"
        ]
    },

    # OFFICE TOOLS
    "Microsoft Office": {
        "category": "Digital Skills",
        "aliases": [
            "microsoft office",
            "pack office",
            "outils bureautiques"
        ]
    },
    "Word": {
        "category": "Digital Skills",
        "aliases": ["microsoft word", "word"]
    },
    "PowerPoint": {
        "category": "Digital Skills",
        "aliases": ["microsoft powerpoint", "powerpoint"]
    },

    # LANGUAGES
    "French": {
        "category": "Languages",
        "aliases": ["français", "french"]
    },
    "English": {
        "category": "Languages",
        "aliases": ["anglais", "english"]
    },
    "Arabic": {
        "category": "Languages",
        "aliases": ["arabe", "arabic"]
    }
}


# ============================================================
# 3. TEXT NORMALIZATION
# ============================================================

def normalize_text(text):

    if pd.isna(text):
        return ""

    text = str(text).lower()

    text = unicodedata.normalize("NFKC", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ============================================================
# 4. SKILL EXTRACTION
# ============================================================

def extract_skills(description):

    text = normalize_text(description)

    found_skills = []

    for skill, information in SKILLS_DICTIONARY.items():

        aliases = information["aliases"]

        for alias in aliases:

            alias = normalize_text(alias)

            pattern = (
                r"(?<!\w)"
                + re.escape(alias)
                + r"(?!\w)"
            )

            if re.search(pattern, text):

                found_skills.append({
                    "skill": skill,
                    "category": information["category"]
                })

                break

    return found_skills


# ============================================================
# 5. LOAD DATA - V3
# ============================================================

print("=" * 60)
print("SKILLGRAPH AI - NLP SKILLS EXTRACTION V3")
print("=" * 60)

df = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")

print("\nTotal valid jobs:", len(df))

# Calculate description length
df["description_length"] = (
    df["raw_description"].fillna("").astype(str).str.len()
)

# Identify short descriptions
short_jobs = df[df["description_length"] < 100].copy()

# Select descriptions suitable for NLP
analysis_df = df[df["description_length"] >= 100].copy()

print("Jobs excluded from NLP:", len(short_jobs))
print("Jobs selected for NLP:", len(analysis_df))


# ============================================================
# 6. EXTRACT SKILLS FROM EACH JOB
# ============================================================

records = []

jobs_with_skills = 0

for _, row in analysis_df.iterrows():

    skills = extract_skills(row["raw_description"])

    if skills:
        jobs_with_skills += 1

    for skill_info in skills:

        records.append({
            "job_id": row["job_id"],
            "job_title": row["job_title"],
            "company": row["company"],
            "skill": skill_info["skill"],
            "category": skill_info["category"]
        })


# ============================================================
# 7. CREATE SKILLS DATAFRAME
# ============================================================

skills_df = pd.DataFrame(
    records,
    columns=[
        "job_id",
        "job_title",
        "company",
        "skill",
        "category"
    ]
)

if not skills_df.empty:

    skills_df = skills_df.drop_duplicates(
        subset=["job_id", "skill"]
    )


# ============================================================
# 8. SKILLS FREQUENCY
# ============================================================

if not skills_df.empty:

    frequency_df = (

        skills_df.groupby(["skill", "category"])

        .agg(
            frequency=("job_id", "nunique")
        )

        .reset_index()

        .sort_values(
            by="frequency",
            ascending=False
        )

    )

else:

    frequency_df = pd.DataFrame(
        columns=["skill", "category", "frequency"]
    )


# ============================================================
# 9. SAVE RESULTS
# ============================================================

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

skills_df.to_csv(
    OUTPUT_SKILLS,
    index=False,
    encoding="utf-8-sig"
)

frequency_df.to_csv(
    OUTPUT_FREQUENCY,
    index=False,
    encoding="utf-8-sig"
)


# ============================================================
# 10. FINAL REPORT
# ============================================================

print("\n" + "=" * 60)
print("V3 SKILLS EXTRACTION COMPLETED!")
print("=" * 60)

print("\nDATASET SUMMARY")

print("Total valid jobs:", len(df))
print("Jobs excluded from NLP:", len(short_jobs))
print("Jobs analyzed:", len(analysis_df))

print("\nSKILLS EXTRACTION RESULTS")

print("Jobs with extracted skills:", jobs_with_skills)

print(
    "Jobs without extracted skills:",
    len(analysis_df) - jobs_with_skills
)

coverage = (
    jobs_with_skills / len(analysis_df) * 100
    if len(analysis_df) > 0 else 0
)

print(f"Skill coverage: {coverage:.2f}%")

print("Total Job-Skill relationships:", len(skills_df))

print(
    "Unique skills:",
    skills_df["skill"].nunique() if not skills_df.empty else 0
)

print("\nTOP 20 SKILLS")

print(frequency_df.head(20).to_string(index=False))

print("\nSAVED FILES")

print(OUTPUT_SKILLS)
print(OUTPUT_FREQUENCY)

print("\nV3 NLP EXTRACTION SUCCESSFUL!")

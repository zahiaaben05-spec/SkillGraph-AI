from pathlib import Path
import csv
from getpass import getpass
from neo4j import GraphDatabase

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data" / "processed" / "graph_v3"

# Fichier, source, colonne source, propriété source,
# cible, colonne cible, propriété cible, relation
SPECS = [
    ("relationships_company_job_v3.csv",
     "Company", "company_id", "companyId",
     "Job", "job_id", "jobIdGraph", "POSTED_JOB"),

    ("relationships_job_skill_v3.csv",
     "Job", "job_id", "jobIdGraph",
     "Skill", "skill_id", "skillId", "REQUIRES_SKILL"),

    ("relationships_job_wilaya_v3.csv",
     "Job", "job_id", "jobIdGraph",
     "Wilaya", "wilaya_id", "wilayaId", "LOCATED_IN"),

    ("relationships_job_sector_v3.csv",
     "Job", "job_id", "jobIdGraph",
     "Sector", "sector_id", "sectorId", "BELONGS_TO"),
]


def main():
    uri = input("Aura URI: ").strip()
    user = input("Username [neo4j]: ").strip() or "neo4j"
    password = getpass("Password: ")

    with GraphDatabase.driver(uri, auth=(user, password)) as driver:
        driver.verify_connectivity()

        with driver.session() as session:
            # Vérifier les propriétés et tous les IDs avant d'écrire.
            imports = []

            for filename, src, scol, skey, dst, dcol, dkey, rel in SPECS:
                with (DATA / filename).open(
                    encoding="utf-8-sig", newline=""
                ) as f:
                    rows = list(csv.DictReader(f))

                if not rows or not {scol, dcol}.issubset(rows[0]):
                    raise ValueError(f"Colonnes manquantes : {filename}")

                for label, key, column in [
                    (src, skey, scol), (dst, dkey, dcol)
                ]:
                    query = (
                        f"MATCH (n:{label}) "
                        f"RETURN n.{key} AS id"
                    )
                    ids = [record["id"] for record in session.run(query)]
                    if None in ids or len(ids) != len(set(ids)):
                        raise ValueError(
                            f"Propriété absente ou IDs en double : {label}.{key}"
                        )

                    known = set(ids)
                    missing = {
                        row[column].strip()
                        for row in rows
                        if not row[column] or row[column].strip() not in known
                    }
                    if missing:
                        raise ValueError(
                            f"{filename} : {len(missing)} IDs non trouvés "
                            f"pour {label}.{key}. Vérifier le mapping."
                        )

                pairs = [
                    {"a": row[scol].strip(), "b": row[dcol].strip()}
                    for row in rows
                ]
                imports.append((src, skey, dst, dkey, rel, pairs))

            for src, skey, dst, dkey, rel, pairs in imports:
                query = f"""
                UNWIND $rows AS row
                MATCH (a:{src} {{{skey}: row.a}})
                MATCH (b:{dst} {{{dkey}: row.b}})
                MERGE (a)-[:{rel}]->(b)
                """
                for i in range(0, len(pairs), 500):
                    session.run(query, rows=pairs[i:i + 500]).consume()

                count = session.run(
                    f"MATCH (:{src})-[r:{rel}]->(:{dst}) "
                    "RETURN count(r) AS total"
                ).single()["total"]
                print(f"{rel}: {count}")

    print("Import terminé.")


if __name__ == "__main__":
    main()
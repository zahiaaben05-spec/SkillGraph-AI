import requests
from bs4 import BeautifulSoup
import json

urls = [
    "https://emploitic.com/offres-d-emploi/distribution-commerce/responsable-mgx-d5yxb",
    "https://emploitic.com/offres-d-emploi/industries/agent-de-depot-31te8",
    "https://emploitic.com/offres-d-emploi/informatique-telecom-internet/marketplace-operations-manager-wrhmo",
    "https://emploitic.com/offres-d-emploi/informatique-telecom-internet/sales-manager-qwe3u",
    "https://emploitic.com/offres-d-emploi/services/agent-de-securite-f90wd",
    "https://emploitic.com/offres-d-emploi/energie-mines-matiere-premiere/assitante-pdg-chargee-de-la-coordination-et-des-relations-exterieures-2sazp",
    "https://emploitic.com/offres-d-emploi/services/caissier-caissiere-92097"
]

for url in urls:

    print("\n" + "=" * 60)

    response = requests.get(url, timeout=30)
    soup = BeautifulSoup(response.text, "html.parser")

    print("URL:", url)

    found = False

    for script in soup.find_all(
        "script",
        type="application/ld+json"
    ):

        try:
            data = json.loads(
                script.string or script.get_text()
            )

            if isinstance(data, list):
                items = data
            else:
                items = [data]

            for item in items:

                if item.get("@type") == "JobPosting":

                    found = True

                    print("TITLE:", item.get("title"))

                    organization = item.get(
                        "hiringOrganization"
                    )

                    if isinstance(organization, dict):
                        print(
                            "COMPANY:",
                            organization.get("name")
                        )
                    else:
                        print("COMPANY: Not found")

                    print(
                        "LOCATION:",
                        item.get("jobLocation")
                    )

        except Exception:
            continue

    if not found:
        print("NO JOBPOSTING JSON-LD FOUND")

from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]

FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "graph_v3"
    / "nodes_wilayas_v3.csv"
)

locations = pd.read_csv(FILE, dtype=str).fillna("")

duplicates = locations[
    locations.duplicated(
        subset=["wilaya_id"],
        keep=False
    )
].sort_values("wilaya_id")

print("=" * 60)
print("DUPLICATE LOCATION IDS - INVESTIGATION")
print("=" * 60)

if duplicates.empty:
    print("No duplicate locations found.")

else:
    print("\nDuplicate records:")
    print(duplicates.to_string(index=False))

    print("\nNumber of duplicate records:", len(duplicates))

    print("\nUnique location names:")
    print(duplicates["wilaya"].unique().tolist())

print("\nInvestigation completed.")
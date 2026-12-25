import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from pathlib import Path

# =====================================
# 1. LOAD DATA
# =====================================

BASE_DIR = Path(__file__).resolve().parents[2]

jobs = pd.read_csv(
    BASE_DIR / "data/processed/jobs_cleaned.csv"
)

output_dir = BASE_DIR / "reports/figures"
output_dir.mkdir(parents=True, exist_ok=True)

results_dir = BASE_DIR / "data/processed"
results_dir.mkdir(parents=True, exist_ok=True)

print("=" * 55)
print("SKILLGRAPH AI - TIME SERIES ANALYSIS")
print("=" * 55)


# =====================================
# 2. PREPARE DATES
# =====================================

jobs["date_posted"] = pd.to_datetime(
    jobs["date_posted"],
    errors="coerce",
    utc=True
)

data = jobs.dropna(subset=["date_posted"]).copy()

data["date"] = data["date_posted"].dt.date
data["month"] = data["date_posted"].dt.to_period("M").astype(str)
data["day_of_week"] = data["date_posted"].dt.day_name()

print("\n1. DATE COVERAGE")
print("Total jobs:", len(jobs))
print("Valid publication dates:", len(data))
print("Missing/invalid dates:", jobs["date_posted"].isna().sum())


# =====================================
# 3. DAILY JOB PUBLICATIONS
# =====================================

print("\n2. DAILY PUBLICATIONS")

daily = (
    data.groupby("date")
    .size()
    .reset_index(name="job_count")
)

daily["date"] = pd.to_datetime(daily["date"])

daily = daily.sort_values("date")

print(daily.to_string(index=False))

daily.to_csv(
    results_dir / "daily_job_publications.csv",
    index=False
)


# =====================================
# 4. MONTHLY JOB PUBLICATIONS
# =====================================

print("\n3. MONTHLY PUBLICATIONS")

monthly = (
    data.groupby("month")
    .size()
    .reset_index(name="job_count")
    .sort_values("month")
)

print(monthly.to_string(index=False))

monthly.to_csv(
    results_dir / "monthly_job_publications.csv",
    index=False
)


# =====================================
# 5. MONTHLY TREND CHART
# =====================================

plt.figure(figsize=(12, 6))

plt.plot(
    monthly["month"],
    monthly["job_count"],
    marker="o"
)

plt.title("Monthly Job Publications")
plt.xlabel("Month")
plt.ylabel("Number of Job Offers")

plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    output_dir / "monthly_job_trend.png",
    dpi=300
)

plt.close()


# =====================================
# 6. PUBLICATIONS BY DAY OF WEEK
# =====================================

print("\n4. PUBLICATIONS BY DAY OF WEEK")

weekday_order = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

weekday_counts = (
    data["day_of_week"]
    .value_counts()
    .reindex(weekday_order, fill_value=0)
    .reset_index()
)

weekday_counts.columns = [
    "day_of_week",
    "job_count"
]

print(weekday_counts.to_string(index=False))

weekday_counts.to_csv(
    results_dir / "jobs_by_weekday.csv",
    index=False
)

plt.figure(figsize=(10, 6))

plt.bar(
    weekday_counts["day_of_week"],
    weekday_counts["job_count"]
)

plt.title("Job Publications by Day of Week")
plt.xlabel("Day")
plt.ylabel("Number of Job Offers")

plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(
    output_dir / "jobs_by_weekday.png",
    dpi=300
)

plt.close()


# =====================================
# 7. PUBLICATION DATE RANGE
# =====================================

print("\n5. PUBLICATION PERIOD")

if len(data) > 0:
    print("First publication:", data["date_posted"].min())
    print("Last publication:", data["date_posted"].max())


# =====================================
# 8. SAVE CLEANED TIME SERIES DATA
# =====================================

data.to_csv(
    results_dir / "jobs_time_series.csv",
    index=False
)

print("\nTIME SERIES ANALYSIS COMPLETED!")
print("Results saved successfully.")

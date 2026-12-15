import requests
import pandas as pd
import os
from getpass import getpass

# Create Census folder
os.makedirs("Data/Census", exist_ok=True)

api_key = getpass("Enter your Census API key: ").strip()

# Census variables
variables = [
    "NAME",
    "B01001_001E",
    "B01001_003E",
    "B01001_004E",
    "B01001_005E",
    "B01001_006E",
    "B01001_027E",
    "B01001_028E",
    "B01001_029E",
    "B01001_030E",
    "B19013_001E"
]

records = []
review = []

# Collect Census data by year
for year in range(2005, 2026):

    # Skip unavailable 2020 data
    if year == 2020:
        review.append([year, 0, "Not available"])
        continue

    url = f"https://api.census.gov/data/{year}/acs/acs1"

    params = {
        "get": ",".join(variables),
        "for": "state:*",
        "key": api_key
    }

    try:
        response = requests.get(
            url, params=params, timeout=60
        )

        response.raise_for_status()

        data = response.json()
        df = pd.DataFrame(data[1:], columns=data[0])

        # Remove Puerto Rico
        df = df[df["state"] != "72"]

        count = 0

        for index, row in df.iterrows():

            male = (
                int(row["B01001_003E"])
                + int(row["B01001_004E"])
                + int(row["B01001_005E"])
                + int(row["B01001_006E"])
            )

            female = (
                int(row["B01001_027E"])
                + int(row["B01001_028E"])
                + int(row["B01001_029E"])
                + int(row["B01001_030E"])
            )

            population = int(row["B01001_001E"])
            income = int(row["B19013_001E"])

            # Check for invalid values
            if min(population, male, female, income) < 0:
                continue

            if male + female > population:
                continue

            records.append({
                "Year": year,
                "State": row["NAME"],
                "State_FIPS": row["state"],
                "Total_Population": population,
                "Male_Youth_Population": male,
                "Female_Youth_Population": female,
                "Youth_Population": male + female,
                "Median_Household_Income": income
            })

            count += 1

        review.append([year, count, "Collected"])
        print(year, "- Records collected:", count)

    except Exception as error:

        review.append([year, 0, "Failed"])
        print(year, "- Collection failed:",
              type(error).__name__)

# Create Census dataset
df = pd.DataFrame(records)

if not df.empty:

    df.to_csv(
        "Data/Census/census_state_data.csv",
        index=False
    )

    print("\nDATA QUALITY CHECK")
    print("Total observations:", len(df))
    print("Total years:", df["Year"].nunique())
    print("Total states:", df["State"].nunique())
    print("Missing values:", df.isnull().sum().sum())
    print("Duplicates:",
          df.duplicated(
              subset=["Year", "State_FIPS"]
          ).sum())

# Save collection audit
audit = pd.DataFrame(
    review,
    columns=["Year", "Records", "Status"]
)

audit.to_csv(
    "Data/Census/census_collection_audit.csv",
    index=False
)

print("\nCensus collection finished!")
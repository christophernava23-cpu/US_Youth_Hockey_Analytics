import requests
import pandas as pd
import os
from getpass import getpass

os.makedirs("Data/Census", exist_ok=True)

api_key = getpass("Enter your Census API key: ").strip()

# Census variables
variables = [
    "NAME",
    "B17001_001E",  # Population measured for poverty
    "B17001_002E",  # Population below poverty
    "B01002_001E",  # Median age
    "B11005_001E",  # Total households
    "B11005_002E",  # Households with children
    "B23025_003E",  # Civilian labor force
    "B23025_005E",  # Unemployed
    "B25064_001E",  # Median gross rent
    "B25077_001E"   # Median home value
]

records = []
review = []

# Collect data from 2005 through 2025
for year in range(2005, 2026):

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

        df = pd.DataFrame(
            data[1:], columns=data[0]
        )

        # Remove Puerto Rico
        df = df[df["state"] != "72"]

        count = 0

        for index, row in df.iterrows():

            poverty_population = int(row["B17001_001E"])
            below_poverty = int(row["B17001_002E"])

            median_age = float(row["B01002_001E"])

            households = int(row["B11005_001E"])
            households_children = int(row["B11005_002E"])

            labor_force = int(row["B23025_003E"])
            unemployed = int(row["B23025_005E"])

            rent = int(row["B25064_001E"])
            home_value = int(row["B25077_001E"])

            # Check for invalid Census values
            if min(
                poverty_population,
                below_poverty,
                median_age,
                households,
                households_children,
                labor_force,
                unemployed,
                rent,
                home_value
            ) < 0:
                continue

            if min(poverty_population, households, labor_force) == 0:
                continue

            # Calculate percentages
            poverty_rate = below_poverty / poverty_population * 100

            children_rate = households_children / households * 100

            unemployment_rate = unemployed / labor_force * 100

            records.append({
                "Year": year,
                "State": row["NAME"],
                "State_FIPS": row["state"],
                "Median_Age": median_age,
                "Poverty_Population": poverty_population,
                "Below_Poverty": below_poverty,
                "Poverty_Rate": round(poverty_rate, 2),
                "Total_Households": households,
                "Households_With_Children": households_children,
                "Households_With_Children_Pct": round(children_rate, 2),
                "Civilian_Labor_Force": labor_force,
                "Unemployed": unemployed,
                "Unemployment_Rate": round(unemployment_rate, 2),
                "Median_Monthly_Rent": rent,
                "Median_Home_Value": home_value
            })

            count += 1

        review.append([year, count, "Collected"])

        print(year, "- Records collected:", count)

    except Exception as error:

        review.append([year, 0, "Failed"])

        print(year, "- Collection failed:",
              type(error).__name__)

# Create final dataset
df = pd.DataFrame(records)

if not df.empty:

    df.to_csv(
        "Data/Census/census_economic_data.csv",
        index=False
    )

    print("\nDATA QUALITY CHECK")
    print("Total observations:", len(df))
    print("Total years:", df["Year"].nunique())
    print("Total states:", df["State"].nunique())
    print("Total columns:", len(df.columns))
    print("Missing values:", df.isnull().sum().sum())

    print("Duplicates:", df.duplicated(
        subset=["Year", "State_FIPS"]
    ).sum())

# Save collection audit
audit = pd.DataFrame(
    review,
    columns=["Year", "Records", "Status"]
)

audit.to_csv(
    "Data/Census/census_economic_audit.csv",
    index=False
)

print("\nCensus economic collection finished!")
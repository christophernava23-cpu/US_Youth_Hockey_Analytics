import requests
import pandas as pd
import os
from getpass import getpass

os.makedirs("Data/Census", exist_ok=True)

api_key = getpass("Enter your Census API key: ").strip()

# Load existing population data
population = pd.read_csv(
    "Data/Census/census_state_data.csv",
    dtype={"State_FIPS": str}
)

# State land area in square miles
# Source: 2010 US Census
land_area = [
    50645, 570641, 113594, 52035, 155779,
    103642, 4842, 1949, 61, 53625,
    57513, 6423, 82643, 55519, 35826,
    55857, 81759, 39486, 43204, 30843,
    9707, 7800, 56539, 79627, 46923,
    68742, 145546, 76824, 109781, 8953,
    7354, 121298, 47126, 48618, 69001,
    40861, 68595, 95988, 44743, 1034,
    30061, 75811, 41235, 261232, 82170,
    9217, 39490, 66456, 24038, 54158,
    97093
]

states = sorted(population["State"].unique())

area = pd.DataFrame({
    "State": states,
    "Land_Area_Sq_Miles": land_area
})

# Youth poverty variables
# Male and female children below poverty
below = (
    list(range(4, 10)) +
    list(range(18, 24))
)

# Male and female children above poverty
above = (
    list(range(33, 39)) +
    list(range(47, 53))
)

below_vars = [
    f"B17001_{n:03d}E" for n in below
]

above_vars = [
    f"B17001_{n:03d}E" for n in above
]

poverty_vars = below_vars + above_vars

# Household income brackets
income_vars = [
    f"B19001_{n:03d}E"
    for n in range(1, 18)
]

# Vehicle availability
vehicle_vars = [
    "B08201_001E",
    "B08201_002E"
]

records = []
audit = []

# Function to collect Census tables
def collect(year, variables):

    url = f"https://api.census.gov/data/{year}/acs/acs1"

    params = {
        "get": ",".join(variables),
        "for": "state:*",
        "key": api_key
    }

    response = requests.get(
        url, params=params, timeout=60
    )

    response.raise_for_status()

    data = response.json()

    df = pd.DataFrame(
        data[1:], columns=data[0]
    )

    return df


# Collect each historical year
for year in range(2005, 2026):

    if year == 2020:
        continue

    df = population[
        population["Year"] == year
    ].copy()

    df = df.merge(area, on="State", how="left")

    # Calculate population density
    df["Population_Density"] = (
        df["Total_Population"] /
        df["Land_Area_Sq_Miles"]
    ).round(2)

    df["Youth_Population_Density"] = (
        df["Youth_Population"] /
        df["Land_Area_Sq_Miles"]
    ).round(2)

    # Collect each table separately
    tables = {
        "Youth poverty": poverty_vars,
        "Household income": income_vars,
        "Vehicle availability": vehicle_vars
    }

    for name, variables in tables.items():

        try:

            census = collect(year, variables)

            census = census.rename(
                columns={"state": "State_FIPS"}
            )

            for variable in variables:

                census[variable] = pd.to_numeric(
                    census[variable],
                    errors="coerce"
                )

                census.loc[
                    census[variable] < 0,
                    variable
                ] = None

            df = df.merge(
                census,
                on="State_FIPS",
                how="left",
                validate="one_to_one"
            )

            audit.append([year, name, "Collected"])

            print(year, "-", name, "- Collected")

        except Exception as error:

            audit.append([year, name, "Failed"])

            print(year, "-", name, "- Failed",
                  type(error).__name__)

    records.append(df)


# Combine all years
df = pd.concat(records, ignore_index=True)

# Ensure unavailable variables exist as missing values
for variable in poverty_vars + income_vars + vehicle_vars:

    if variable not in df.columns:
        df[variable] = None


# Calculate youth poverty
df["Youth_Below_Poverty"] = df[below_vars].sum(
    axis=1, min_count=len(below_vars)
)

df["Youth_Above_Poverty"] = df[above_vars].sum(
    axis=1, min_count=len(above_vars)
)

df["Youth_Poverty_Population"] = (
    df["Youth_Below_Poverty"] +
    df["Youth_Above_Poverty"]
)

df["Youth_Poverty_Rate"] = (
    df["Youth_Below_Poverty"] /
    df["Youth_Poverty_Population"].replace(0, float("nan"))
    * 100
).round(2)


# Household income groups
df["Income_Under_25000"] = df[
    income_vars[1:5]
].sum(axis=1, min_count=4)

df["Income_25000_to_49999"] = df[
    income_vars[5:9]
].sum(axis=1, min_count=4)

df["Income_50000_to_74999"] = df[
    income_vars[9:11]
].sum(axis=1, min_count=2)

df["Income_75000_to_99999"] = df[
    income_vars[11:13]
].sum(axis=1, min_count=2)

df["Income_100000_and_Above"] = df[
    income_vars[13:17]
].sum(axis=1, min_count=4)


# Vehicle availability
df["Total_Households"] = df["B08201_001E"]

df["Households_No_Vehicle"] = df["B08201_002E"]

df["No_Vehicle_Rate"] = (
    df["Households_No_Vehicle"] /
    df["Total_Households"].replace(0, float("nan"))
    * 100
).round(2)


# Save raw data
df.to_csv(
    "Data/Census/census_accessibility_raw.csv",
    index=False
)

# Select final columns
columns = [
    "Year",
    "State",
    "State_FIPS",
    "Land_Area_Sq_Miles",
    "Population_Density",
    "Youth_Population_Density",
    "Youth_Below_Poverty",
    "Youth_Above_Poverty",
    "Youth_Poverty_Population",
    "Youth_Poverty_Rate",
    "Income_Under_25000",
    "Income_25000_to_49999",
    "Income_50000_to_74999",
    "Income_75000_to_99999",
    "Income_100000_and_Above",
    "Total_Households",
    "Households_No_Vehicle",
    "No_Vehicle_Rate"
]

final = df[columns]

final.to_csv(
    "Data/Census/census_accessibility_data.csv",
    index=False
)

# Save collection audit
pd.DataFrame(
    audit,
    columns=["Year", "Table", "Status"]
).to_csv(
    "Data/Census/census_accessibility_audit.csv",
    index=False
)

# Data quality check
print("\nDATA QUALITY CHECK")

print("Total observations:", len(final))
print("Total years:", final["Year"].nunique())
print("Total states:", final["State"].nunique())
print("Total columns:", len(final.columns))

print("Duplicates:", final.duplicated(
    subset=["Year", "State_FIPS"]
).sum())

print("\nMISSING VALUES BY COLUMN")
print(final.isnull().sum())

print("\nCensus accessibility collection finished!")
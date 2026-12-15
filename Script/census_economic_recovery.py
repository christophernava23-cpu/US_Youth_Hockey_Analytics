import requests
import pandas as pd
from getpass import getpass

api_key = getpass("Enter your Census API key: ").strip()

# Load previously collected data
existing = pd.read_csv(
    "Data/Census/census_economic_data.csv",
    dtype={"State_FIPS": str}
)

# Variables available in historical detailed tables
variables = [
    "NAME",
    "B17001_001E",
    "B17001_002E",
    "B01002_001E",
    "B11005_001E",
    "B11005_002E",
    "B25064_001E",
    "B25077_001E"
]

records = []

# Recover missing years
for year in range(2005, 2011):

    url = f"https://api.census.gov/data/{year}/acs/acs1"

    try:

        # Collect economic and demographic data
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

        # Collect historical employment data
        profile_url = url + "/profile"

        params = {
            "get": "DP03_0003E,DP03_0005E",
            "for": "state:*",
            "key": api_key
        }

        response = requests.get(
            profile_url, params=params, timeout=60
        )

        response.raise_for_status()

        data = response.json()

        employment = pd.DataFrame(
            data[1:], columns=data[0]
        )

        # Combine Census tables
        df = df.merge(
            employment,
            on="state",
            validate="one_to_one"
        )

        # Remove Puerto Rico
        df = df[df["state"] != "72"]

        count = 0

        for index, row in df.iterrows():

            poverty_population = int(row["B17001_001E"])
            below_poverty = int(row["B17001_002E"])

            median_age = float(row["B01002_001E"])

            households = int(row["B11005_001E"])
            children = int(row["B11005_002E"])

            labor_force = int(row["DP03_0003E"])
            unemployed = int(row["DP03_0005E"])

            rent = int(row["B25064_001E"])
            home_value = int(row["B25077_001E"])

            # Validate values
            if min(
                poverty_population,
                below_poverty,
                median_age,
                households,
                children,
                labor_force,
                unemployed,
                rent,
                home_value
            ) < 0:
                continue

            if min(
                poverty_population,
                households,
                labor_force
            ) == 0:
                continue

            if below_poverty > poverty_population:
                continue

            if children > households:
                continue

            if unemployed > labor_force:
                continue

            records.append({
                "Year": year,
                "State": row["NAME"],
                "State_FIPS": row["state"],
                "Median_Age": median_age,
                "Poverty_Population": poverty_population,
                "Below_Poverty": below_poverty,
                "Poverty_Rate": round(
                    below_poverty / poverty_population * 100, 2
                ),
                "Total_Households": households,
                "Households_With_Children": children,
                "Households_With_Children_Pct": round(
                    children / households * 100, 2
                ),
                "Civilian_Labor_Force": labor_force,
                "Unemployed": unemployed,
                "Unemployment_Rate": round(
                    unemployed / labor_force * 100, 2
                ),
                "Median_Monthly_Rent": rent,
                "Median_Home_Value": home_value
            })

            count += 1

        print(year, "- Records recovered:", count)

    except Exception as error:

        print(year, "- Failed:", type(error).__name__)

        print(response.text[:200].replace(
            api_key, "[HIDDEN]"
        ))

# Create recovered dataset
recovered = pd.DataFrame(records)

if not recovered.empty:

    recovered.to_csv(
        "Data/Census/census_economic_recovered.csv",
        index=False
    )

    # Combine original and recovered data
    df = pd.concat(
        [existing, recovered],
        ignore_index=True
    )

    df = df.sort_values(["Year", "State"])

    print("\nDATA QUALITY CHECK")
    print("Original observations:", len(existing))
    print("Recovered observations:", len(recovered))
    print("Total observations:", len(df))
    print("Total years:", df["Year"].nunique())
    print("Total states:", df["State"].nunique())
    print("Missing values:", df.isnull().sum().sum())

    print("Duplicates:", df.duplicated(
        subset=["Year", "State_FIPS"]
    ).sum())

    df.to_csv(
        "Data/Census/census_economic_combined.csv",
        index=False
    )

    print("\nCombined Census dataset created!")

else:
    print("No additional records recovered.")
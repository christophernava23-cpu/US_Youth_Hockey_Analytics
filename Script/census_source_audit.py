import pandas as pd
import requests
from getpass import getpass

api_key = getpass("Enter Census API key: ").strip()

df = pd.read_csv(
    "Data/Census/census_master.csv",
    dtype={"State_FIPS": str}
)

# Check early, middle and recent years
years = [2005, 2010, 2015, 2019, 2025]

records = []

for year in years:

    url = f"https://api.census.gov/data/{year}/acs/acs1"

    params = {
        "get": "NAME,B01001_001E,B19013_001E,B09001_001E",
        "for": "state:*",
        "key": api_key
    }

    try:

        response = requests.get(
            url, params=params, timeout=60
        )

        response.raise_for_status()

        data = response.json()

        source = pd.DataFrame(
            data[1:], columns=data[0]
        )

        source = source.rename(columns={
            "state": "State_FIPS",
            "B01001_001E": "Source_Population",
            "B19013_001E": "Source_Income",
            "B09001_001E": "Source_Youth"
        })

        current = df[df["Year"] == year]

        review = current.merge(
            source,
            on="State_FIPS",
            validate="one_to_one"
        )

        # Compare stored values against Census
        comparisons = {
            "Total_Population": "Source_Population",
            "Median_Household_Income": "Source_Income",
            "Youth_Population": "Source_Youth"
        }

        print("\nYEAR:", year)
        print("States checked:", len(review))

        for column, source_column in comparisons.items():

            review[source_column] = pd.to_numeric(
                review[source_column]
            )

            differences = (
                review[column] != review[source_column]
            ).sum()

            print(column, "- Differences:", differences)

            records.append({
                "Year": year,
                "Variable": column,
                "States_Checked": len(review),
                "Differences": differences
            })

    except Exception as error:

        print(year, "- Audit failed:",
              type(error).__name__)

audit = pd.DataFrame(records)

audit.to_csv(
    "Data/Census/census_source_audit.csv",
    index=False
)

print("\nCENSUS SOURCE AUDIT FINISHED")
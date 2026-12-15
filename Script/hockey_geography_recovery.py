import pandas as pd

folder = "Data/Standardized/"

# Load state reference table
states = pd.read_csv(
    folder + "state_reference.csv",
    dtype={"State_FIPS": str}
)

# Create state abbreviation lookup
lookup = dict(zip(
    states["State_Code"],
    states["State_FIPS"]
))

# Create state name lookup
names = dict(zip(
    states["State_FIPS"],
    states["State"]
))

# Files requiring corrections
files = [
    "historical_state_totals.csv",
    "officials_state_recovered.csv"
]

# Correct unmatched geography
for file in files:

    df = pd.read_csv(
        folder + file,
        dtype={"State_FIPS": str}
    )

    before = df["State_FIPS"].isnull().sum()

    for index, row in df.iterrows():

        if pd.isna(row["State_FIPS"]):

            geography = row["Original_Geography"]
            geography = geography.strip().upper()

            # Handle Pennsylvania formatting
            geography = geography.replace("_", " ")

            # Handle Washington DC
            if geography == "WASHINGTON, DC":

                code = "DC"

            # Handle regional state labels
            else:

                code = geography.split()[-1]

            # Match state code
            if code in lookup:

                fips = lookup[code]

                df.at[index, "State_FIPS"] = fips

                df.at[index, "Standardized_State"] = names[fips]

    # Check recovery results
    after = df["State_FIPS"].isnull().sum()

    print("\n" + file)
    print("Total records:", len(df))
    print("Previously unmatched:", before)
    print("Recovered records:", before - after)
    print("Remaining unmatched:", after)

    if after > 0:

        print("\nUnmatched geography:")

        print(
            df[df["State_FIPS"].isnull()]
            ["Original_Geography"].value_counts()
        )

    # Save corrected version separately
    new_file = file.replace(".csv", "_corrected.csv")

    df.to_csv(
        folder + new_file,
        index=False
    )

    print("Saved:", new_file)

print("\nGEOGRAPHIC RECOVERY FINISHED")
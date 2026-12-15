import pandas as pd
import os

os.makedirs("Data/Standardized", exist_ok=True)

# Load Census master dataset
census = pd.read_csv(
    "Data/Census/census_master.csv",
    dtype={"State_FIPS": str}
)

# State abbreviations and FIPS codes
state_codes = {
    "AL": "01",
    "AK": "02",
    "AZ": "04",
    "AR": "05",
    "CA": "06",
    "CO": "08",
    "CT": "09",
    "DE": "10",
    "DC": "11",
    "FL": "12",
    "GA": "13",
    "HI": "15",
    "ID": "16",
    "IL": "17",
    "IN": "18",
    "IA": "19",
    "KS": "20",
    "KY": "21",
    "LA": "22",
    "ME": "23",
    "MD": "24",
    "MA": "25",
    "MI": "26",
    "MN": "27",
    "MS": "28",
    "MO": "29",
    "MT": "30",
    "NE": "31",
    "NV": "32",
    "NH": "33",
    "NJ": "34",
    "NM": "35",
    "NY": "36",
    "NC": "37",
    "ND": "38",
    "OH": "39",
    "OK": "40",
    "OR": "41",
    "PA": "42",
    "RI": "44",
    "SC": "45",
    "SD": "46",
    "TN": "47",
    "TX": "48",
    "UT": "49",
    "VT": "50",
    "VA": "51",
    "WA": "53",
    "WV": "54",
    "WI": "55",
    "WY": "56"
}

# Create state reference table
states = census[[
    "State",
    "State_FIPS"
]].drop_duplicates().copy()

# Add state abbreviations
fips_to_code = {
    fips: code
    for code, fips in state_codes.items()
}

states["State_Code"] = states[
    "State_FIPS"
].map(fips_to_code)

states.to_csv(
    "Data/Standardized/state_reference.csv",
    index=False
)

# Create geographic lookup
lookup = state_codes.copy()

for index, row in states.iterrows():

    lookup[row["State"].upper()] = row["State_FIPS"]

# Pennsylvania regional identifiers
lookup["E PA"] = "42"
lookup["W PA"] = "42"
lookup["EASTERN PENNSYLVANIA"] = "42"
lookup["WESTERN PENNSYLVANIA"] = "42"

# Hockey datasets containing state information
folder = "Data/USA_Hockey_Data_Collection/"

files = {
    "youth_hockey_gender_21_seasons.csv": "State",
    "historical_state_totals.csv": "Geography_As_Reported",
    "junior_teams_recovered.csv": "State",
    "high_school_teams_recovered.csv": "State",
    "officials_state_recovered.csv": "State"
}

audit = []

# Standardize each dataset
for file, geography_column in files.items():

    df = pd.read_csv(folder + file)

    # Preserve original geography
    df["Original_Geography"] = df[geography_column]

    # Clean geography formatting
    geography = df[geography_column].str.strip().str.upper()

    # Match FIPS codes
    df["State_FIPS"] = geography.map(lookup)

    # Match standardized state names
    names = states.set_index("State_FIPS")["State"]

    df["Standardized_State"] = df["State_FIPS"].map(names)

    # Match hockey season to Census year
    df["Year"] = df["Season_Start"]

    # Identify unmatched geographic records
    unmatched = df[df["State_FIPS"].isnull()]

    print("\n" + file)
    print("Total records:", len(df))
    print("Matched records:", len(df) - len(unmatched))
    print("Unmatched records:", len(unmatched))

    if not unmatched.empty:

        print("Unmatched geography:")
        print(unmatched["Original_Geography"].value_counts())

    # Save standardized dataset
    df.to_csv(
        "Data/Standardized/" + file,
        index=False
    )

    # Save audit results
    audit.append({
        "Dataset": file,
        "Records": len(df),
        "Matched": len(df) - len(unmatched),
        "Unmatched": len(unmatched)
    })

# Save standardization audit
pd.DataFrame(audit).to_csv(
    "Data/Standardized/standardization_audit.csv",
    index=False
)

print("\nHOCKEY STANDARDIZATION FINISHED")
print("State reference records:", len(states))
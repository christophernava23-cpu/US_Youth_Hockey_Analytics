import pandas as pd
import os

os.makedirs("Data/Final", exist_ok=True)

# Load integrated datasets
state = pd.read_csv(
    "Data/Integrated/hockey_state_master.csv",
    dtype={"State_FIPS": str}
)

detail = pd.read_csv(
    "Data/Integrated/youth_hockey_detail.csv",
    dtype={"State_FIPS": str}
)

census = pd.read_csv(
    "Data/Census/census_master.csv",
    dtype={"State_FIPS": str}
)

# Annual CPI-U values
# Source: US Bureau of Labor Statistics
cpi = {
    2005: 195.292,
    2006: 201.592,
    2007: 207.342,
    2008: 215.303,
    2009: 214.537,
    2010: 218.056,
    2011: 224.939,
    2012: 229.594,
    2013: 232.957,
    2014: 236.736,
    2015: 237.017,
    2016: 240.007,
    2017: 245.120,
    2018: 251.107,
    2019: 255.657,
    2020: 258.811,
    2021: 270.970,
    2022: 292.655,
    2023: 304.702,
    2024: 313.689,
    2025: 321.943
}

base_cpi = cpi[2025]

# Save inflation reference
pd.DataFrame(
    list(cpi.items()),
    columns=["Year", "CPI"]
).to_csv(
    "Data/Final/inflation_reference.csv",
    index=False
)

# Adjust monetary values to 2025 dollars
def adjust_inflation(df):

    df["CPI"] = df["Year"].map(cpi)

    df["Inflation_Factor"] = (
        base_cpi / df["CPI"]
    )

    columns = [
        "Median_Household_Income",
        "Median_Monthly_Rent",
        "Median_Home_Value"
    ]

    for column in columns:

        df[column + "_2025_Dollars"] = (
            df[column] *
            df["Inflation_Factor"]
        ).round(2)

    return df


state = adjust_inflation(state)
detail = adjust_inflation(detail)
census = adjust_inflation(census)

# Preserve reconciled high school counts only
state["High_School_Teams_Reconciled"] = (
    state["High_School_Teams"].where(
        state["School_Table_Reconciles"] == True
    )
)

# Preserve reconciled junior team counts only
state["Junior_Teams_Reconciled"] = (
    state["Junior_Teams"].where(
        state["Junior_Table_Reconciles"] == True
    )
)

# Calculate approximate registration intensity
state["Registrations_Per_1000_Youth"] = (
    state["Youth_Registrations"] /
    state["Youth_Population"].replace(0, float("nan"))
    * 1000
).round(2)

# Female registration percentage
state["Female_Registration_Pct"] = (
    state["Female_Registrations"] /
    state["Youth_Registrations"].replace(0, float("nan"))
    * 100
).round(2)

# Male registration percentage
state["Male_Registration_Pct"] = (
    state["Male_Registrations"] /
    state["Youth_Registrations"].replace(0, float("nan"))
    * 100
).round(2)

# Identify records suitable for economic analysis
state["Economic_Data_Available"] = (
    state["Census_Match"] == "both"
)

detail["Economic_Data_Available"] = (
    detail["Census_Match"] == "both"
)

# Create matched economic analysis datasets
economic_state = state[
    state["Economic_Data_Available"]
].copy()

economic_detail = detail[
    detail["Economic_Data_Available"]
].copy()

# Final validation
print("\nFINAL VALIDATION")

# Check unique records
state_duplicates = state.duplicated(
    subset=["Year", "State_FIPS"]
).sum()

detail_duplicates = detail.duplicated(
    subset=[
        "Year",
        "State_FIPS",
        "Age_Group",
        "Gender"
    ]
).sum()

# Check gender registration totals
gender_mismatches = (
    state["Male_Registrations"] +
    state["Female_Registrations"] !=
    state["Youth_Registrations"]
).sum()

# Check total youth registrations
registration_mismatch = (
    detail["Players"].sum() !=
    state["Youth_Registrations"].sum()
)

# Check inflation base year
base_year = census[census["Year"] == 2025]

inflation_mismatches = (
    base_year["Median_Household_Income"] !=
    base_year["Median_Household_Income_2025_Dollars"]
).sum()

# Check percentage ranges
invalid_percentages = 0

for column in [
    "Male_Registration_Pct",
    "Female_Registration_Pct",
    "Youth_Poverty_Rate",
    "Poverty_Rate",
    "Unemployment_Rate",
    "No_Vehicle_Rate"
]:

    invalid_percentages += (
        (state[column] < 0) |
        (state[column] > 100)
    ).sum()

# Check missing CPI values
missing_cpi = state["CPI"].isnull().sum()

# Check negative player counts
negative_players = (detail["Players"] < 0).sum()

checks = {
    "State duplicates": state_duplicates,
    "Detail duplicates": detail_duplicates,
    "Gender total mismatches": gender_mismatches,
    "Registration total mismatch": int(registration_mismatch),
    "Inflation base year mismatches": inflation_mismatches,
    "Invalid percentages": invalid_percentages,
    "Missing CPI values": missing_cpi,
    "Negative player counts": negative_players
}

for check, errors in checks.items():

    print(check + ":", errors)

# Save validation report
pd.DataFrame(
    list(checks.items()),
    columns=["Validation_Check", "Errors"]
).to_csv(
    "Data/Final/final_validation.csv",
    index=False
)

# Stop if validation checks fail
if sum(checks.values()) > 0:

    raise ValueError(
        "Validation issues found. Review before saving."
    )

# Save final analytical datasets
datasets = {
    "hockey_state_final": state,
    "hockey_detail_final": detail,
    "hockey_economic_state": economic_state,
    "hockey_economic_detail": economic_detail,
    "census_final": census
}

print("\nFINAL DATASETS")

for name, df in datasets.items():

    # Save CSV
    df.to_csv(
        "Data/Final/" + name + ".csv",
        index=False
    )

    # Save Parquet for Malloy and DuckDB
    df.to_parquet(
        "Data/Final/" + name + ".parquet",
        index=False
    )

    print("\n" + name)
    print("Records:", len(df))
    print("Columns:", len(df.columns))

print("\nDOCUMENTED LIMITATIONS")

print("Missing Census state-years:",
      (~state["Economic_Data_Available"]).sum())

print("Missing original high school team counts:",
      state["High_School_Teams"].isnull().sum())

print("Unreconciled high school team records:",
      state["School_Table_Reconciles"].eq(False).sum())

print("Missing officials counts:",
      state["Officials"].isnull().sum())

print("\nALL FINAL VALIDATION CHECKS PASSED")
print("FINAL DATA PREPARATION COMPLETE!")
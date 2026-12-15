import pandas as pd

# Load validated Census data
population = pd.read_csv(
    "Data/Census/census_state_data.csv",
    dtype={"State_FIPS": str}
)

economic = pd.read_csv(
    "Data/Census/census_economic_combined.csv",
    dtype={"State_FIPS": str}
)

access = pd.read_csv(
    "Data/Census/census_accessibility_reviewed.csv",
    dtype={"State_FIPS": str}
)

# Correct household income groups
income_groups = {
    "Income_Under_25000": range(2, 6),
    "Income_25000_to_49999": range(6, 11),
    "Income_50000_to_74999": range(11, 13),
    "Income_75000_to_99999": range(13, 14),
    "Income_100000_and_Above": range(14, 18)
}

for name, numbers in income_groups.items():

    columns = [
        f"B19001_{n:03d}E"
        for n in numbers
    ]

    access[name] = access[columns].sum(axis=1)

# Validate corrected income groups
income_total = access[list(income_groups)].sum(axis=1)

assert (income_total == access["B19001_001E"]).all()

# Select accessibility columns
access = access[[
    "Year",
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
    "Households_No_Vehicle",
    "No_Vehicle_Rate"
]]

# Remove repeated state name
economic = economic.drop(columns=["State"])

# Matching columns
keys = ["Year", "State_FIPS"]

# Merge population and economic data
df = population.merge(
    economic,
    on=keys,
    how="left",
    validate="one_to_one"
)

# Merge accessibility data
df = df.merge(
    access,
    on=keys,
    how="left",
    validate="one_to_one"
)

# Calculate youth percentage of population
df["Youth_Population_Pct"] = (
    df["Youth_Population"] /
    df["Total_Population"] * 100
).round(2)

# Calculate household income percentages
for column in income_groups:

    df[column + "_Pct"] = (
        df[column] /
        df["Total_Households"] * 100
    ).round(2)

# Sort the master dataset
df = df.sort_values(["Year", "State"])

# Final data quality check
print("\nMASTER CENSUS DATA QUALITY CHECK")

print("Total observations:", len(df))
print("Total columns:", len(df.columns))
print("Total years:", df["Year"].nunique())
print("Total states:", df["State"].nunique())
print("Missing values:", df.isnull().sum().sum())

print("Duplicates:", df.duplicated(
    subset=keys
).sum())

print("\nRECORDS PER YEAR")
print(df.groupby("Year").size())

print("\nCOLUMN NAMES")
print(df.columns.to_list())

# Save master dataset
df.to_csv(
    "Data/Census/census_master.csv",
    index=False
)

print("\nMaster Census dataset created!")
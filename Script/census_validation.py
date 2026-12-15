import pandas as pd

# Load the three Census datasets
population = pd.read_csv(
    "Data/Census/census_state_data.csv",
    dtype={"State_FIPS": str}
)

economic = pd.read_csv(
    "Data/Census/census_economic_combined.csv",
    dtype={"State_FIPS": str}
)

access = pd.read_csv(
    "Data/Census/census_accessibility_raw.csv",
    dtype={"State_FIPS": str}
)

# Validate state land areas
land_area = {
    "Alabama": 50645,
    "Alaska": 570641,
    "Arizona": 113594,
    "Arkansas": 52035,
    "California": 155779,
    "Colorado": 103642,
    "Connecticut": 4842,
    "Delaware": 1949,
    "District of Columbia": 61,
    "Florida": 53625,
    "Georgia": 57513,
    "Hawaii": 6423,
    "Idaho": 82643,
    "Illinois": 55519,
    "Indiana": 35826,
    "Iowa": 55857,
    "Kansas": 81759,
    "Kentucky": 39486,
    "Louisiana": 43204,
    "Maine": 30843,
    "Maryland": 9707,
    "Massachusetts": 7800,
    "Michigan": 56539,
    "Minnesota": 79627,
    "Mississippi": 46923,
    "Missouri": 68742,
    "Montana": 145546,
    "Nebraska": 76824,
    "Nevada": 109781,
    "New Hampshire": 8953,
    "New Jersey": 7354,
    "New Mexico": 121298,
    "New York": 47126,
    "North Carolina": 48618,
    "North Dakota": 69001,
    "Ohio": 40861,
    "Oklahoma": 68595,
    "Oregon": 95988,
    "Pennsylvania": 44743,
    "Rhode Island": 1034,
    "South Carolina": 30061,
    "South Dakota": 75811,
    "Tennessee": 41235,
    "Texas": 261232,
    "Utah": 82170,
    "Vermont": 9217,
    "Virginia": 39490,
    "Washington": 66456,
    "West Virginia": 24038,
    "Wisconsin": 54158,
    "Wyoming": 97093
}

# Check original land area assignments
correct_area = access["State"].map(land_area)

print("\nLAND AREA VALIDATION")
print("Incorrect assignments:",
      (access["Land_Area_Sq_Miles"] != correct_area).sum())

access["Land_Area_Sq_Miles"] = correct_area

# Recalculate population density
access["Population_Density"] = (
    access["Total_Population"] /
    access["Land_Area_Sq_Miles"]
).round(2)

access["Youth_Population_Density"] = (
    access["Youth_Population"] /
    access["Land_Area_Sq_Miles"]
).round(2)

# Validate youth poverty calculations
below = list(range(4, 10)) + list(range(18, 24))
above = list(range(33, 39)) + list(range(47, 53))

below_vars = [
    f"B17001_{n:03d}E" for n in below
]

above_vars = [
    f"B17001_{n:03d}E" for n in above
]

access["Youth_Below_Poverty"] = access[below_vars].sum(
    axis=1, min_count=len(below_vars)
)

access["Youth_Above_Poverty"] = access[above_vars].sum(
    axis=1, min_count=len(above_vars)
)

access["Youth_Poverty_Population"] = (
    access["Youth_Below_Poverty"] +
    access["Youth_Above_Poverty"]
)

access["Youth_Poverty_Rate"] = (
    access["Youth_Below_Poverty"] /
    access["Youth_Poverty_Population"] * 100
).round(2)

# Check household income bracket totals
income_vars = [
    f"B19001_{n:03d}E"
    for n in range(2, 18)
]

income_total = access[income_vars].sum(
    axis=1, min_count=16
)

print("\nHOUSEHOLD INCOME VALIDATION")
print("Income total mismatches:",
      (income_total != access["B19001_001E"]).sum())

income_groups = [
    "Income_Under_25000",
    "Income_25000_to_49999",
    "Income_50000_to_74999",
    "Income_75000_to_99999",
    "Income_100000_and_Above"
]

group_total = access[income_groups].sum(
    axis=1, min_count=5
)

print("Grouped income mismatches:",
      (group_total != income_total).sum())

# Compare household totals from different tables
print("\nHOUSEHOLD VALIDATION")

print("Income vs vehicle household mismatches:",
      (access["B19001_001E"] !=
       access["B08201_001E"]).sum())

# Check economic data against accessibility data
households = economic.merge(
    access[["Year", "State_FIPS", "B08201_001E"]],
    on=["Year", "State_FIPS"],
    how="outer",
    validate="one_to_one",
    indicator=True
)

print("Unmatched household records:",
      (households["_merge"] != "both").sum())

print("Economic vs vehicle household mismatches:",
      (households["Total_Households"] !=
       households["B08201_001E"]).sum())

# Check percentage ranges
print("\nPERCENTAGE VALIDATION")

percentage_columns = [
    "Youth_Poverty_Rate",
    "No_Vehicle_Rate"
]

for column in percentage_columns:

    invalid = (
        (access[column] < 0) |
        (access[column] > 100)
    ).sum()

    print(column, "- Invalid values:", invalid)

economic_percentages = [
    "Poverty_Rate",
    "Households_With_Children_Pct",
    "Unemployment_Rate"
]

for column in economic_percentages:

    invalid = (
        (economic[column] < 0) |
        (economic[column] > 100)
    ).sum()

    print(column, "- Invalid values:", invalid)

# Check youth population calculations
print("\nYOUTH POPULATION VALIDATION")

youth_total = (
    population["Male_Youth_Population"] +
    population["Female_Youth_Population"]
)

print("Youth population mismatches:",
      (youth_total != population["Youth_Population"]).sum())

# Check missing values and duplicates
datasets = {
    "Population": population,
    "Economic": economic,
    "Accessibility": access
}

for name, df in datasets.items():

    print("\n" + name.upper())

    print("Records:", len(df))
    print("Years:", df["Year"].nunique())
    print("States:", df["State"].nunique())
    print("Missing values:", df.isnull().sum().sum())

    print("Duplicates:", df.duplicated(
        subset=["Year", "State_FIPS"]
    ).sum())

# Save reviewed data separately
access.to_csv(
    "Data/Census/census_accessibility_reviewed.csv",
    index=False
)

print("\nCensus validation finished!")
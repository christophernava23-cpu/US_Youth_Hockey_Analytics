import pandas as pd

folder = "Data/Integrated/"

# Matching columns
keys = ["Year", "State_FIPS"]

# Load Census master dataset
census = pd.read_csv(
    "Data/Census/census_master.csv",
    dtype={"State_FIPS": str}
)

# Avoid duplicate state names
census = census.drop(columns=["State"])

# Load youth hockey data
youth = pd.read_csv(
    folder + "youth_hockey_state.csv",
    dtype={"State_FIPS": str}
)

# Connect youth registrations to Census
detail = youth.merge(
    census,
    on=keys,
    how="left",
    validate="many_to_one",
    indicator="Census_Match"
)

# Save detailed analytical dataset
detail.to_csv(
    folder + "youth_hockey_detail.csv",
    index=False
)

print("\nYOUTH DETAIL DATASET")
print("Records:", len(detail))
print("Columns:", len(detail.columns))

print("\nCensus matching:")
print(detail["Census_Match"].value_counts())

# Aggregate youth registrations by state and year
state = youth.groupby(
    ["Year", "State_FIPS", "State"]
).agg(
    Observed_Youth_Registrations=("Players", "sum")
).reset_index()

# Load youth coverage information
coverage = pd.read_csv(
    folder + "youth_coverage_audit.csv",
    dtype={"State_FIPS": str}
)

state = state.merge(
    coverage[[
        "Year",
        "State_FIPS",
        "Complete_Coverage"
    ]],
    on=keys,
    how="left",
    validate="one_to_one"
)

# Only use complete state-year registration totals
state["Youth_Registrations"] = state[
    "Observed_Youth_Registrations"
].where(
    state["Complete_Coverage"] == True
)

# Aggregate gender counts
gender = youth.pivot_table(
    index=keys,
    columns="Gender",
    values="Players",
    aggfunc="sum"
).reset_index()

gender = gender.rename(columns={
    "Male": "Observed_Male_Registrations",
    "Female": "Observed_Female_Registrations"
})

state = state.merge(
    gender,
    on=keys,
    how="left",
    validate="one_to_one"
)

# Preserve only complete gender totals
state["Male_Registrations"] = state[
    "Observed_Male_Registrations"
].where(
    state["Complete_Coverage"] == True
)

state["Female_Registrations"] = state[
    "Observed_Female_Registrations"
].where(
    state["Complete_Coverage"] == True
)

# Load junior hockey teams
junior = pd.read_csv(
    folder + "junior_teams_state.csv",
    dtype={"State_FIPS": str}
)

junior = junior[[
    "Year",
    "State_FIPS",
    "Count",
    "Table_Reconciles"
]].rename(columns={
    "Count": "Junior_Teams",
    "Table_Reconciles": "Junior_Table_Reconciles"
})

# Load high school teams
school = pd.read_csv(
    folder + "high_school_teams_state.csv",
    dtype={"State_FIPS": str}
)

school = school[[
    "Year",
    "State_FIPS",
    "Count",
    "Table_Reconciles"
]].rename(columns={
    "Count": "High_School_Teams",
    "Table_Reconciles": "School_Table_Reconciles"
})

# Load hockey officials
officials = pd.read_csv(
    folder + "officials_state.csv",
    dtype={"State_FIPS": str}
)

officials = officials[[
    "Year",
    "State_FIPS",
    "Officials"
]]

# Combine infrastructure indicators
state = state.merge(
    junior,
    on=keys,
    how="left",
    validate="one_to_one"
)

state = state.merge(
    school,
    on=keys,
    how="left",
    validate="one_to_one"
)

state = state.merge(
    officials,
    on=keys,
    how="left",
    validate="one_to_one"
)

# Connect Census economic and demographic data
state = state.merge(
    census,
    on=keys,
    how="left",
    validate="one_to_one",
    indicator="Census_Match"
)

# Calculate registration intensity
state["Registrations_Per_1000_Youth"] = (
    state["Youth_Registrations"] /
    state["Youth_Population"] * 1000
).round(2)

# Calculate female share of registrations
state["Female_Registration_Pct"] = (
    state["Female_Registrations"] /
    state["Youth_Registrations"].replace(0, float("nan"))
    * 100
).round(2)

# Calculate hockey infrastructure indicators
state["Officials_Per_1000_Registrations"] = (
    state["Officials"] /
    state["Youth_Registrations"].replace(0, float("nan"))
    * 1000
).round(2)

# Sort and save
state = state.sort_values(["Year", "State"])

state.to_csv(
    folder + "hockey_state_master.csv",
    index=False
)

print("\nSTATE MASTER DATASET")
print("Records:", len(state))
print("Columns:", len(state.columns))
print("States:", state["State_FIPS"].nunique())
print("Years:", state["Year"].nunique())

print("Duplicates:", state.duplicated(
    subset=keys
).sum())

print("\nCensus matching:")
print(state["Census_Match"].value_counts())

print("\nMissing values by column:")
print(state.isnull().sum())

print("\nDATA INTEGRATION FINISHED")
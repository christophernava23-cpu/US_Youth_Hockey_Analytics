import pandas as pd

# Load final datasets
folder = "Data/Final/"

state = pd.read_parquet(
    folder + "hockey_state_final.parquet"
)

detail = pd.read_parquet(
    folder + "hockey_detail_final.parquet"
)

economic = pd.read_parquet(
    folder + "hockey_economic_state.parquet"
)

# Most recent and earliest seasons
latest_year = state["Year"].max()
first_year = state["Year"].min()

latest = state[state["Year"] == latest_year]

# 1. Overall data summary
print("\nOVERALL DATA SUMMARY")

print("First season:", first_year)
print("Latest season:", latest_year)
print("Detailed observations:", len(detail))
print("State-year observations:", len(state))
print("Total registrations across seasons:",
      detail["Players"].sum())

# 2. National registration trends
print("\nNATIONAL REGISTRATION TRENDS")

national = state.groupby("Year")[
    "Youth_Registrations"
].sum()

print(national)

# 3. National growth
first_total = national.iloc[0]
latest_total = national.iloc[-1]

growth = (
    (latest_total - first_total) /
    first_total * 100
)

print("\nOVERALL GROWTH")

print("First season registrations:", first_total)
print("Latest season registrations:", latest_total)
print("Growth percentage:", round(growth, 2))

# 4. Top 10 states by registration count
print("\nTOP 10 STATES BY REGISTRATIONS")

columns = [
    "State",
    "Youth_Registrations"
]

print(
    latest[columns]
    .sort_values(
        "Youth_Registrations",
        ascending=False
    )
    .head(10)
    .to_string(index=False)
)

# 5. Top 10 states by registration intensity
print("\nTOP 10 STATES PER 1,000 YOUTH")

columns = [
    "State",
    "Youth_Population",
    "Youth_Registrations",
    "Registrations_Per_1000_Youth"
]

print(
    latest[columns]
    .sort_values(
        "Registrations_Per_1000_Youth",
        ascending=False
    )
    .head(10)
    .to_string(index=False)
)

# 6. Gender participation trends
print("\nGENDER PARTICIPATION TRENDS")

gender = detail.groupby(
    ["Year", "Gender"]
)["Players"].sum().unstack()

gender["Female_Pct"] = (
    gender["Female"] /
    (gender["Male"] + gender["Female"])
    * 100
).round(2)

print(gender)

# 7. Age-group participation
print("\nREGISTRATIONS BY AGE GROUP")

age = detail[
    detail["Year"] == latest_year
].groupby(
    "Age_Group"
)["Players"].sum()

print(age.sort_values(ascending=False))

# 8. State registration growth
print("\nTOP 10 STATES BY REGISTRATION GROWTH")

start = state[
    state["Year"] == first_year
][["State", "Youth_Registrations"]]

end = state[
    state["Year"] == latest_year
][["State", "Youth_Registrations"]]

growth = start.merge(
    end,
    on="State",
    suffixes=("_Start", "_End")
)

growth["Growth_Count"] = (
    growth["Youth_Registrations_End"] -
    growth["Youth_Registrations_Start"]
)

growth["Growth_Pct"] = (
    growth["Growth_Count"] /
    growth["Youth_Registrations_Start"]
    .replace(0, float("nan")) * 100
).round(2)

print(
    growth.sort_values(
        "Growth_Count",
        ascending=False
    )
    .head(10)
    .to_string(index=False)
)

# 9. Economic correlations
# Use the latest year for state comparisons
print("\nECONOMIC CORRELATIONS")

latest_economic = economic[
    economic["Year"] == latest_year
]

variables = [
    "Registrations_Per_1000_Youth",
    "Median_Household_Income_2025_Dollars",
    "Poverty_Rate",
    "Youth_Poverty_Rate",
    "Population_Density",
    "Unemployment_Rate",
    "No_Vehicle_Rate",
    "Junior_Teams_Reconciled",
    "High_School_Teams_Reconciled",
    "Officials"
]

correlations = latest_economic[
    variables
].corr()

print(
    correlations[
        "Registrations_Per_1000_Youth"
    ].sort_values(
        ascending=False
    ).round(3)
)

# 10. Washington state analysis
print("\nWASHINGTON HOCKEY TRENDS")

washington = state[
    state["State"] == "Washington"
]

columns = [
    "Year",
    "Youth_Registrations",
    "Female_Registration_Pct",
    "Registrations_Per_1000_Youth"
]

print(
    washington[columns]
    .to_string(index=False)
)

print("\nEXPLORATORY ANALYSIS COMPLETE!")
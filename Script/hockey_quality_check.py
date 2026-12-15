import pandas as pd

folder = "Data/Integrated/"

files = {
    "youth_hockey_state.csv": "Players",
    "historical_state.csv": "Players",
    "junior_teams_state.csv": "Count",
    "high_school_teams_state.csv": "Count",
    "officials_state.csv": "Officials"
}

audit = []

for file, metric in files.items():

    df = pd.read_csv(
        folder + file,
        dtype={"State_FIPS": str}
    )

    print("\n" + "=" * 60)
    print(file)
    print("=" * 60)

    print("Records:", len(df))
    print("States:", df["State_FIPS"].nunique())
    print("Years:", df["Year"].nunique())
    print("First year:", df["Year"].min())
    print("Last year:", df["Year"].max())
    print("Negative values:", (df[metric] < 0).sum())
    print("Missing counts:", df[metric].isnull().sum())
    print("Missing geography:", df["State_FIPS"].isnull().sum())
    print("Exact duplicates:", df.duplicated().sum())

    print("\nSTATES PER YEAR")

    print(
        df.groupby("Year")["State_FIPS"].nunique()
    )

    if "Table_Reconciles" in df.columns:

        flagged = df[
            df["Table_Reconciles"]
            .astype(str)
            .str.lower() != "true"
        ]

        print("\nFlagged records:", len(flagged))

        print("Flagged years:",
              sorted(flagged["Year"].unique()))

    audit.append({
        "Dataset": file,
        "Records": len(df),
        "States": df["State_FIPS"].nunique(),
        "Years": df["Year"].nunique(),
        "Negative_Values": (df[metric] < 0).sum(),
        "Missing_Counts": df[metric].isnull().sum(),
        "Duplicates": df.duplicated().sum()
    })

# Review youth registration coverage
youth = pd.read_csv(
    folder + "youth_hockey_state.csv",
    dtype={"State_FIPS": str}
)

coverage = youth.groupby(
    ["Year", "State_FIPS", "State"]
).agg(
    Records=("Players", "size"),
    Age_Groups=("Age_Group", "nunique"),
    Gender_Groups=("Gender", "nunique")
).reset_index()

# Six age groups and two genders
coverage["Complete_Coverage"] = (
    (coverage["Records"] == 12) &
    (coverage["Age_Groups"] == 6) &
    (coverage["Gender_Groups"] == 2)
)

# Include completely missing state-year combinations
states = pd.read_csv(
    "Data/Standardized/state_reference.csv",
    dtype={"State_FIPS": str}
)

expected = pd.DataFrame({
    "Year": range(2005, 2026)
}).merge(
    states[["State_FIPS", "State"]],
    how="cross"
)

coverage = expected.merge(
    coverage,
    on=["Year", "State_FIPS", "State"],
    how="left"
)

coverage["Complete_Coverage"] = (
    coverage["Complete_Coverage"].eq(True)
)

incomplete = coverage[
    coverage["Complete_Coverage"] == False
]

print("\nYOUTH REGISTRATION COVERAGE")
print("Expected state-year combinations:", len(coverage))
print("Complete:", coverage["Complete_Coverage"].sum())
print("Incomplete:", len(incomplete))

print("\nINCOMPLETE STATE-YEAR RECORDS")
print(incomplete.to_string(index=False))

# Save quality reports
coverage.to_csv(
    folder + "youth_coverage_audit.csv",
    index=False
)

pd.DataFrame(audit).to_csv(
    folder + "hockey_quality_audit.csv",
    index=False
)

print("\nQUALITY CHECK FINISHED")
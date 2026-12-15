import pandas as pd
import os

os.makedirs("Data/Integrated", exist_ok=True)

folder = "Data/Standardized/"

# Load state reference
states = pd.read_csv(
    folder + "state_reference.csv",
    dtype={"State_FIPS": str}
)

# Datasets and aggregation columns
datasets = {
    "youth_hockey_gender_21_seasons.csv": [
        ["Year", "State_FIPS", "Age_Group", "Gender"],
        "Players",
        "youth_hockey_state.csv"
    ],
    "historical_state_totals_corrected.csv": [
        ["Year", "State_FIPS", "Registration_Type"],
        "Players",
        "historical_state.csv"
    ],
    "junior_teams_recovered.csv": [
        ["Year", "State_FIPS"],
        "Count",
        "junior_teams_state.csv"
    ],
    "high_school_teams_recovered.csv": [
        ["Year", "State_FIPS"],
        "Count",
        "high_school_teams_state.csv"
    ],
    "officials_state_recovered_corrected.csv": [
        ["Year", "State_FIPS"],
        "Officials",
        "officials_state.csv"
    ]
}

issues = []

for file, settings in datasets.items():

    keys = settings[0]
    metric = settings[1]
    output = settings[2]

    df = pd.read_csv(
        folder + file,
        dtype={"State_FIPS": str}
    )

    # Standardize original geography formatting
    df["Region"] = (
        df["Original_Geography"]
        .str.upper()
        .str.strip()
        .str.replace("_", " ")
    )

    records = []

    for group, rows in df.groupby(keys):

        fips = rows["State_FIPS"].iloc[0]

        valid = False

        # Regular state with one record
        if fips != "42" and len(rows) == 1:
            valid = True

        # Pennsylvania requires both regions
        elif fips == "42":

            regions = rows["Region"]

            east = regions.str.contains(
                r"\bE PA$|EASTERN PENNSYLVANIA$"
            ).sum()

            west = regions.str.contains(
                r"\bW PA$|WESTERN PENNSYLVANIA$"
            ).sum()

            if len(rows) == 2 and east == 1 and west == 1:
                valid = True

            # Allow an existing statewide Pennsylvania total
            elif len(rows) == 1:

                if regions.iloc[0] in ["PA", "PENNSYLVANIA"]:
                    valid = True

        # Save valid aggregated records
        if valid:

            record = rows[keys].iloc[0].to_dict()

            record[metric] = rows[metric].sum()

            record["Source_Records"] = len(rows)

            # Preserve team reconciliation information
            if "Table_Reconciles" in rows.columns:

                record["Table_Reconciles"] = (
                    rows["Table_Reconciles"]
                    .astype(str)
                    .str.lower()
                    .eq("true")
                    .all()
                )

            records.append(record)

        else:

            for index, row in rows.iterrows():

                issues.append({
                    "Dataset": file,
                    "Year": row["Year"],
                    "State_FIPS": fips,
                    "Region": row["Region"],
                    "Group": str(group),
                    "Value": row[metric],
                    "Issue": "Incomplete or overlapping records"
                })

    result = pd.DataFrame(records)

    result = result.merge(
        states,
        on="State_FIPS",
        how="left",
        validate="many_to_one"
    )

    result["Season"] = (
        result["Year"].astype(str) + "-" +
        (result["Year"] + 1).astype(str)
    )

    result.to_csv(
        "Data/Integrated/" + output,
        index=False
    )

    print("\n" + file)
    print("Original records:", len(df))
    print("Aggregated records:", len(result))
    print("Original total:", df[metric].sum())
    print("Aggregated total:", result[metric].sum())

    print("Duplicates:", result.duplicated(
        subset=keys
    ).sum())

    print("Saved:", output)

# Save questionable records for review
pd.DataFrame(
    issues,
    columns=[
        "Dataset", "Year", "State_FIPS",
        "Region", "Group", "Value", "Issue"
    ]
).to_csv(
    "Data/Integrated/aggregation_issues.csv",
    index=False
)

print("\nAGGREGATION FINISHED")
print("Source records requiring review:", len(issues))
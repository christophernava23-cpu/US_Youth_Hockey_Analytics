import pandas as pd

folder = "Data/USA_Hockey_Data_Collection/"

files = [
    "youth_hockey_gender_21_seasons.csv",
    "historical_state_totals.csv",
    "national_membership.csv",
    "junior_teams_recovered.csv",
    "high_school_teams_recovered.csv",
    "officials_state_recovered.csv",
    "district_membership_36_seasons.csv"
]

for file in files:

    df = pd.read_csv(folder + file)

    print("\n" + "=" * 70)
    print("FILE:", file)
    print("=" * 70)

    print("Total records:", len(df))
    print("Total columns:", len(df.columns))
    print("Duplicates:", df.duplicated().sum())

    print("\nCOLUMN NAMES")
    print(df.columns.to_list())

    print("\nDATA TYPES")
    print(df.dtypes)

    print("\nMISSING VALUES")
    print(df.isnull().sum())

    print("\nFIRST 3 RECORDS")
    print(df.head(3).to_string(index=False))
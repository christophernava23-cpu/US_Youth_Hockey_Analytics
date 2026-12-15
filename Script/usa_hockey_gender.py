import pandas as pd

# Read both datasets
players = pd.read_csv("Data/youth_players_combined.csv")
female = pd.read_csv("Data/female_players_combined.csv")

# Clean geographic labels
for df in [players, female]:

    df["District"] = df["District"].str.strip().str.upper()
    df["State"] = df["State"].str.strip().str.upper()

    df["State"] = df["State"].str.replace(".", "", regex=False)

# Select comparable age groups
players = players[players["Age_Group"] != "17-18"]

# Columns used to match records
keys = ["Source", "District", "State", "Age_Group"]

# Check for duplicate matching keys
print("Player duplicate keys:", players.duplicated(keys).sum())
print("Female duplicate keys:", female.duplicated(keys).sum())

# Merge both datasets
df = pd.merge(
    players,
    female,
    on=keys,
    how="outer",
    indicator=True,
    validate="one_to_one"
)

# Review matching results
print("\nMATCHING RESULTS")
print(df["_merge"].value_counts())

# Keep successfully matched records
df = df[df["_merge"] == "both"].copy()

# Calculate male registrations
df["Male_Players"] = df["Players"] - df["Female_Players"]

# Check for incorrect player counts
errors = df[df["Male_Players"] < 0]

print("\nNegative male counts:", len(errors))

if len(errors) > 0:
    print(errors.to_string(index=False))

# Remove invalid records for review
df = df[df["Male_Players"] >= 0]

# Select male records
male = df[keys + ["Male_Players"]].copy()

male = male.rename(columns={"Male_Players": "Players"})
male["Gender"] = "Male"

# Select female records
female = df[keys + ["Female_Players"]].copy()

female = female.rename(columns={"Female_Players": "Players"})
female["Gender"] = "Female"

# Combine male and female records
final = pd.concat([male, female], ignore_index=True)

# Validate the final dataset
print("\nDATA QUALITY CHECK")
print("Total observations:", len(final))
print("Missing values:", final.isnull().sum().sum())
print("Duplicates:", final.duplicated(keys + ["Gender"]).sum())
print("Total seasons:", final["Source"].nunique())

print("\nObservations by gender:")
print(final["Gender"].value_counts())

# Save gender dataset
final.to_csv("Data/youth_hockey_gender.csv", index=False)

print("\nCSV created!")
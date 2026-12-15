import pandas as pd

# Read all three female datasets
female = pd.read_csv("Data/female_players.csv")

recovered = pd.read_csv(
    "Data/female_players_recovered.csv"
)

visual = pd.read_csv(
    "Data/female_players_visual_recovery.csv"
)

# Combine original and recovered records
df = pd.concat([female, recovered], ignore_index=True)

# Clean geographic labels
df["District"] = df["District"].str.strip()
df["State"] = df["State"].str.strip()

# Identify unique records
keys = ["Source", "District", "State", "Age_Group"]

# Check conflicting records
conflicts = df.groupby(keys)["Female_Players"].nunique()

print("Conflicting records:", (conflicts > 1).sum())

# Remove overlapping records
df = df.drop_duplicates(subset=keys, keep="last")

# Replace the three incomplete reports
df = df[~df["Source"].isin(visual["Source"])]

# Add the visually verified reports
df = pd.concat([df, visual], ignore_index=True)

# Validate the dataset
print("\nDATA QUALITY CHECK")
print("Total observations:", len(df))
print("Missing values:", df.isnull().sum().sum())
print("Duplicates:", df.duplicated(subset=keys).sum())
print("Total seasons:", df["Source"].nunique())

# Save the combined dataset
df.to_csv("Data/female_players_combined.csv", index=False)

print("Combined female CSV created!")
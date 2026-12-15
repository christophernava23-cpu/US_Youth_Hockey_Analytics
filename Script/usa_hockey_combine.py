import pandas as pd

# Read both datasets
players = pd.read_csv("Data/youth_players.csv")
older = pd.read_csv("Data/youth_players_older.csv")

# Remove overlapping seasons
players = players[~players["Source"].isin(older["Source"])]

# Combine both datasets
df = pd.concat([players, older], ignore_index=True)

# Review records with missing states
print("Records being removed:")
print(df[df["State"].isnull()].to_string(index=False))

# Remove records without a state
df = df.dropna(subset=["State"])

# Validate the data
print("\nDATA QUALITY CHECK")
print("Total observations:", len(df))
print("Missing values:", df.isnull().sum().sum())
print("Duplicates:", df.duplicated().sum())
print("Total seasons:", df["Source"].nunique())

# Save the combined dataset
df.to_csv("Data/youth_players_combined.csv", index=False)

print("Combined CSV created!")
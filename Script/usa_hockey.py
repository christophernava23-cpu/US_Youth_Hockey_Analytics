import pdfplumber
import pandas as pd

data = []

# Open the PDF
with pdfplumber.open("Data/2025-26_Season_Annual_Meeting_Registration_Report.pdf") as pdf:

    page = pdf.pages[4]

    tables = page.extract_tables({
        "vertical_strategy": "text",
        "horizontal_strategy": "text"
    })

    # Extract and clean the rows
    for table in tables:
        for row in table:

            if len(row) != 11:
                continue

            if row[0] in ["District", "Total", "Canada", "", None]:
                continue

            try:
                numbers = []

                for value in row[2:]:
                    value = value.replace(",", "")
                    value = value.replace(" ", "")
                    numbers.append(int(value))

                data.append([row[0], row[1]] + numbers)

            except (ValueError, AttributeError):
                print("Skipped:", row)

# Name the columns
columns = [
    "District", "State", "Total", "19+",
    "17-18", "15-16", "13-14", "11-12",
    "9-10", "7-8", "6U"
]

# Create the dataframe
df = pd.DataFrame(data, columns=columns)

df["Season"] = "2025-2026"

# Validate the data
age_groups = columns[3:]

df["Calculated_Total"] = df[age_groups].sum(axis=1)

errors = df[df["Total"] != df["Calculated_Total"]]

print("Total records:", len(df))
print("Missing values:", df.isnull().sum().sum())
print("Duplicates:", df.duplicated().sum())
print("Incorrect totals:", len(errors))
print("Total players:", df["Total"].sum())

# Remove the validation column
df = df.drop(columns=["Calculated_Total"])

# Save the data
df.to_csv("Data/players_2025_2026.csv", index=False)

print("CSV created!")
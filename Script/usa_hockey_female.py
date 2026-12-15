import pdfplumber
import pandas as pd

inventory = pd.read_csv("Data/report_inventory.csv")

data = []
review = []

age_groups = [
    "15-16", "13-14", "11-12",
    "9-10", "7-8", "6U"
]

# Find female registration tables
for index, record in inventory.iterrows():

    description = str(record["Description"]).lower()

    if "female" not in description and "girls/women" not in description:
        continue

    if "district state total" not in description:
        continue

    file = record["File"]
    page_number = int(record["Page"])

    print("\nProcessing:", file)

    rows_added = 0
    errors = 0

    # Open the PDF
    with pdfplumber.open("Data/" + file) as pdf:

        page = pdf.pages[page_number - 1]

        tables = page.extract_tables({
            "vertical_strategy": "text",
            "horizontal_strategy": "text"
        })

        for table in tables:
            for row in table:

                if len(row) not in [11, 12]:
                    continue

                if row[0] in ["", None]:
                    continue

                if row[0].lower() in [
                    "district", "total", "totals", "canada"
                ]:
                    continue

                if row[1] in ["", None]:
                    continue

                try:
                    numbers = []

                    # Clean numerical values
                    for value in row[2:]:

                        value = value.replace(",", "")
                        value = value.replace(" ", "")

                        if value == "-":
                            value = "0"

                        numbers.append(int(value))

                    # Validate registration total
                    if numbers[0] != sum(numbers[1:]):
                        errors += 1
                        continue

                    # Select six comparable youth groups
                    youth = numbers[-6:]

                    for i in range(6):

                        data.append([
                            file,
                            row[0],
                            row[1],
                            age_groups[i],
                            youth[i]
                        ])

                    rows_added += 1

                except (ValueError, AttributeError):
                    errors += 1

    review.append([
        file,
        page_number,
        rows_added,
        errors
    ])

    print("Geographic rows:", rows_added)
    print("Errors:", errors)

# Create the female dataset
df = pd.DataFrame(data, columns=[
    "Source", "District", "State",
    "Age_Group", "Female_Players"
])

# Create the quality report
quality = pd.DataFrame(review, columns=[
    "File", "Page", "Geographic_Rows", "Errors"
])

# Save the CSV files
df.to_csv("Data/female_players.csv", index=False)

quality.to_csv("Data/female_extraction_review.csv", index=False)

# Check the results
print("\nEXTRACTION SUMMARY")
print("Reports processed:", len(quality))
print("Total observations:", len(df))
print("Missing values:", df.isnull().sum().sum())
print("Duplicates:", df.duplicated().sum())

print("CSV files created!")
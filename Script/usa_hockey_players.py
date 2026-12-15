import pdfplumber
import pandas as pd

inventory = pd.read_csv("Data/report_inventory.csv")

data = []
review = []

age_groups = [
    "17-18", "15-16", "13-14",
    "11-12", "9-10", "7-8", "6U"
]

# Find the player registration pages
for index, record in inventory.iterrows():

    description = str(record["Description"]).lower()

    if "players by district" not in description:
        continue

    if "district state total" not in description:
        continue

    if "female" in description or "girls" in description:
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

        # Read each row
        for table in tables:
            for row in table:

                if len(row) not in [11, 12]:
                    continue

                if row[0] in [
                    "District", "Total", "Totals",
                    "Canada", "", None
                ]:
                    continue

                try:
                    numbers = []

                    # Clean the numbers
                    for value in row[2:]:

                        value = value.replace(",", "")
                        value = value.replace(" ", "")

                        numbers.append(int(value))

                    # Check the total
                    if numbers[0] != sum(numbers[1:]):
                        errors += 1
                        continue

                    # Select the youth age groups
                    youth = numbers[-7:]

                    for i in range(7):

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

# Create the player dataset
df = pd.DataFrame(data, columns=[
    "Source", "District", "State",
    "Age_Group", "Players"
])

# Create the quality report
quality = pd.DataFrame(review, columns=[
    "File", "Page", "Geographic_Rows", "Errors"
])

# Save both datasets
df.to_csv("Data/youth_players.csv", index=False)

quality.to_csv("Data/extraction_review.csv", index=False)

print("\nEXTRACTION SUMMARY")
print("Reports processed:", len(quality))
print("Total observations:", len(df))
print("Duplicates:", df.duplicated().sum())
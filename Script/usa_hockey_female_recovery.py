import pdfplumber
import pandas as pd

files = {
    "0607_final.pdf": 11,
    "22-23_Final_Registration_Report.pdf": 7,
    "2025-26_Season_Annual_Meeting_Registration_Report.pdf": 6
}

age_groups = [
    "15-16", "13-14", "11-12",
    "9-10", "7-8", "6U"
]

data = []

for file in files:

    print("\nProcessing:", file)

    rows_added = 0
    errors = 0

    with pdfplumber.open("Data/" + file) as pdf:

        page = pdf.pages[files[file] - 1]

        # Use raw text for the 2006-2007 report
        if file == "0607_final.pdf":

            text = page.extract_text()

            for line in text.splitlines():

                words = line.split()

                if len(words) == 0:
                    continue

                if words[0].lower() in [
                    "total", "totals", "canada"
                ]:
                    continue

                names = []
                numbers = []

                for word in words:

                    word = word.replace(",", "")

                    if word.isdigit():
                        numbers.append(int(word))
                    else:
                        names.append(word)

                if len(numbers) != 10:
                    continue

                if len(names) < 2:
                    continue

                if numbers[0] != sum(numbers[1:]):
                    errors += 1
                    continue

                state = names[-1]
                district = " ".join(names[:-1])

                # Fix Pennsylvania
                if state == "PA":
                    state = " ".join(names[-2:])
                    district = " ".join(names[:-2])

                youth = numbers[-6:]

                for i in range(6):

                    data.append([
                        file,
                        district,
                        state,
                        age_groups[i],
                        youth[i]
                    ])

                rows_added += 1

        # Use table extraction for newer reports
        else:

            tables = page.extract_tables({
                "vertical_strategy": "text",
                "horizontal_strategy": "text"
            })

            for table in tables:
                for row in table:

                    if len(row) < 3:
                        continue

                    if row[0] in ["", None]:
                        continue

                    if row[1] in ["", None]:
                        continue

                    if row[0].lower() in [
                        "district", "total",
                        "totals", "canada"
                    ]:
                        continue

                    numbers = []

                    try:

                        # Remove extra empty cells
                        for value in row[2:]:

                            if value in ["", None]:
                                continue

                            value = value.replace(",", "")
                            value = value.replace(" ", "")

                            numbers.append(int(value))

                        # Check expected number of values
                        if file == "22-23_Final_Registration_Report.pdf":
                            expected = 10
                        else:
                            expected = 9

                        if len(numbers) != expected:
                            errors += 1
                            continue

                        # Validate the total
                        if numbers[0] != sum(numbers[1:]):
                            errors += 1
                            continue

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

                    except ValueError:

                        errors += 1

    print("Geographic rows:", rows_added)
    print("Errors:", errors)

# Create dataframe
df = pd.DataFrame(data, columns=[
    "Source", "District", "State",
    "Age_Group", "Female_Players"
])

# Save recovered data
df.to_csv("Data/female_players_recovered.csv", index=False)

# Validate results
print("\nRECOVERY SUMMARY")
print("Total observations:", len(df))
print("Missing values:", df.isnull().sum().sum())
print("Duplicates:", df.duplicated().sum())

print("CSV created!")
import pdfplumber
import pandas as pd

# PDF files and their page numbers
files = {
    "0607_final.pdf": 10,
    "0809_Final_Reportb.pdf": 10,
    "09-10_FINAL_REPORT_BOOK.pdf": 10,
    "2010-11_Final_Report.pdf": 6,
    "11-12_Final_Reports.pdf": 6,
    "2016-17_Final_Report.pdf": 6
}

age_groups = [
    "17-18", "15-16", "13-14",
    "11-12", "9-10", "7-8", "6U"
]

data = []

# Read each PDF
for file in files:

    print("\nProcessing:", file)

    rows_added = 0
    errors = 0

    with pdfplumber.open("Data/" + file) as pdf:

        page = pdf.pages[files[file] - 1]
        text = page.extract_text()

        for line in text.splitlines():

            words = line.split()

            if len(words) == 0:
                continue

            if words[0] in ["Total", "Totals", "Canada"]:
                continue

            names = []
            numbers = []

            # Separate names and numbers
            for word in words:

                word = word.replace(",", "")

                if word.isdigit():
                    numbers.append(int(word))
                else:
                    names.append(word)

            # Check the number of columns
            if len(numbers) not in [9, 10]:
                continue

            # Validate the total
            if numbers[0] != sum(numbers[1:]):
                errors += 1
                print("Incorrect total:", line)
                continue

            # Separate district and state
            state = names[-1]
            district = " ".join(names[:-1])

            # Fix Pennsylvania
            if state == "PA":
                state = " ".join(names[-2:])
                district = " ".join(names[:-2])

            # Select the youth age groups
            youth = numbers[-7:]

            for i in range(7):

                data.append([
                    file,
                    district,
                    state,
                    age_groups[i],
                    youth[i]
                ])

            rows_added += 1

    print("Geographic rows:", rows_added)
    print("Errors:", errors)

# Create the dataframe
df = pd.DataFrame(data, columns=[
    "Source", "District", "State",
    "Age_Group", "Players"
])

# Save the CSV
df.to_csv("Data/youth_players_older.csv", index=False)

print("\nTotal observations:", len(df))
print("Duplicates:", df.duplicated().sum())
print("CSV created!")
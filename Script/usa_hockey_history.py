import pdfplumber
import pandas as pd
from pathlib import Path

data = []

# Find all PDF files
files = Path("Data").glob("*.pdf")

# Read each PDF
for file in files:

    print("Reading:", file.name)

    with pdfplumber.open(file) as pdf:

        page_number = 1

        for page in pdf.pages:

            text = page.extract_text() or ""
            lines = text.splitlines()

            description = " | ".join(lines[:5])

            data.append([
                file.name,
                page_number,
                description
            ])

            page_number += 1

# Create the dataframe
df = pd.DataFrame(data, columns=[
    "File", "Page", "Description"
])

# Save the inventory
df.to_csv("Data/report_inventory.csv", index=False)

print("Total PDF files:", df["File"].nunique())
print("Total pages:", len(df))
print("Inventory created!")
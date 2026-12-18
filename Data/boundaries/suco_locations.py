
import json
import csv

# Read JSON file
with open("Data/boundaries/all-suco.json", encoding="utf-8") as f:
    data = json.load(f)

# Get Suco data
suco_data = data["entities"]

# CSV columns
columns = [
    "id",
    "name_en",
    "name_local",
    "slug",
    "lat",
    "lon",
    "parent_id",
    "parent_name_en",
    "parent_name_local"
]

# Create CSV file
with open(
    "Data/boundaries/suco_locations.csv",
    "w",
    newline="",
    encoding="utf-8-sig"
) as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    writer.writerows(suco_data)

# Display results
print("Successfully created Suco locations!")
print("Total Suco:", len(suco_data))

print("\nFirst 10 Suco:")

for suco in suco_data[:10]:
    print(suco["name_en"], suco["lat"], suco["lon"])


from pathlib import Path
import pandas as pd

# ==================================================
# PHASE 4: DATA INSPECTION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "superalloy_fatigue_raw.xlsx"

if not DATA_PATH.is_file():
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

# 1. Import the experimental dataset

df = pd.read_excel(
    DATA_PATH,
    sheet_name="Summary of LCF and TMF Data",
    header=5,
    engine="openpyxl"
)

print("=" * 60)
print("PHASE 4: DATA INSPECTION")
print("=" * 60)

# 2. Dataset dimensions

print("\nDATASET DIMENSIONS")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

# 3. Column names

print("\nCOLUMN NAMES")
print("-" * 60)

for number, column in enumerate(df.columns, start=1):
    print(f"{number}. {column}")

# 4. First and last observations

print("\nFIRST FIVE OBSERVATIONS")
print(df.head().to_string())

print("\nLAST FIVE OBSERVATIONS")
print(df.tail().to_string())

# 5. Dataset information

print("\nDATASET INFORMATION")
df.info()

print("\nDATA TYPES")
print(df.dtypes)

# 6. Crystal structure distribution

print("\nCRYSTAL STRUCTURE DISTRIBUTION")
print(df["SX or DS?"].value_counts())

print("\nCRYSTAL STRUCTURE PERCENTAGES")
print(
    df["SX or DS?"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

# 7. Control mode

print("\nCONTROL MODE DISTRIBUTION")
print(df["Control Mode"].value_counts())

# 8. Fatigue test type

print("\nFATIGUE TEST TYPE DISTRIBUTION")
print(df["Test Type"].value_counts())

# 9. TMF cycle type

print("\nTMF CYCLE TYPE DISTRIBUTION")
print(df["TMF Cycle Type"].value_counts(dropna=False))

# 10. Material distribution

print("\nMATERIAL DISTRIBUTION")
print(df["Material"].value_counts())

print("\nNUMBER OF UNIQUE MATERIALS")
print(df["Material"].nunique())

print("\n" + "=" * 60)
print("DATA INSPECTION COMPLETED SUCCESSFULLY")
print("=" * 60)


from pathlib import Path
import pandas as pd

# 1. Locate the project and dataset
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "superalloy_fatigue_raw.xlsx"

print("=" * 60)
print("PHASE 3: DATA IMPORTING")
print("=" * 60)

print("\nProject folder:")
print(PROJECT_ROOT)

print("\nDataset location:")
print(DATA_PATH)

print("\nDoes the dataset exist?")
print(DATA_PATH.exists())

# 2. Open the Excel workbook
workbook = pd.ExcelFile(DATA_PATH, engine="openpyxl")

print("\nAvailable worksheets:")
print(workbook.sheet_names)

# 3. Read the original worksheet
raw_df = pd.read_excel(
    workbook,
    sheet_name=0,
    header=None
)

# 4. Inspect the raw worksheet
print("\nRaw worksheet dimensions:")
print(raw_df.shape)

print("\nFirst 10 rows and 8 columns:")
print(raw_df.iloc[:10, :8].to_string())

print("\n" + "=" * 60)
print("DATA IMPORT COMPLETED SUCCESSFULLY")
print("=" * 60)

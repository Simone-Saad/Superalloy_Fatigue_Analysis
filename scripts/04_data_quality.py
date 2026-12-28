from pathlib import Path
import pandas as pd
import numpy as np
import sys

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "superalloy_fatigue_raw.xlsx"

OUTPUT_DIR = PROJECT_ROOT / "outputs" / "tables"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_excel(
    DATA_PATH,
    sheet_name="Summary of LCF and TMF Data",
    header=5,
    engine="openpyxl"
)

print("=" * 60)
print("PHASE 5: DATA QUALITY ASSESSMENT")
print("=" * 60)

missing_report = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": df.dtypes.astype(str).values,
    "Total_Records": len(df),
    "Non_Missing": df.notna().sum().values,
    "Missing_Count": df.isna().sum().values,
    "Missing_Percentage": (
        df.isna().mean() * 100
    ).round(2).values
})

missing_report = missing_report.sort_values(
    "Missing_Percentage",
    ascending=False
)

print("\nMISSING VALUE REPORT")
print(missing_report.to_string(index=False))

missing_report.to_csv(
    OUTPUT_DIR / "missing_value_report.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nDUPLICATE ANALYSIS")

duplicate_count = df.duplicated().sum()

print("Exact duplicate rows:", duplicate_count)

duplicates = df[df.duplicated(keep=False)]

duplicates.to_csv(
    OUTPUT_DIR / "duplicate_records.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFATIGUE LIFE VALIDATION")

numeric_cycles = pd.to_numeric(
    df["Cycles to Failure"],
    errors="coerce"
)

invalid_cycles = (
    df["Cycles to Failure"].notna()
    & numeric_cycles.isna()
)

print("Invalid numerical entries:", invalid_cycles.sum())

invalid_records = df.loc[
    invalid_cycles,
    [
        "Material",
        "SX or DS?",
        "Test Type",
        "Cycles to Failure",
        "Other Notes",
        "Reference"
    ]
].copy()

invalid_records.insert(
    0,
    "Excel_Row",
    invalid_records.index + 7
)

print(invalid_records.to_string(index=False))

invalid_records.to_csv(
    OUTPUT_DIR / "invalid_fatigue_life.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nRUNOUT ANALYSIS")

print(df["Runout?"].value_counts(dropna=False))

runout_records = df.loc[
    df["Runout?"].notna(),
    [
        "Material",
        "SX or DS?",
        "Control Mode",
        "Test Type",
        "Cycles to Failure",
        "Runout?"
    ]
].copy()

runout_records.insert(
    0,
    "Excel_Row",
    runout_records.index + 7
)

print(runout_records.to_string(index=False))

runout_records.to_csv(
    OUTPUT_DIR / "runout_records.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nLOGICAL CONSISTENCY CHECKS")

temp_max = df.iloc[:, 11]
temp_min = df.iloc[:, 12]

checks = {
    "Maximum temperature below minimum":
        temp_max < temp_min,

    "Isothermal test with changing temperature":
        (df["Test Type"] == "IF") &
        (temp_max != temp_min),

    "TMF test without changing temperature":
        (df["Test Type"] == "TMF") &
        (temp_max == temp_min),

    "Zero or negative mechanical strain range":
        df["Mech. Strain Range (%)"] <= 0,

    "Zero or negative fatigue life":
        numeric_cycles <= 0,

    "TMF test without phase information":
        (df["Test Type"] == "TMF") &
        df["TMF Cycle Type"].isna(),

    "Unexpected crystal structure":
        ~df["SX or DS?"].isin(["SX", "DS"])
}

consistency_report = pd.DataFrame({
    "Quality_Check": list(checks.keys()),
    "Flagged_Records": [
        mask.sum() for mask in checks.values()
    ]
})

print(consistency_report.to_string(index=False))

consistency_report.to_csv(
    OUTPUT_DIR / "consistency_report.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nCRYSTAL STRUCTURE VS TEST TYPE")

structure_test = pd.crosstab(
    df["SX or DS?"],
    df["Test Type"],
    margins=True
)

print(structure_test)

structure_test.to_csv(
    OUTPUT_DIR / "structure_test_distribution.csv"
)

print("\nMATERIAL VS CRYSTAL STRUCTURE")

material_structure = pd.crosstab(
    df["Material"],
    df["SX or DS?"]
)

print(material_structure)

material_structure.to_csv(
    OUTPUT_DIR / "material_structure_distribution.csv",
    encoding="utf-8-sig"
)

print("\n" + "=" * 60)
print("DATA QUALITY ASSESSMENT COMPLETED")
print("=" * 60)

print("\nReports saved in:")
print(OUTPUT_DIR)


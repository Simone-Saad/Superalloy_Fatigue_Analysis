from pathlib import Path
import pandas as pd
import numpy as np
import sys

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_ROOT / "data" / "raw"
    / "superalloy_fatigue_raw.xlsx"
)

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "tables"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_excel(
    DATA_PATH,
    sheet_name="Summary of LCF and TMF Data",
    header=5,
    engine="openpyxl"
)

print("=" * 60)
print("PHASE 6: DATA CLEANING")
print("=" * 60)

print("\nOriginal dataset dimensions:", df.shape)

original_columns = df.columns.tolist()

standardized_columns = [
    "slide_number",
    "material",
    "crystal_structure",
    "loading_direction",
    "special_notes",
    "control_mode",
    "test_type",
    "tmf_cycle_type",
    "dwell_type",
    "temperature_strain_phase_factor",
    "scaled_phase_factor",
    "temperature_max_c",
    "temperature_min_c",
    "mechanical_strain_range_pct",
    "stress_max_mpa",
    "stress_min_mpa",
    "strain_ratio",
    "force_ratio",
    "strain_rate_per_s",
    "cyclic_frequency_hz",
    "tensile_dwell_min",
    "tensile_end_stress_mpa",
    "compressive_dwell_min",
    "compressive_end_stress_mpa",
    "cycles_to_failure",
    "log10_cycles_to_failure",
    "runout",
    "failure_criterion",
    "other_notes",
    "reference"
]

assert len(df.columns) == len(standardized_columns)

column_mapping = pd.DataFrame({
    "Original_Column": original_columns,
    "Standardized_Column": standardized_columns
})

df.columns = standardized_columns

column_mapping.to_csv(
    OUTPUT_DIR / "column_mapping.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nColumn names standardized successfully.")

df.insert(
    0,
    "experiment_id",
    [f"EXP_{i:04d}" for i in range(1, len(df) + 1)]
)

df.insert(
    1,
    "excel_row",
    df.index + 7
)

print("\nEXPERIMENT IDENTIFIERS")

print(
    df[
        ["experiment_id", "excel_row", "material"]
    ].head().to_string(index=False)
)

text_columns = [
    "material",
    "crystal_structure",
    "loading_direction",
    "special_notes",
    "control_mode",
    "test_type",
    "tmf_cycle_type",
    "dwell_type",
    "failure_criterion",
    "other_notes",
    "reference"
]

for column in text_columns:
    df[column] = (
        df[column]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

print("\nText variables standardized.")

df["cycles_to_failure_original"] = (
    df["cycles_to_failure"].copy()
)

df["cycles_to_failure"] = pd.to_numeric(
    df["cycles_to_failure"],
    errors="coerce"
)

df["invalid_fatigue_life"] = (
    df["cycles_to_failure"].isna()
    | ~np.isfinite(df["cycles_to_failure"])
    | (df["cycles_to_failure"] <= 0)
)

print("\nFATIGUE LIFE CLEANING")

print(
    "Invalid fatigue-life observations:",
    df["invalid_fatigue_life"].sum()
)

df["tensile_dwell_min"] = (
    df["tensile_dwell_min"].fillna(0)
)

df["compressive_dwell_min"] = (
    df["compressive_dwell_min"].fillna(0)
)

df["dwell_type"] = df["dwell_type"].fillna("None")

print("\nDWELL INFORMATION")

print(
    df["dwell_type"].value_counts()
)

df.loc[
    (df["test_type"] == "IF")
    & df["tmf_cycle_type"].isna(),
    "tmf_cycle_type"
] = "Not applicable"

print("\nTMF CYCLE TYPE")

print(
    df["tmf_cycle_type"].value_counts(
        dropna=False
    )
)

df["runout_original"] = df["runout"].copy()

df["runout"] = (
    df["runout_original"]
    .astype("string")
    .str.strip()
    .str.lower()
    .eq("runout")
    .fillna(False)
)

print("\nRUNOUT DISTRIBUTION")
print(df["runout"].value_counts())

df["force_controlled"] = (
    df["control_mode"] == "force-controlled"
)

print("\nCONTROL MODE VALIDATION")

print(
    "Force-controlled observations:",
    df["force_controlled"].sum()
)

def get_exclusion_reason(row):

    reasons = []

    if row["invalid_fatigue_life"]:
        reasons.append("Invalid fatigue life")

    if row["runout"]:
        reasons.append("Runout experiment")

    if row["force_controlled"]:
        reasons.append("Force-controlled experiment")

    return "; ".join(reasons)


df["exclusion_reason"] = df.apply(
    get_exclusion_reason,
    axis=1
)

df["included_primary"] = (
    df["exclusion_reason"] == ""
)

print("\nEXCLUSION REASONS")

print(
    df["exclusion_reason"]
    .replace("", "Included")
    .value_counts()
)

complete_cleaned = df.copy()

primary_analysis = df.loc[
    df["included_primary"]
].copy()

excluded_primary = df.loc[
    ~df["included_primary"]
].copy()

print("\nFINAL DATASET DIMENSIONS")

print(
    "Complete cleaned dataset:",
    complete_cleaned.shape
)

print(
    "Primary analysis dataset:",
    primary_analysis.shape
)

print(
    "Excluded observations:",
    excluded_primary.shape
)

assert (
    len(primary_analysis)
    + len(excluded_primary)
    == len(complete_cleaned)
)

assert primary_analysis[
    "experiment_id"
].is_unique

assert primary_analysis[
    "cycles_to_failure"
].notna().all()

assert not primary_analysis["runout"].any()

assert (
    primary_analysis["control_mode"]
    == "strain-controlled"
).all()

complete_cleaned.to_csv(
    PROCESSED_DIR / "complete_cleaned.csv",
    index=False,
    encoding="utf-8-sig"
)

primary_analysis.to_csv(
    PROCESSED_DIR / "primary_analysis.csv",
    index=False,
    encoding="utf-8-sig"
)

excluded_primary.to_csv(
    PROCESSED_DIR / "excluded_primary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nAll cleaned datasets saved successfully.")

print("\nPRIMARY DATASET: CRYSTAL STRUCTURE")

print(
    primary_analysis[
        "crystal_structure"
    ].value_counts()
)

print("\nPRIMARY DATASET: TEST TYPE")

print(
    pd.crosstab(
        primary_analysis["crystal_structure"],
        primary_analysis["test_type"],
        margins=True
    )
)

print("\nEXCLUDED RECORDS")

print(
    excluded_primary[
        [
            "experiment_id",
            "excel_row",
            "material",
            "crystal_structure",
            "exclusion_reason"
        ]
    ].to_string(index=False)
)

print("\n" + "=" * 60)
print("DATA CLEANING COMPLETED SUCCESSFULLY")
print("=" * 60)


from pathlib import Path
import pandas as pd
import numpy as np
import sys

sys.stdout.reconfigure(encoding="utf-8")

# ==================================================
# PHASE 7: FEATURE ENGINEERING
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "tables"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DATA_PATH = PROCESSED_DIR / "primary_analysis.csv"

# 1. Load the cleaned primary dataset

df = pd.read_csv(
    DATA_PATH,
    encoding="utf-8-sig",
    keep_default_na=False,
    na_values=[""]
)

print("=" * 60)
print("PHASE 7: FEATURE ENGINEERING")
print("=" * 60)

print("\nInput dataset dimensions:", df.shape)

# 2. Temperature range

df["temperature_range_c"] = (
    df["temperature_max_c"]
    - df["temperature_min_c"]
)

# 3. Temperature midpoint

df["temperature_mean_c"] = (
    df["temperature_max_c"]
    + df["temperature_min_c"]
) / 2

# 4. Total dwell duration

df["total_dwell_min"] = (
    df["tensile_dwell_min"]
    + df["compressive_dwell_min"]
)

# 5. Dwell indicator

df["has_dwell"] = (
    df["total_dwell_min"] > 0
)

# 6. Mechanical strain amplitude

df["strain_amplitude_pct"] = (
    df["mechanical_strain_range_pct"] / 2
)

# 7. Combined fatigue category

df["fatigue_category"] = np.select(
    [
        df["test_type"] == "IF",

        (df["test_type"] == "TMF")
        & (df["tmf_cycle_type"] == "IP"),

        (df["test_type"] == "TMF")
        & (df["tmf_cycle_type"] == "OP")
    ],
    [
        "IF",
        "TMF-IP",
        "TMF-OP"
    ],
    default="Unknown"
)

# 8. Logarithmic fatigue life

df["log10_fatigue_life"] = np.log10(
    df["cycles_to_failure"]
)

# 9. Cycle duration

frequency = df["cyclic_frequency_hz"]

df["cycle_duration_s"] = (
    1 / frequency.where(frequency > 0)
)

# 10. Validate the original logarithmic values

log_difference = (
    df["log10_fatigue_life"]
    - df["log10_cycles_to_failure"]
).abs()

print("\nLOGARITHMIC VALIDATION")

print(
    "Maximum absolute difference:",
    log_difference.max()
)

print(
    "Differences above tolerance:",
    (log_difference > 0.00001).sum()
)

# 11. Inspect fatigue categories

print("\nFATIGUE CATEGORY DISTRIBUTION")

print(df["fatigue_category"].value_counts())

print("\nFATIGUE CATEGORY BY CRYSTAL STRUCTURE")

category_distribution = pd.crosstab(
    df["crystal_structure"],
    df["fatigue_category"],
    margins=True
)

print(category_distribution)

category_distribution.to_csv(
    OUTPUT_DIR / "fatigue_category_distribution.csv",
    encoding="utf-8-sig"
)

# 12. Inspect dwell distribution

print("\nDWELL DISTRIBUTION")

print(df["has_dwell"].value_counts())

# 13. Summary of engineered variables

new_features = [
    "temperature_range_c",
    "temperature_mean_c",
    "total_dwell_min",
    "has_dwell",
    "strain_amplitude_pct",
    "fatigue_category",
    "log10_fatigue_life",
    "cycle_duration_s"
]

numeric_features = [
    "temperature_range_c",
    "temperature_mean_c",
    "total_dwell_min",
    "strain_amplitude_pct",
    "log10_fatigue_life",
    "cycle_duration_s"
]

feature_summary = df[numeric_features].describe().T

print("\nENGINEERED FEATURE SUMMARY")

print(feature_summary.round(4).to_string())

feature_summary.to_csv(
    OUTPUT_DIR / "engineered_feature_summary.csv",
    encoding="utf-8-sig"
)

# 14. Preview engineered dataset

print("\nFIRST FIVE ENGINEERED OBSERVATIONS")

print(
    df[
        ["experiment_id", "material"] + new_features
    ].head().to_string(index=False)
)

# 15. Final validation

assert len(df) == 439

assert df["experiment_id"].is_unique

assert (df["temperature_range_c"] >= 0).all()

assert (df["total_dwell_min"] >= 0).all()

assert (df["cycles_to_failure"] > 0).all()

assert (df["fatigue_category"] != "Unknown").all()

assert np.isfinite(df["log10_fatigue_life"]).all()

assert df["cycle_duration_s"].notna().all()

# 16. Save analytical dataset

FINAL_PATH = PROCESSED_DIR / "analysis_ready.csv"

df.to_csv(
    FINAL_PATH,
    index=False,
    encoding="utf-8-sig"
)

print("\nFINAL DATASET DIMENSIONS")

print("Rows:", df.shape[0])
print("Columns:", df.shape[1])
print("New features:", len(new_features))

print("\nDataset saved to:")
print(FINAL_PATH)

print("\n" + "=" * 60)
print("FEATURE ENGINEERING COMPLETED SUCCESSFULLY")
print("=" * 60)

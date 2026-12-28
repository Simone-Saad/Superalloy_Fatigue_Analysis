
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import spearmanr
import sys

sys.stdout.reconfigure(encoding="utf-8")

# ==================================================
# PHASE 8: EXPLORATORY DATA ANALYSIS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed"
    / "analysis_ready.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "outputs" / "tables"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    DATA_PATH,
    encoding="utf-8-sig",
    keep_default_na=False,
    na_values=[""]
)

assert len(df) == 439
assert df["experiment_id"].is_unique

print("=" * 60)
print("PHASE 8: EXPLORATORY DATA ANALYSIS")
print("=" * 60)

print("\nDataset dimensions:", df.shape)

# ==================================================
# Q1: OVERALL FATIGUE PERFORMANCE
# ==================================================

overall_statistics = (
    df.groupby("crystal_structure")
    ["cycles_to_failure"]
    .agg(
        count="count",
        mean="mean",
        median="median",
        std="std",
        minimum="min",
        q1=lambda x: x.quantile(0.25),
        q3=lambda x: x.quantile(0.75),
        maximum="max"
    )
)

overall_statistics["iqr"] = (
    overall_statistics["q3"]
    - overall_statistics["q1"]
)

print("\nQ1: OVERALL FATIGUE LIFE STATISTICS")
print(overall_statistics.round(2).to_string())

overall_statistics.to_csv(
    OUTPUT_DIR / "overall_fatigue_statistics.csv",
    encoding="utf-8-sig"
)

sx_median = overall_statistics.loc["SX", "median"]
ds_median = overall_statistics.loc["DS", "median"]

median_ratio = sx_median / ds_median

print("\nSX median fatigue life:", sx_median)
print("DS median fatigue life:", ds_median)
print("SX/DS median ratio:", round(median_ratio, 3))

# ==================================================
# Q2: STRAIN VS FATIGUE LIFE
# Q3: TEMPERATURE VS FATIGUE LIFE
# ==================================================

correlation_results = []

predictors = [
    "mechanical_strain_range_pct",
    "temperature_max_c"
]

for structure, group in df.groupby("crystal_structure"):

    for variable in predictors:

        rho, p_value = spearmanr(
            group[variable],
            group["cycles_to_failure"]
        )

        correlation_results.append({
            "crystal_structure": structure,
            "fatigue_category": "All",
            "variable": variable,
            "observations": len(group),
            "spearman_rho": rho,
            "p_value": p_value
        })

# Correlations within individual fatigue categories

for (structure, category), group in df.groupby(
    ["crystal_structure", "fatigue_category"]
):

    for variable in predictors:

        rho, p_value = spearmanr(
            group[variable],
            group["cycles_to_failure"]
        )

        correlation_results.append({
            "crystal_structure": structure,
            "fatigue_category": category,
            "variable": variable,
            "observations": len(group),
            "spearman_rho": rho,
            "p_value": p_value
        })

correlation_table = pd.DataFrame(
    correlation_results
)

print("\nQ2 AND Q3: SPEARMAN CORRELATIONS")

print(
    correlation_table.round(4)
    .to_string(index=False)
)

correlation_table.to_csv(
    OUTPUT_DIR / "spearman_correlations.csv",
    index=False,
    encoding="utf-8-sig"
)

# ==================================================
# Q4: FATIGUE TEST CATEGORY COMPARISON
# ==================================================

subgroup_statistics = (
    df.groupby(
        ["fatigue_category", "crystal_structure"]
    )
    .agg(
        observations=("cycles_to_failure", "size"),
        mean_life=("cycles_to_failure", "mean"),
        median_life=("cycles_to_failure", "median"),
        q1_life=(
            "cycles_to_failure",
            lambda x: x.quantile(0.25)
        ),
        q3_life=(
            "cycles_to_failure",
            lambda x: x.quantile(0.75)
        ),
        median_strain=(
            "mechanical_strain_range_pct", "median"
        ),
        median_max_temperature=(
            "temperature_max_c", "median"
        ),
        median_dwell=(
            "total_dwell_min", "median"
        )
    )
    .reset_index()
)

print("\nQ4: FATIGUE CATEGORY STATISTICS")

print(
    subgroup_statistics.round(3)
    .to_string(index=False)
)

subgroup_statistics.to_csv(
    OUTPUT_DIR / "subgroup_statistics.csv",
    index=False,
    encoding="utf-8-sig"
)

median_comparison = subgroup_statistics.pivot(
    index="fatigue_category",
    columns="crystal_structure",
    values="median_life"
)

median_comparison["SX_DS_ratio"] = (
    median_comparison["SX"]
    / median_comparison["DS"]
)

print("\nMEDIAN FATIGUE LIFE COMPARISON")

print(
    median_comparison.round(3)
    .to_string()
)

median_comparison.to_csv(
    OUTPUT_DIR / "median_fatigue_comparison.csv",
    encoding="utf-8-sig"
)

# ==================================================
# Q5: EXPERIMENTAL CONDITION COVERAGE
# ==================================================

coverage = (
    df.groupby(
        ["fatigue_category", "crystal_structure"]
    )
    .agg(
        observations=("experiment_id", "size"),
        unique_materials=("material", "nunique"),
        unique_references=("reference", "nunique"),
        minimum_temperature=(
            "temperature_max_c", "min"
        ),
        maximum_temperature=(
            "temperature_max_c", "max"
        ),
        minimum_strain=(
            "mechanical_strain_range_pct", "min"
        ),
        maximum_strain=(
            "mechanical_strain_range_pct", "max"
        )
    )
    .reset_index()
)

print("\nQ5: EXPERIMENTAL CONDITION COVERAGE")

print(coverage.to_string(index=False))

coverage.to_csv(
    OUTPUT_DIR / "experimental_coverage.csv",
    index=False,
    encoding="utf-8-sig"
)

# ==================================================
# EXACT CONDITION OVERLAP
# ==================================================

condition_columns = [
    "fatigue_category",
    "temperature_max_c",
    "temperature_min_c",
    "mechanical_strain_range_pct"
]

condition_counts = (
    df.groupby(condition_columns)
    ["crystal_structure"]
    .nunique()
    .reset_index(name="structure_count")
)

shared_conditions = condition_counts.loc[
    condition_counts["structure_count"] == 2
]

matched_records = df.merge(
    shared_conditions[condition_columns],
    on=condition_columns,
    how="inner"
)

print("\nEXACT CONDITION OVERLAP")

print(
    "Shared experimental condition groups:",
    len(shared_conditions)
)

print(
    "Observations in shared groups:",
    len(matched_records)
)

shared_conditions.to_csv(
    OUTPUT_DIR / "shared_conditions.csv",
    index=False,
    encoding="utf-8-sig"
)

matched_records.to_csv(
    OUTPUT_DIR / "matched_condition_records.csv",
    index=False,
    encoding="utf-8-sig"
)

# ==================================================
# REFERENCE REPRESENTATION
# ==================================================

reference_coverage = (
    df.groupby("reference")
    ["crystal_structure"]
    .nunique()
)

print("\nREFERENCE REPRESENTATION")

print("Unique references:", len(reference_coverage))

print(
    "References containing both structures:",
    (reference_coverage == 2).sum()
)

# ==================================================
# EXTREME FATIGUE LIFE OBSERVATIONS
# ==================================================

extreme_columns = [
    "experiment_id",
    "excel_row",
    "material",
    "crystal_structure",
    "fatigue_category",
    "mechanical_strain_range_pct",
    "temperature_max_c",
    "cycles_to_failure"
]

print("\nFIVE LOWEST FATIGUE LIFE OBSERVATIONS")

print(
    df.nsmallest(5, "cycles_to_failure")
    [extreme_columns].to_string(index=False)
)

print("\nFIVE HIGHEST FATIGUE LIFE OBSERVATIONS")

print(
    df.nlargest(5, "cycles_to_failure")
    [extreme_columns].to_string(index=False)
)

print("\n" + "=" * 60)
print("EXPLORATORY DATA ANALYSIS COMPLETED")
print("=" * 60)

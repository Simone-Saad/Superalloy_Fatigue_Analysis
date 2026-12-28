
from pathlib import Path
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
import sys

sys.stdout.reconfigure(encoding="utf-8")

# ==================================================
# PHASE 9: STATISTICAL ANALYSIS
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

print("=" * 60)
print("PHASE 9: STATISTICAL ANALYSIS")
print("=" * 60)

# 1. Prepare regression variables

df["is_sx"] = (
    df["crystal_structure"] == "SX"
).astype(int)

df["log10_strain_range"] = np.log10(
    df["mechanical_strain_range_pct"]
)

df["log10_dwell_plus_one"] = np.log10(
    1 + df["total_dwell_min"]
)

# Scale temperatures into units of 100 degrees Celsius

df["temperature_max_100c"] = (
    df["temperature_max_c"] / 100
)

df["temperature_range_100c"] = (
    df["temperature_range_c"] / 100
)

# 2. Define fatigue categories

categories = ["IF", "TMF-IP", "TMF-OP"]

results = []
coefficient_tables = []

# 3. Fit separate regression models

for category in categories:

    group = df.loc[
        df["fatigue_category"] == category
    ].copy()

    print("\n" + "=" * 60)
    print("REGRESSION MODEL:", category)
    print("=" * 60)

    print("Observations:", len(group))

    print(
        group["crystal_structure"]
        .value_counts()
    )

    formula = (
        "log10_fatigue_life ~ "
        "is_sx + "
        "log10_strain_range + "
        "temperature_max_100c + "
        "log10_dwell_plus_one"
    )

    # Temperature range is relevant only for TMF

    if category != "IF":

        formula += " + temperature_range_100c"

    print("\nModel formula:")
    print(formula)

    # Fit OLS with HC3 robust standard errors

    model = smf.ols(
        formula=formula,
        data=group,
        missing="raise"
    ).fit(cov_type="HC3", use_t=True)

    print("\nMODEL SUMMARY")
    print(model.summary())

    # 4. Extract crystal structure coefficient

    coefficient = model.params["is_sx"]

    confidence_interval = (
        model.conf_int().loc["is_sx"]
    )

    lower = confidence_interval.iloc[0]
    upper = confidence_interval.iloc[1]

    adjusted_ratio = 10 ** coefficient

    ratio_lower = 10 ** lower
    ratio_upper = 10 ** upper

    # 5. Calculate observed median ratio

    medians = group.groupby(
        "crystal_structure"
    )["cycles_to_failure"].median()

    unadjusted_ratio = (
        medians["SX"] / medians["DS"]
    )

    # 6. Store regression results

    results.append({
        "fatigue_category": category,
        "observations": int(model.nobs),
        "sx_observations": int(
            (group["is_sx"] == 1).sum()
        ),
        "ds_observations": int(
            (group["is_sx"] == 0).sum()
        ),
        "unadjusted_median_ratio": unadjusted_ratio,
        "sx_coefficient": coefficient,
        "adjusted_sx_ds_ratio": adjusted_ratio,
        "ci_lower": ratio_lower,
        "ci_upper": ratio_upper,
        "p_value": model.pvalues["is_sx"],
        "r_squared": model.rsquared,
        "adjusted_r_squared": model.rsquared_adj
    })

    # 7. Save all regression coefficients

    intervals = model.conf_int()

    coefficient_table = pd.DataFrame({
        "fatigue_category": category,
        "variable": model.params.index,
        "coefficient": model.params.values,
        "standard_error": model.bse.values,
        "p_value": model.pvalues.values,
        "ci_lower": intervals.iloc[:, 0].values,
        "ci_upper": intervals.iloc[:, 1].values
    })

    coefficient_tables.append(coefficient_table)

    # 8. Display principal results

    print("\nCRYSTAL STRUCTURE COMPARISON")

    print(
        "Unadjusted median ratio:",
        round(unadjusted_ratio, 3)
    )

    print(
        "Adjusted fitted ratio:",
        round(adjusted_ratio, 3)
    )

    print(
        "95% confidence interval:",
        round(ratio_lower, 3),
        "to",
        round(ratio_upper, 3)
    )

    print(
        "R-squared:",
        round(model.rsquared, 4)
    )

    # Save individual model summaries

    summary_path = (
        OUTPUT_DIR
        / f"regression_summary_{category}.txt"
    )

    summary_path.write_text(
        model.summary().as_text(),
        encoding="utf-8"
    )

# 9. Combine results

results_df = pd.DataFrame(results)

all_coefficients = pd.concat(
    coefficient_tables,
    ignore_index=True
)

print("\n" + "=" * 60)
print("FINAL REGRESSION COMPARISON")
print("=" * 60)

print(
    results_df.round(4)
    .to_string(index=False)
)

# 10. Save statistical results

results_df.to_csv(
    OUTPUT_DIR / "adjusted_fatigue_ratios.csv",
    index=False,
    encoding="utf-8-sig"
)

all_coefficients.to_csv(
    OUTPUT_DIR / "regression_coefficients.csv",
    index=False,
    encoding="utf-8-sig"
)

# 11. Validate output

assert len(results_df) == 3

assert results_df["observations"].sum() == 439

assert (
    results_df["adjusted_sx_ds_ratio"] > 0
).all()

print("\nStatistical output files saved successfully.")

print("\n" + "=" * 60)
print("STATISTICAL ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 60)

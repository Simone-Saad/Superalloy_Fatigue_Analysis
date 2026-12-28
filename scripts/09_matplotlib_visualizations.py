
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
import sys

sys.stdout.reconfigure(encoding="utf-8")

# ==================================================
# PHASE 10: MATPLOTLIB VISUALIZATIONS
# ==================================================

# 1. DEFINE PROJECT PATHS

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_ROOT / "data" / "processed"
    / "analysis_ready.csv"
)

TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"

FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"

FIGURE_DIR.mkdir(parents=True, exist_ok=True)

# Check whether the dataset exists

if not DATA_PATH.is_file():
    raise FileNotFoundError(
        f"Dataset not found: {DATA_PATH}"
    )

# ==================================================
# 2. LOAD THE ANALYTICAL DATASET
# ==================================================

df = pd.read_csv(
    DATA_PATH,
    encoding="utf-8-sig",
    keep_default_na=False,
    na_values=[""]
)

assert len(df) == 439
assert df["experiment_id"].is_unique

print("=" * 60)
print("PHASE 10: MATPLOTLIB VISUALIZATIONS")
print("=" * 60)

print("\nDataset dimensions:", df.shape)

# ==================================================
# 3. DEFINE GLOBAL VISUALIZATION SETTINGS
# ==================================================

SX_COLOR = "#005A9C"
DS_COLOR = "#9C4300"

COLORS = {
    "SX": SX_COLOR,
    "DS": DS_COLOR
}

MARKERS = {
    "SX": "s",
    "DS": "o"
}

CATEGORY_ORDER = [
    "IF",
    "TMF-IP",
    "TMF-OP"
]

mpl.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 15,
    "axes.titleweight": "bold",
    "axes.labelsize": 12,
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "legend.fontsize": 10,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "axes.spines.top": False,
    "axes.spines.right": False
})

# ==================================================
# 4. REUSABLE FIGURE EXPORT FUNCTION
# ==================================================

def save_figure(fig, filename):

    for extension in ["png", "pdf", "svg"]:

        path = (
            FIGURE_DIR
            / f"{filename}.{extension}"
        )

        fig.savefig(
            path,
            dpi=300,
            bbox_inches="tight",
            pad_inches=0.15
        )

        print(f"Saved: {path.name}")


# ==================================================
# FIGURE 1: EXPERIMENTAL COVERAGE HEATMAP
# Research question: Q5
# ==================================================

# 5. PREPARE THE HEATMAP DATA

coverage = pd.crosstab(
    df["fatigue_category"],
    df["crystal_structure"]
)

coverage = coverage.reindex(
    index=CATEGORY_ORDER,
    columns=["SX", "DS"],
    fill_value=0
)

print("\nHEATMAP DATA")
print("-" * 60)
print(coverage)

assert coverage.values.sum() == len(df)

# ==================================================
# 6. CREATE THE HEATMAP
# ==================================================

fig, ax = plt.subplots(figsize=(8, 6))

heatmap = ax.imshow(
    coverage.values,
    cmap="Blues",
    vmin=0,
    vmax=coverage.values.max(),
    aspect="auto"
)

# ==================================================
# 7. CONFIGURE AXIS LABELS
# ==================================================

ax.set_xticks(
    np.arange(len(coverage.columns))
)

ax.set_xticklabels([
    "Single crystal (SX)",
    "Directionally solidified (DS)"
])

ax.set_yticks(
    np.arange(len(coverage.index))
)

ax.set_yticklabels([
    "Isothermal fatigue",
    "In-phase TMF",
    "Out-of-phase TMF"
])

# ==================================================
# 8. ADD NUMERICAL LABELS
# ==================================================

for i in range(coverage.shape[0]):

    for j in range(coverage.shape[1]):

        value = coverage.iloc[i, j]

        text_color = (
            "white"
            if heatmap.norm(value) > 0.55
            else "#172B42"
        )

        ax.text(
            j,
            i,
            str(value),
            ha="center",
            va="center",
            color=text_color,
            fontsize=19,
            fontweight="bold"
        )

# ==================================================
# 9. ADD THE COLOUR SCALE
# ==================================================

colorbar = fig.colorbar(
    heatmap,
    ax=ax,
    fraction=0.046,
    pad=0.04
)

colorbar.set_label(
    "Number of experiments"
)

# ==================================================
# 10. ADD TITLE AND AXIS DESCRIPTIONS
# ==================================================

ax.set_title(
    "Experimental coverage is uneven\n"
    "across fatigue testing methods",
    pad=18
)

ax.set_xlabel(
    "Crystal structure",
    labelpad=12
)

ax.set_ylabel(
    "Fatigue testing method",
    labelpad=12
)

# ==================================================
# 11. IMPROVE VISUAL APPEARANCE
# ==================================================

for spine in ax.spines.values():
    spine.set_visible(False)

ax.tick_params(length=0)

# ==================================================
# 12. ADD SOURCE AND RESEARCH QUESTION
# ==================================================

fig.text(
    0.02,
    0.025,
    "Answers Q5 | n = 439 strain-controlled experiments\n"
    "Source: Neu (2022), Zenodo, CC BY 4.0 | Tool: Matplotlib",
    fontsize=9,
    color="#444444"
)

fig.tight_layout(
    rect=[0, 0.09, 1, 1]
)

# ==================================================
# 13. EXPORT THE FIGURE
# ==================================================

save_figure(
    fig,
    "figure_01_experimental_coverage"
)

# ==================================================
# 14. DISPLAY THE FIGURE
# ==================================================

plt.show()

plt.close(fig)

# ==================================================
# 15. COMPLETION MESSAGE
# ==================================================

print("\n" + "=" * 60)
print("FIGURE 1 COMPLETED SUCCESSFULLY")
print("=" * 60)

print("\nFigures saved in:")
print(FIGURE_DIR)


# ==================================================
# FIGURE 2: FATIGUE-LIFE DISTRIBUTION
# Research question: Q1
# ==================================================

print("\n" + "=" * 60)
print("FIGURE 2: FATIGUE-LIFE DISTRIBUTION")
print("=" * 60)

# 1. Separate fatigue-life observations

sx_life = df.loc[
    df["crystal_structure"] == "SX",
    "cycles_to_failure"
].dropna()

ds_life = df.loc[
    df["crystal_structure"] == "DS",
    "cycles_to_failure"
].dropna()

# Validate observations

assert len(sx_life) == 270
assert len(ds_life) == 169

assert (sx_life > 0).all()
assert (ds_life > 0).all()

# 2. Calculate median values

sx_median = sx_life.median()
ds_median = ds_life.median()

print("\nSX observations:", len(sx_life))
print("DS observations:", len(ds_life))

print("SX median:", sx_median)
print("DS median:", ds_median)

# 3. Create figure

fig, ax = plt.subplots(figsize=(8, 6))

# 4. Create box plots

boxplot = ax.boxplot(
    [sx_life, ds_life],
    positions=[1, 2],
    widths=0.45,
    patch_artist=True,
    showfliers=True,
    whis=1.5,
    medianprops={
        "color": "white",
        "linewidth": 2.5
    },
    whiskerprops={
        "color": "#444444",
        "linewidth": 1.4
    },
    capprops={
        "color": "#444444",
        "linewidth": 1.4
    }
)

# 5. Apply colours and patterns

for patch, structure in zip(
    boxplot["boxes"],
    ["SX", "DS"]
):

    patch.set_facecolor(COLORS[structure])
    patch.set_edgecolor("#333333")
    patch.set_linewidth(1.3)

    if structure == "DS":
        patch.set_hatch("//")

# 6. Format outlier markers

for flier, structure in zip(
    boxplot["fliers"],
    ["SX", "DS"]
):

    flier.set_marker(MARKERS[structure])
    flier.set_markerfacecolor("none")
    flier.set_markeredgecolor(COLORS[structure])
    flier.set_markersize(5)
    flier.set_alpha(0.7)

# 7. Use logarithmic vertical axis

ax.set_yscale("log")

ax.set_ylim(
    1,
    max(sx_life.max(), ds_life.max()) * 1.8
)

ax.set_xlim(0.5, 2.85)

# 8. Format logarithmic tick labels

ax.yaxis.set_major_formatter(
    mpl.ticker.FuncFormatter(
        lambda value, position: f"{value:,.0f}"
    )
)

# 9. Add median annotations

for position, median in zip(
    [1, 2],
    [sx_median, ds_median]
):

    ax.annotate(
        f"Median: {median:,.1f}",
        xy=(position + 0.225, median),
        xytext=(position + 0.30, median),
        fontsize=10,
        fontweight="bold",
        ha="left",
        va="center",
        color="#222222"
    )

# 10. Add category labels

ax.set_xticks([1, 2])

ax.set_xticklabels([
    f"Single crystal (SX)\n(n = {len(sx_life)})",
    f"Directionally solidified (DS)\n(n = {len(ds_life)})"
])

# 11. Add title and axis labels

ax.set_title(
    "Single-crystal alloys exhibit higher\n"
    "observed median fatigue life",
    pad=18
)

ax.set_xlabel(
    "Crystal structure",
    labelpad=12
)

ax.set_ylabel(
    "Cycles to failure (log scale)",
    labelpad=10
)

# 12. Add horizontal grid lines

ax.grid(
    axis="y",
    which="major",
    linestyle="--",
    linewidth=0.7,
    alpha=0.35
)

ax.set_axisbelow(True)

# 13. Add source and limitations

fig.text(
    0.02,
    0.025,
    "Answers Q1 | n = 439 | Unadjusted comparison\n"
    "Source: Neu (2022), Zenodo, CC BY 4.0 | Tool: Matplotlib",
    fontsize=9,
    color="#444444"
)

fig.tight_layout(
    rect=[0, 0.09, 1, 1]
)

# 14. Export the figure

save_figure(
    fig,
    "figure_02_fatigue_life_distribution"
)

# 15. Display the figure

plt.show()

plt.close(fig)

print("\nFIGURE 2 COMPLETED SUCCESSFULLY")


# ==================================================
# FIGURE 3: MECHANICAL STRAIN VS FATIGUE LIFE
# Research question: Q2
# ==================================================

from scipy.stats import spearmanr
from matplotlib.lines import Line2D

print("\n" + "=" * 60)
print("FIGURE 3: STRAIN-LIFE RELATIONSHIP")
print("=" * 60)

# 1. Define descriptive category names

category_names = {
    "IF": "Isothermal fatigue",
    "TMF-IP": "In-phase TMF",
    "TMF-OP": "Out-of-phase TMF"
}

# 2. Create three plotting panels

fig, axes = plt.subplots(
    nrows=1,
    ncols=3,
    figsize=(15, 6),
    sharex=True,
    sharey=True
)

# 3. Plot each fatigue testing category

for ax, category in zip(axes, CATEGORY_ORDER):

    category_data = df.loc[
        df["fatigue_category"] == category
    ]

    correlation_lines = []

    # Plot each crystal structure

    for structure in ["SX", "DS"]:

        group = category_data.loc[
            category_data["crystal_structure"]
            == structure
        ]

        group = group.dropna(
            subset=[
                "mechanical_strain_range_pct",
                "cycles_to_failure"
            ]
        )

        x = group["mechanical_strain_range_pct"]
        y = group["cycles_to_failure"]

        ax.scatter(
            x,
            y,
            facecolors="none",
            marker=MARKERS[structure],
            s=35,
            alpha=0.75,
            edgecolors=COLORS[structure],
            linewidths=1.2,
            label=structure
        )

        # Calculate Spearman correlation

        rho, p_value = spearmanr(x, y)

        correlation_lines.append(
            f"{structure}: rho = {rho:.2f}"
            f" (n = {len(group)})"
        )

        print(
            f"{category} | {structure} | "
            f"n = {len(group)} | "
            f"rho = {rho:.4f} | "
            f"p = {p_value:.4g}"
        )

    # 4. Add correlation annotations

    ax.text(
        0.97,
        0.97,
        "\n".join(correlation_lines),
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=10,
        bbox={
            "boxstyle": "round,pad=0.4",
            "facecolor": "white",
            "edgecolor": "#CCCCCC",
            "alpha": 0.9
        }
    )

    # 5. Configure individual panels

    ax.set_title(
        category_names[category],
        fontsize=13,
        pad=12
    )

    ax.set_yscale("log")

    ax.set_xlim(
        0,
        df["mechanical_strain_range_pct"].max() * 1.05
    )

    ax.set_ylim(
        1,
        df["cycles_to_failure"].max() * 1.8
    )

    ax.grid(
        axis="both",
        which="major",
        linestyle="--",
        linewidth=0.6,
        alpha=0.3
    )

    ax.set_axisbelow(True)

    ax.yaxis.set_major_formatter(
        mpl.ticker.FuncFormatter(
            lambda value, position: f"{value:,.0f}"
        )
    )

# 6. Add shared axis labels

axes[0].set_ylabel(
    "Cycles to failure (log scale)",
    labelpad=10
)

fig.supxlabel(
    "Mechanical strain range (%)",
    fontsize=12,
    y=0.18
)

# 7. Create a shared legend

legend_handles = [
    Line2D(
        [0], [0],
        marker=MARKERS["SX"],
        color="none",
        markerfacecolor="none",
        markeredgecolor=SX_COLOR,
        markeredgewidth=1.2,
        markersize=8,
        label="Single crystal (SX)"
    ),
    Line2D(
        [0], [0],
        marker=MARKERS["DS"],
        color="none",
        markerfacecolor="none",
        markeredgecolor=DS_COLOR,
        markeredgewidth=1.2,
        markersize=8,
        label="Directionally solidified (DS)"
    )
]

fig.legend(
    handles=legend_handles,
    loc="lower center",
    bbox_to_anchor=(0.5, 0.085),
    ncol=2,
    frameon=False
)

# 8. Add main finding-oriented title

fig.suptitle(
    "Higher mechanical strain is generally "
    "associated with shorter fatigue life",
    fontsize=17,
    fontweight="bold",
    y=0.98
)

# 9. Add source attribution

fig.text(
    0.02,
    0.025,
    "Answers Q2 | n = 439 | "
    "Spearman rank correlations; unadjusted associations\n"
    "Source: Neu (2022), Zenodo, CC BY 4.0 "
    "| Tool: Matplotlib",
    fontsize=9,
    color="#444444"
)

# 10. Adjust spacing

fig.tight_layout(
    rect=[0, 0.22, 1, 0.92]
)

# 11. Export the figure

save_figure(
    fig,
    "figure_03_strain_life_relationship"
)

# 12. Display the figure

plt.show()

plt.close(fig)

print("\nFIGURE 3 COMPLETED SUCCESSFULLY")


# ==================================================
# FIGURE 4: TEMPERATURE VS FATIGUE LIFE
# Research question: Q3
# ==================================================

print("\n" + "=" * 60)
print("FIGURE 4: TEMPERATURE-LIFE RELATIONSHIP")
print("=" * 60)

# 1. Create three plotting panels

fig, axes = plt.subplots(
    nrows=1,
    ncols=3,
    figsize=(15, 6),
    sharex=True,
    sharey=True
)

# 2. Calculate shared temperature limits

temperature_min = df["temperature_max_c"].min()
temperature_max = df["temperature_max_c"].max()

temperature_padding = (
    temperature_max - temperature_min
) * 0.05

# 3. Plot each fatigue testing category

for ax, category in zip(axes, CATEGORY_ORDER):

    category_data = df.loc[
        df["fatigue_category"] == category
    ]

    correlation_lines = []

    for structure in ["SX", "DS"]:

        group = category_data.loc[
            category_data["crystal_structure"]
            == structure
        ]

        group = group.dropna(
            subset=[
                "temperature_max_c",
                "cycles_to_failure"
            ]
        )

        x = group["temperature_max_c"]
        y = group["cycles_to_failure"]

        # Create scatter plot

        ax.scatter(
            x,
            y,
            facecolors="none",
            marker=MARKERS[structure],
            s=35,
            alpha=0.75,
            edgecolors=COLORS[structure],
            linewidths=1.2,
            label=structure
        )

        # Calculate Spearman correlation

        rho, p_value = spearmanr(x, y)

        correlation_lines.append(
            f"{structure}: rho = {rho:.2f}"
            f" (n = {len(group)})"
        )

        print(
            f"{category} | {structure} | "
            f"n = {len(group)} | "
            f"rho = {rho:.4f} | "
            f"p = {p_value:.4g}"
        )

    # 4. Add correlation annotations

    ax.text(
        0.03,
        0.97,
        "\n".join(correlation_lines),
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=10,
        bbox={
            "boxstyle": "round,pad=0.4",
            "facecolor": "white",
            "edgecolor": "#CCCCCC",
            "alpha": 0.9
        }
    )

    # 5. Configure individual panels

    ax.set_title(
        category_names[category],
        fontsize=13,
        pad=12
    )

    ax.set_yscale("log")

    ax.set_xlim(
        temperature_min - temperature_padding,
        temperature_max + temperature_padding
    )

    ax.set_ylim(
        1,
        df["cycles_to_failure"].max() * 1.8
    )

    ax.xaxis.set_major_locator(
        mpl.ticker.MaxNLocator(nbins=6)
    )

    ax.yaxis.set_major_formatter(
        mpl.ticker.FuncFormatter(
            lambda value, position: f"{value:,.0f}"
        )
    )

    # Add grid lines

    ax.grid(
        axis="both",
        which="major",
        linestyle="--",
        linewidth=0.6,
        alpha=0.3
    )

    ax.set_axisbelow(True)

# 6. Add shared axis labels

axes[0].set_ylabel(
    "Cycles to failure (log scale)",
    labelpad=10
)

fig.supxlabel(
    "Maximum test temperature (°C)",
    fontsize=12,
    y=0.18
)

# 7. Create shared legend

legend_handles = [
    Line2D(
        [0], [0],
        marker=MARKERS["SX"],
        color="none",
        markerfacecolor="none",
        markeredgecolor=SX_COLOR,
        markeredgewidth=1.2,
        markersize=8,
        label="Single crystal (SX)"
    ),
    Line2D(
        [0], [0],
        marker=MARKERS["DS"],
        color="none",
        markerfacecolor="none",
        markeredgecolor=DS_COLOR,
        markeredgewidth=1.2,
        markersize=8,
        label="Directionally solidified (DS)"
    )
]

fig.legend(
    handles=legend_handles,
    loc="lower center",
    bbox_to_anchor=(0.5, 0.085),
    ncol=2,
    frameon=False
)

# 8. Add main title

fig.suptitle(
    "Temperature–fatigue life relationships "
    "vary across experimental groups",
    fontsize=17,
    fontweight="bold",
    y=0.98
)

# 9. Add source and research question

fig.text(
    0.02,
    0.025,
    "Answers Q3 | n = 439 | "
    "Spearman rank correlations; unadjusted associations\n"
    "Source: Neu (2022), Zenodo, CC BY 4.0 "
    "| Tool: Matplotlib",
    fontsize=9,
    color="#444444"
)

# 10. Adjust figure spacing

fig.tight_layout(
    rect=[0, 0.22, 1, 0.92]
)

# 11. Export the figure

save_figure(
    fig,
    "figure_04_temperature_life_relationship"
)

# 12. Display the figure

plt.show()

plt.close(fig)

print("\nFIGURE 4 COMPLETED SUCCESSFULLY")


# ==================================================
# FIGURE 5: MEDIAN FATIGUE-LIFE COMPARISON
# Research question: Q4
# ==================================================

print("\n" + "=" * 60)
print("FIGURE 5: MEDIAN FATIGUE-LIFE COMPARISON")
print("=" * 60)

# 1. Calculate median fatigue life

median_table = df.pivot_table(
    index="fatigue_category",
    columns="crystal_structure",
    values="cycles_to_failure",
    aggfunc="median"
)

median_table = median_table.reindex(
    index=CATEGORY_ORDER,
    columns=["SX", "DS"]
)

# 2. Calculate experimental sample sizes

count_table = pd.crosstab(
    df["fatigue_category"],
    df["crystal_structure"]
)

count_table = count_table.reindex(
    index=CATEGORY_ORDER,
    columns=["SX", "DS"],
    fill_value=0
)

# 3. Calculate observed median ratios

median_ratios = (
    median_table["SX"] / median_table["DS"]
)

print("\nMEDIAN FATIGUE LIFE")
print(median_table)

print("\nSAMPLE SIZES")
print(count_table)

print("\nOBSERVED SX/DS MEDIAN RATIOS")
print(median_ratios.round(4))

# 4. Validate results

assert count_table.values.sum() == 439
assert median_table.notna().all().all()
assert (median_table > 0).all().all()

# 5. Create figure

fig, ax = plt.subplots(figsize=(11, 7))

x = np.arange(len(CATEGORY_ORDER))

bar_width = 0.32

# 6. Create SX bars

sx_bars = ax.bar(
    x - bar_width / 2,
    median_table["SX"],
    width=bar_width,
    color=SX_COLOR,
    edgecolor="#333333",
    linewidth=0.8,
    label="Single crystal (SX)"
)

# 7. Create DS bars

ds_bars = ax.bar(
    x + bar_width / 2,
    median_table["DS"],
    width=bar_width,
    color=DS_COLOR,
    edgecolor="#333333",
    linewidth=0.8,
    hatch="//",
    label="Directionally solidified (DS)"
)

# 8. Format numerical labels

def format_median(value):

    if float(value).is_integer():

        return f"{value:,.0f}"

    return f"{value:,.1f}"


# 9. Add values above every bar

for bars in [sx_bars, ds_bars]:

    for bar in bars:

        height = bar.get_height()

        ax.annotate(
            format_median(height),
            xy=(
                bar.get_x() + bar.get_width() / 2,
                height
            ),
            xytext=(0, 6),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight="bold",
            color="#222222"
        )

# 10. Prepare category labels and sample sizes

category_labels = []

for category in CATEGORY_ORDER:

    sx_count = count_table.loc[category, "SX"]
    ds_count = count_table.loc[category, "DS"]

    category_labels.append(
        f"{category_names[category]}\n"
        f"SX n = {sx_count} | DS n = {ds_count}"
    )

ax.set_xticks(x)

ax.set_xticklabels(
    category_labels,
    fontsize=10
)

# 11. Configure the vertical axis

maximum_median = median_table.to_numpy().max()

ax.set_ylim(
    0,
    maximum_median * 1.25
)

ax.yaxis.set_major_formatter(
    mpl.ticker.FuncFormatter(
        lambda value, position: f"{value:,.0f}"
    )
)

# 12. Add axis labels

ax.set_ylabel(
    "Median cycles to failure",
    labelpad=12
)

ax.set_xlabel(
    "Fatigue testing method",
    labelpad=15
)

# 13. Add the main title

ax.set_title(
    "The observed single-crystal fatigue-life advantage\n"
    "reverses under out-of-phase TMF",
    fontsize=16,
    fontweight="bold",
    pad=22
)

# 14. Highlight the reversal

op_position = CATEGORY_ORDER.index("TMF-OP")

op_ds_median = median_table.loc["TMF-OP", "DS"]

ax.annotate(
    "DS has the higher\nobserved median",
    xy=(
        op_position + bar_width / 2,
        op_ds_median * 0.75
    ),
    xytext=(
        op_position - 0.45,
        maximum_median * 0.48
    ),
    ha="center",
    va="center",
    fontsize=11,
    fontweight="bold",
    color="#333333",
    arrowprops={
        "arrowstyle": "->",
        "color": "#555555",
        "linewidth": 1.4
    },
    bbox={
        "boxstyle": "round,pad=0.5",
        "facecolor": "white",
        "edgecolor": "#BBBBBB"
    }
)

# 15. Add horizontal grid lines

ax.grid(
    axis="y",
    linestyle="--",
    linewidth=0.7,
    alpha=0.3
)

ax.set_axisbelow(True)

# 16. Add legend

ax.legend(
    loc="upper right",
    frameon=False,
    fontsize=11
)

# 17. Add source and research question

fig.text(
    0.02,
    0.025,
    "Answers Q4 | n = 439 | "
    "Observed medians; unadjusted comparison\n"
    "Source: Neu (2022), Zenodo, CC BY 4.0 "
    "| Tool: Matplotlib",
    fontsize=9,
    color="#444444"
)

# 18. Adjust figure layout

fig.tight_layout(
    rect=[0, 0.09, 1, 1]
)

# 19. Export figure

save_figure(
    fig,
    "figure_05_median_fatigue_life"
)

# 20. Display figure

plt.show()

plt.close(fig)

print("\nFIGURE 5 COMPLETED SUCCESSFULLY")


# ==================================================
# FIGURE 6: ADJUSTED FATIGUE-LIFE FOREST PLOT
# Research questions: Q1 and Q4
# ==================================================

print("\n" + "=" * 60)
print("FIGURE 6: ADJUSTED FATIGUE-LIFE RATIOS")
print("=" * 60)

# 1. Load statistical regression results

REGRESSION_PATH = (
    TABLE_DIR / "adjusted_fatigue_ratios.csv"
)

if not REGRESSION_PATH.is_file():

    raise FileNotFoundError(
        f"Regression results not found: {REGRESSION_PATH}"
    )

regression_df = pd.read_csv(
    REGRESSION_PATH,
    encoding="utf-8-sig"
)

# 2. Organize fatigue categories

regression_df = (
    regression_df
    .set_index("fatigue_category")
    .reindex(CATEGORY_ORDER)
    .reset_index()
)

print("\nREGRESSION RESULTS")

print(
    regression_df[
        [
            "fatigue_category",
            "observations",
            "adjusted_sx_ds_ratio",
            "ci_lower",
            "ci_upper"
        ]
    ].round(4).to_string(index=False)
)

# 3. Extract numerical values

ratios = regression_df[
    "adjusted_sx_ds_ratio"
].to_numpy()

lower = regression_df[
    "ci_lower"
].to_numpy()

upper = regression_df[
    "ci_upper"
].to_numpy()

# 4. Validate statistical results

assert len(regression_df) == 3

assert regression_df["observations"].sum() == 439

assert np.isfinite(ratios).all()
assert np.isfinite(lower).all()
assert np.isfinite(upper).all()

assert (lower > 0).all()
assert (lower <= ratios).all()
assert (upper >= ratios).all()

# 5. Create the figure

fig, ax = plt.subplots(figsize=(11, 6.5))

y_positions = np.arange(
    len(CATEGORY_ORDER)
)

# 6. Plot ratios and confidence intervals

for i, row in regression_df.iterrows():

    ratio = row["adjusted_sx_ds_ratio"]

    ci_low = row["ci_lower"]
    ci_high = row["ci_upper"]

    # Colour and shape indicate direction
    # of the fitted ratio

    if ratio >= 1:

        point_color = SX_COLOR
        point_marker = "o"

    else:

        point_color = DS_COLOR
        point_marker = "D"

    # Calculate asymmetric error bars

    errors = np.array([
        [ratio - ci_low],
        [ci_high - ratio]
    ])

    ax.errorbar(
        ratio,
        i,
        xerr=errors,
        fmt=point_marker,
        color=point_color,
        ecolor=point_color,
        markersize=10,
        elinewidth=2.5,
        capsize=6,
        capthick=2,
        zorder=3
    )

    # Add numerical annotation

    ax.annotate(
        f"{ratio:.2f}x "
        f"({ci_low:.2f}–{ci_high:.2f})",
        xy=(ratio, i),
        xytext=(0, 17),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontsize=11,
        fontweight="bold",
        color="#222222"
    )

# 7. Add equal-performance reference line

ax.axvline(
    x=1,
    color="#555555",
    linestyle="--",
    linewidth=1.5,
    zorder=1
)

# 8. Use logarithmic ratio scale

ax.set_xscale("log")

ax.set_xlim(
    min(0.4, lower.min() * 0.8),
    max(4, upper.max() * 1.2)
)

ax.set_xticks([
    0.5,
    1,
    2,
    4
])

ax.xaxis.set_major_formatter(
    mpl.ticker.FuncFormatter(
        lambda value, position: f"{value:g}x"
    )
)

ax.xaxis.set_minor_formatter(
    mpl.ticker.NullFormatter()
)

# 9. Prepare category labels

forest_labels = []

for _, row in regression_df.iterrows():

    category = row["fatigue_category"]

    observations = int(row["observations"])

    forest_labels.append(
        f"{category_names[category]}\n"
        f"(n = {observations})"
    )

ax.set_yticks(y_positions)

ax.set_yticklabels(
    forest_labels,
    fontsize=11
)

ax.set_ylim(
    -0.65,
    len(CATEGORY_ORDER) - 0.35
)

ax.invert_yaxis()

# 10. Add axis labels

ax.set_xlabel(
    "Adjusted SX/DS fatigue-life ratio "
    "(log scale)",
    labelpad=14
)

ax.set_ylabel(
    "Fatigue testing method",
    labelpad=12
)

# 11. Add interpretation labels

ax.text(
    0.02,
    1.02,
    "Higher fitted DS life",
    transform=ax.transAxes,
    ha="left",
    va="bottom",
    fontsize=10,
    fontweight="bold",
    color=DS_COLOR
)

ax.text(
    0.98,
    1.02,
    "Higher fitted SX life",
    transform=ax.transAxes,
    ha="right",
    va="bottom",
    fontsize=10,
    fontweight="bold",
    color=SX_COLOR
)

# 12. Add finding-oriented title

fig.suptitle(
    "The SX fatigue-life advantage reverses\n"
    "under out-of-phase TMF after adjustment",
    fontsize=17,
    fontweight="bold",
    y=0.98
)

# 13. Add vertical grid lines

ax.grid(
    axis="x",
    which="major",
    linestyle="--",
    linewidth=0.6,
    alpha=0.3
)

ax.set_axisbelow(True)

ax.tick_params(
    axis="y",
    length=0
)

# 14. Add methodological explanation

fig.text(
    0.02,
    0.025,
    "Answers Q1 and Q4 | n = 439 | "
    "Points: adjusted geometric-mean ratios; "
    "lines: 95% HC3 confidence intervals\n"
    "Adjusted for strain, maximum temperature, "
    "dwell and temperature range (TMF only).\n"
    "Source: Neu (2022), Zenodo, CC BY 4.0 "
    "| Tool: Matplotlib and Statsmodels",
    fontsize=9,
    color="#444444"
)

# 15. Adjust layout

fig.tight_layout(
    rect=[0, 0.14, 1, 0.87]
)

# 16. Export figure

save_figure(
    fig,
    "figure_06_adjusted_fatigue_ratios"
)

# 17. Display figure

plt.show()

plt.close(fig)

print("\nFIGURE 6 COMPLETED SUCCESSFULLY")


# ==================================================
# FIGURE 7: EXPERIMENTAL CONDITION OVERLAP
# Research question: Q5
# ==================================================

print("\n" + "=" * 60)
print("FIGURE 7: EXPERIMENTAL CONDITION OVERLAP")
print("=" * 60)

# 1. Define progressive matching requirements

level_1 = [
    "fatigue_category",
    "temperature_max_c",
    "temperature_min_c",
    "mechanical_strain_range_pct"
]

level_2 = level_1 + [
    "strain_ratio",
    "temperature_strain_phase_factor"
]

level_3 = level_2 + [
    "tensile_dwell_min",
    "compressive_dwell_min"
]

level_4 = level_3 + [
    "failure_criterion"
]

matching_levels = {
    "Level 1": level_1,
    "Level 2": level_2,
    "Level 3": level_3,
    "Level 4": level_4
}

# 2. Prepare matching dataset

matching_df = df.copy()

matching_df["failure_criterion"] = (
    matching_df["failure_criterion"]
    .astype("string")
    .str.strip()
    .str.lower()
)

# Unknown failure criteria cannot establish
# verified matching conditions.

matching_df["failure_criterion"] = (
    matching_df["failure_criterion"]
    .replace({
        "": pd.NA,
        "not stated": pd.NA,
        "unknown": pd.NA,
        "nan": pd.NA
    })
)

# 3. Define function to identify overlap

def calculate_overlap(data, matching_columns):

    # Exclude observations with missing
    # required matching variables.

    eligible = data.dropna(
        subset=matching_columns
    )

    # Group experiments with identical conditions.

    grouped = eligible.groupby(
        matching_columns,
        dropna=False
    )

    # Count distinct crystal structures.

    structure_counts = grouped[
        "crystal_structure"
    ].transform("nunique")

    # Retain groups containing both SX and DS.

    matched = eligible.loc[
        structure_counts == 2
    ].copy()

    matched_groups = (
        matched[matching_columns]
        .drop_duplicates()
        .shape[0]
    )

    return matched, matched_groups


# 4. Calculate overlap at each level

results = [
    {
        "matching_level": "All observations",
        "matched_groups": np.nan,
        "observations": len(df),
        "sx_observations": (
            df["crystal_structure"] == "SX"
        ).sum(),
        "ds_observations": (
            df["crystal_structure"] == "DS"
        ).sum()
    }
]

for level, columns in matching_levels.items():

    matched, group_count = calculate_overlap(
        matching_df,
        columns
    )

    results.append({
        "matching_level": level,
        "matched_groups": group_count,
        "observations": len(matched),
        "sx_observations": (
            matched["crystal_structure"] == "SX"
        ).sum(),
        "ds_observations": (
            matched["crystal_structure"] == "DS"
        ).sum()
    })

# 5. Create summary table

overlap_table = pd.DataFrame(results)

overlap_table["percentage"] = (
    overlap_table["observations"]
    / len(df)
    * 100
)

print("\nEXPERIMENTAL CONDITION OVERLAP")

print(
    overlap_table.round(2)
    .to_string(index=False)
)

# 6. Validate progressive matching

assert overlap_table.iloc[0]["observations"] == 439

assert (
    overlap_table["observations"]
    .diff()
    .dropna() <= 0
).all()

assert (
    overlap_table["sx_observations"]
    + overlap_table["ds_observations"]
    == overlap_table["observations"]
).all()

# 7. Save supporting data

overlap_table.to_csv(
    TABLE_DIR / "experimental_condition_overlap.csv",
    index=False,
    encoding="utf-8-sig"
)

# 8. Prepare descriptive labels

overlap_labels = [
    "All analytical observations",
    "Level 1: Basic test conditions",
    "Level 2: Additional loading conditions",
    "Level 3: Dwell conditions",
    "Level 4: Failure criterion"
]

# 9. Create figure

fig, ax = plt.subplots(figsize=(12, 7))

y_positions = np.arange(
    len(overlap_table)
)

# 10. Create stacked horizontal bars

ax.barh(
    y_positions,
    overlap_table["sx_observations"],
    color=SX_COLOR,
    edgecolor="#333333",
    linewidth=0.7,
    height=0.55,
    label="Single crystal (SX)"
)

ax.barh(
    y_positions,
    overlap_table["ds_observations"],
    left=overlap_table["sx_observations"],
    color=DS_COLOR,
    edgecolor="#333333",
    linewidth=0.7,
    hatch="//",
    height=0.55,
    label="Directionally solidified (DS)"
)

# 11. Add numerical annotations

for i, row in overlap_table.iterrows():

    count = int(row["observations"])
    percentage = row["percentage"]

    ax.text(
        count + 8,
        i,
        f"{count} ({percentage:.1f}%)",
        ha="left",
        va="center",
        fontsize=11,
        fontweight="bold",
        color="#222222"
    )

# 12. Configure axes

ax.set_yticks(y_positions)

ax.set_yticklabels(
    overlap_labels,
    fontsize=11
)

ax.invert_yaxis()

ax.set_xlim(
    0,
    len(df) * 1.30
)

ax.set_xlabel(
    "Number of experimental observations",
    labelpad=12
)

ax.set_ylabel(
    "Progressive matching requirements",
    labelpad=12
)

# 13. Add main title

ax.set_title(
    "Comparable experimental coverage declines\n"
    "as matching requirements become stricter",
    fontsize=17,
    fontweight="bold",
    pad=22
)

# 14. Add grid lines

ax.grid(
    axis="x",
    linestyle="--",
    linewidth=0.7,
    alpha=0.3
)

ax.set_axisbelow(True)

# 15. Add legend

ax.legend(
    loc="lower right",
    frameon=False,
    fontsize=11
)

# 16. Add source and methodological notes

fig.text(
    0.02,
    0.025,
    "Answers Q5 | n = 439 | "
    "Exact matching on progressively selected recorded conditions.\n"
    "Matched observations belong to condition groups "
    "containing both SX and DS; not one-to-one pairs.\n"
    "Source: Neu (2022), Zenodo, CC BY 4.0 "
    "| Tool: Matplotlib",
    fontsize=9,
    color="#444444"
)

# 17. Adjust layout

fig.tight_layout(
    rect=[0, 0.13, 1, 1]
)

# 18. Export figure

save_figure(
    fig,
    "figure_07_experimental_condition_overlap"
)

# 19. Display figure

plt.show()

plt.close(fig)

print("\nFIGURE 7 COMPLETED SUCCESSFULLY")

print("\n" + "=" * 60)
print("PHASE 10: MATPLOTLIB VISUALIZATIONS COMPLETED")
print("=" * 60)

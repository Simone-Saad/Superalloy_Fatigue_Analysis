# Fatigue Behavior of Nickel-Based Superalloys for Jet-Engine Turbine Applications

A reproducible data-visualization and statistical-analysis project comparing single-crystal (SX) and directionally solidified (DS) nickel-based superalloys under recorded laboratory fatigue-testing conditions.

**Project:** Data Visualization 2026/27  
**Author:** Saad Rashid  
**Primary source:** Richard W. Neu (2022), Zenodo, [DOI 10.5281/zenodo.7476962](https://doi.org/10.5281/zenodo.7476962)  
**Source-data licence:** Creative Commons Attribution 4.0 International (CC BY 4.0)

> **Scope:** This project analyses laboratory experimental observations. It does not predict aircraft-engine operating hours or component service life, and it does not establish a universal ranking of turbine materials.

## 1. Project overview

The project examines fatigue-life observations for SX and DS materials across isothermal fatigue (IF), in-phase thermomechanical fatigue (TMF-IP), and out-of-phase thermomechanical fatigue (TMF-OP). The workflow includes source-data inspection, quality assessment, cleaning, feature engineering, exploratory analysis, statistical modelling, and scientific visualisation.

Python is used for data processing, statistical analysis, and Matplotlib figures. Tableau provides a second presentation of the corresponding visual results.

## 2. Research questions

1. How does fatigue life differ between SX and DS superalloys, before and after adjustment for recorded laboratory conditions?
2. How is mechanical strain range associated with fatigue life for SX and DS across fatigue-testing methods?
3. How does the relationship between maximum test temperature and fatigue life vary across material structures and test methods?
4. How does the fatigue-life comparison change across isothermal, in-phase, and out-of-phase thermomechanical fatigue conditions?
5. To what extent are experimental conditions comparable for evaluating SX and DS materials?

Keep the numbering and wording consistent with the final submitted project PDF.

## 3. Dataset and provenance

The original dataset is provided by Richard W. Neu (2022):

- Zenodo record: https://zenodo.org/records/7476962
- DOI: https://doi.org/10.5281/zenodo.7476962
- Original workbook: `data/raw/superalloy_fatigue_raw.xlsx`
- Metadata: `data/raw/zenodo_metadata.json`

The supplied workbook contains **451 experimental observations and 30 original variables**. The raw workbook is retained unchanged. The primary analytical population contains **439 observations: 270 SX and 169 DS**. Twelve observations are excluded from the primary analysis under the documented criteria.

| File | Description |
|---|---|
| `data/raw/superalloy_fatigue_raw.xlsx` | Original workbook; retain unchanged |
| `data/raw/zenodo_metadata.json` | Zenodo record metadata |
| `data/processed/complete_cleaned.csv` | Cleaned data retaining all 451 source observations |
| `data/processed/primary_analysis.csv` | Primary population after documented exclusions |
| `data/processed/excluded_primary.csv` | Excluded records and reasons |
| `data/processed/analysis_ready.csv` | Analysis-ready data with derived variables |

Do not overwrite the original workbook. Restore it from the Zenodo record if necessary.

## 4. Repository structure

```text

Superalloy_Fatigue_Analysis/
│
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── SuperAlloy_for_Jet_Engine (Initial Draft).pdf
│
├── data/
│   ├── raw/
│   │   ├── superalloy_fatigue_raw.xlsx
│   │   └── zenodo_metadata.json
│   │
│   └── processed/
│       ├── analysis_ready.csv
│       ├── complete_cleaned.csv
│       ├── excluded_primary.csv
│       └── primary_analysis.csv
│
├── scripts/
│   ├── 01_environment_check.py
│   ├── 02_import_data.py
│   ├── 03_inspect_data.py
│   ├── 04_data_quality.py
│   ├── 05_clean_data.py
│   ├── 06_feature_engineering.py
│   ├── 07_exploratory_analysis.py
│   ├── 08_statistical_analysis.py
│   └── 09_matplotlib_visualizations.py
│
├── outputs/
│   ├── figures/
│   └── tables/
│
├── tableau/
│   ├── T.Figure 1.jpg
│   ├── T.Figure 2.jpg
│   ├── T.Figure 3.jpg
│   ├── T.Figure 4.jpg
│   ├── T.Figure 5.jpg
│   ├── T.Figure 6.jpg
│   └── T.Figure 7.jpg
│
├── exercises/
│   ├── Exercise_01.pdf
│   ├── Exercise_04.pdf
│   ├── Exercise_07.pdf
│   └── Exercise_11.pdf
│
└── ai-conversations/
    ├── find-ai-conversation.pdf
    ├── clean-ai-conversation.pdf
    ├── analyze-ai-conversation.pdf
    ├── visualize-ai-conversation.pdf
    └── present-ai-conversation.pdf
```

`outputs/figures/` contains the seven original Python figures. `outputs/tables/` contains the original analytical tables and reports. Retain the actual filenames produced by the scripts; this README does not rename output files.

## 5. Requirements

The project uses Python and the packages listed in `requirements.txt`. Install the versions specified there. If versions are not pinned, record the environment used for the final reproducibility check.


## 6. Installation

Clone the GitHub repository:

```bash
git clone https://github.com/Simone-Saad/Superalloy_Fatigue_Analysis.git
cd Superalloy_Fatigue_Analysis
```

Alternatively, download the repository using **Code → Download ZIP** on GitHub, extract it, and open the extracted project folder.

### Create and activate a virtual environment

On Windows (Command Prompt):

```bash
python -m venv .venv
.venv\Scripts\activate
```

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 7. Run the analysis

Run scripts from the repository root, in numerical order:

```bash
python scripts/01_environment_check.py
python scripts/02_import_data.py
python scripts/03_inspect_data.py
python scripts/04_data_quality.py
python scripts/05_clean_data.py
python scripts/06_feature_engineering.py
python scripts/07_exploratory_analysis.py
python scripts/08_statistical_analysis.py
python scripts/09_matplotlib_visualizations.py
```

Each stage may depend on outputs from earlier stages. Confirm that the raw workbook is present at the expected path. Check each script's exit status, validation messages, row counts, and generated files; do not assume successful reproduction merely because a script starts.

## 8. Data preparation

The cleaning workflow distinguishes the complete cleaned dataset from the primary analytical population. The documented checks include a nonnumeric fatigue-life entry, runouts, force-controlled observations, an overlap between exclusion categories, blank dwell-duration fields addressed using the source workbook's instructions, structurally inapplicable phase fields, and genuinely unreported measurements.

The nonnumeric value is flagged rather than replaced with an invented value. The overlap is counted once in the distinct exclusion total. Unreported measurements are not fabricated or statistically imputed. Consult Exercise 4, the cleaning script, and `excluded_primary.csv` for the criteria and record-level traceability.

## 9. Statistical methods and interpretation

The analysis includes descriptive statistics, subgroup comparisons, Spearman rank correlations, OLS models with HC3 robust standard errors, adjusted SX/DS fatigue-life ratios, confidence intervals, and progressive experimental-condition matching.

The regression response is log10 fatigue life. Adjusted ratios are obtained by exponentiating the relevant log10-scale crystal-structure coefficient.

The data are observational and compiled from laboratory experiments. HC3 robust standard errors address heteroskedasticity; they do not remove possible study-level clustering, unmeasured confounding, differences between alloys, or other source-data limitations. Results are condition-specific laboratory associations, not causal effects or qualified service-life estimates.

## 10. Visualisations

The seven Python/Matplotlib figures are paired with Tableau visualisations:

| Python figure | Tableau image | Subject |
|---|---|---|
| Figure 1 | `tableau/T.Figure 4.webp` | Experimental coverage |
| Figure 2 | `tableau/T.Figure 5.webp` | Fatigue-life distribution |
| Figure 3 | `tableau/T.Figure 2.webp` | Mechanical strain and fatigue life |
| Figure 4 | `tableau/T.Figure 3.webp` | Temperature and fatigue life |
| Figure 5 | `tableau/T.Figure 1.webp` | Median fatigue life by method |
| Figure 6 | `tableau/T.Figure 6.webp` | Adjusted fatigue-life ratios |
| Figure 7 | `tableau/T.Figure 7.webp` | Experimental-condition overlap |

The Tableau filenames follow the proposed naming scheme. Confirm that each image is saved under the matching filename before publishing. The Tableau images are alternate presentations of the same analytical results, not seven additional independent analyses.

Exercise 7 documents the tool comparison. Exercise 11 documents contrast, colour-blind safety, alternative text, and recommended accessibility improvements. Recommendations must not be described as implemented changes unless they have actually been made.

## 11. Exercises and project documentation

The `exercises/` directory contains the course evidence for:

- Exercise 1 — Learning Agreement.
- Exercise 4 — Data quality assessment and cleaning.
- Exercise 7 — Tests with Python/Matplotlib and Tableau.
- Exercise 11 — Accessibility review of the seven chart pairs.

The main project PDF is `SuperAlloy_for_Jet_Engine (Initial Draft)`. We will replace draft files with final versions.

## 12. Generative AI use

The project follows the course's Module 2 Learning Agreement across Find, Clean, Analyze, Visualize, and Present. AI-assisted work must be declared accurately in Appendix A. Code, transformations, statistical outputs, interpretations, and visualisations must be independently checked by the author. Numerical results must be reproducible from the project data and scripts.

This README does not replace the required AI-use appendix or the preservation of complete AI conversations. Add actual conversation links or exports, and disclose any Restricted use with the required explanation.

## 13. Attribution and licences

Source dataset attribution:

**Neu, Richard W. (2022).** Dataset deposited on Zenodo. DOI: [10.5281/zenodo.7476962](https://doi.org/10.5281/zenodo.7476962). The project identifies the source-data licence as CC BY 4.0.

The source dataset retains its own licence and attribution requirements. The repository `LICENSE` applies to original project materials created by the author, to the extent the author has rights to license them. Third-party software, data, images, and other third-party materials remain subject to their own licences.

When reusing or adapting the source data, retain attribution, identify the source licence, and indicate modifications as required by CC BY 4.0.

## 14. Limitations

This project analyses laboratory fatigue observations. Available variables and limited overlap in recorded experimental conditions constrain direct SX/DS comparisons. The project does not establish actual engine operating hours, component service life, a universal ranking of materials, causal effects of individual factors, or performance under a complete operational engine mission profile.

## 15. Author

**Saad Rashid**  
Data Visualization 2026/27

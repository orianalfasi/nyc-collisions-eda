# NYC Motor Vehicle Collisions – Exploratory Data Analysis (2024–2026)

Exploratory Data Analysis project for **Lab in Data Analysis (62010)** examining 259,430 motor vehicle collisions in New York City (2024–2026), enriched with daily weather data from Open-Meteo.

## Research Questions
1. **When and where do most crashes happen?** (Borough distribution, day-of-week patterns, and hourly peaks)
2. **What factors are associated with severe crashes?** (Severity rates by borough and top contributing factors in severe/fatal collisions)
3. **Is the share of e-bikes and e-scooters in crashes increasing?** (Monthly micromobility share and seasonality)
4. **Did crashes change inside the Manhattan Congestion Relief Zone after Jan 2025?** (Pre/post Jan 5, 2025 comparison using a bounding-box proxy)
5. **Does weather affect the number of crashes?** (Rain/snow/temperature impact and daily correlation matrix)

## Repository Structure
```text
nyc-collisions-eda-main/
├── data/
│   ├── raw/                        # Original source CSV (gitignored if large)
│   ├── external/
│   │   └── nyc_weather_daily.csv   # Cached daily NYC weather from Open-Meteo
│   └── processed/
│       ├── crashes_renamed.parquet
│       ├── crashes_clean.parquet
│       └── crashes_enriched.parquet
├── figures/
│   ├── q1_crashes_by_hour.png
│   ├── q2_top_factors_severe.png
│   ├── q3_micromobility_share.png
│   ├── q4_crz_proxy_comparison.png
│   └── q5_weather_correlation.png
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_feature_engineering_and_merge.ipynb
│   └── 04_eda_and_viz.ipynb
├── .gitignore
├── README.md
└── requirements.txt
```

## Setup & How to Run
Create a local virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt nbconvert ipykernel requests
```

Execute the notebooks in order:

```bash
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_understanding.ipynb
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/02_data_cleaning.ipynb
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/03_feature_engineering_and_merge.ipynb
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/04_eda_and_viz.ipynb
```

## Key Data & Methodology Notes
* **Dataset size:** 259,430 rows (29 original columns → 44 cleaned → 65 enriched).
* **Missing boroughs:** 35,730 rows (13.77%) remain missing after ZIP-mode imputation and are kept as `<NA>` / `Unknown` rather than dropped.
* **Severity breakdown:** 55.77% No Injury (`144,693`), 43.97% Injury (`114,063`), and 0.26% Fatal (`674`).
* **Weather coverage:** 0.0% missing after merging daily Open-Meteo weather data on `crash_date_dt`.
* **Limitations:**
  * Micromobility flags rely on keyword matching across free-text `vehicle_type_1`–`vehicle_type_5` fields.
  * The Manhattan Congestion Relief Zone (`in_manhattan_crz_proxy`) uses an approximate bounding box rather than the official polygon.
  * Hour `00:00` shows a notable spike in crash counts, which may reflect default/placeholder timestamps in raw reports.

## Team
* Orian Alfasi
* Ido Rotner

## AI Disclosure
AI assistants (Gemini) were used during this project to help draft notebook structure, boilerplate cleaning/feature-engineering/visualization code, execution troubleshooting in Antigravity IDE, and initial presentation outlines. All data choices, methodological assumptions (including the 13.77% missing borough rate, keyword-based micromobility flags, and the Manhattan CRZ bounding-box proxy), outputs, and the live oral Q&A were verified and are owned by the team (Orian Alfasi and Ido Rotner).
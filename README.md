# NYC Motor Vehicle Collisions – Exploratory Data Analysis

Final project for **Lab in Data Analysis (62010)**.

## Dataset
**Motor Vehicle Collisions – Crashes**, NYC Open Data (NYPD).
Each row is one police-reported crash in New York City: date and time, location (borough, ZIP code,
coordinates, street), people injured and killed (pedestrians, cyclists, motorists), and the vehicle type and
contributing factor for up to five vehicles.

- Source: https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95
- Downloaded: 259,430 crashes, 2024-01-01 to 2026-12-23, 29 columns.
- Analysis period: 2024-01-01 to 2026-11-30 (254,167 crashes after cleaning; December 2026 is still incomplete).

## Research questions
1. When and where do most crashes happen?
2. What factors are associated with crashes that injure or kill people?
3. Is the share of e-bikes and e-scooters in crashes increasing?
4. Did crashes change inside the Manhattan congestion pricing zone after the toll began (January 2025)?
5. Does weather affect the number of crashes?

## Main notebook
**`notebooks/NYC_Collisions_EDA.ipynb`**: the full analysis, from loading to conclusions:
data understanding → cleaning → transformation → merging → exploration → research questions → aggregation → insights.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/orianalfasi/nyc-collisions-eda/blob/main/notebooks/NYC_Collisions_EDA.ipynb)

**Run it:** locally, `pip install -r requirements.txt`, open the notebook from the `notebooks/` folder and run all cells (about one minute).
In Google Colab, click the badge and choose *Runtime › Run all*: the first code cell downloads this repository with its data.

## Repository structure
```
data/
  raw/         crashes_2024_onward.csv – original download (~70 MB)
  external/    weather_nyc_daily.csv, borough_population.csv
  processed/   cleaned data (parquet), created by the notebook
notebooks/     NYC_Collisions_EDA.ipynb (the full analysis), make_slide_figures.py (presentation charts)
NYC_Collisions_EDA_presentation.pptx   the presentation slides (20 slides)
figures/       all plots exported by the notebook (PNG) + one interactive HTML chart;
               presentation/ (large-font slide versions, made by notebooks/make_slide_figures.py)
```

## External data
| File | Source | Used for |
|---|---|---|
| `weather_nyc_daily.csv` | Open-Meteo historical weather API (ERA5 reanalysis): daily precipitation, mean temperature, snowfall and max wind speed for west Manhattan / Central Park | Weather question |
| `borough_population.csv` | US Census 2020 population and land area by borough | Per-resident rates |
| US federal holidays | Python `holidays` package | Daily context |

## How to get the crash data again
```
https://data.cityofnewyork.us/resource/h9gi-nx95.csv?$where=crash_date>='2024-01-01T00:00:00'&$limit=1000000
```

## Setup
```
pip install -r requirements.txt
jupyter notebook
```
Open `notebooks/NYC_Collisions_EDA.ipynb` and run all cells (about one minute).

## Key findings
1. Crashes peak in the weekday afternoon, but a crash at 3–4 AM is ~4.7x more likely to be fatal than at 4 PM.
2. Pedestrians are 19% of the injured but 54% of the dead (where the road-user group is recorded).
3. E-scooter crashes rose 29% (Jan–Nov 2024 → 2026) while total crashes fell 7.6%.
4. No clear change in the number of crashes inside the congestion pricing zone compared with the rest of Manhattan.
5. Daily weather barely changes the number of crashes (snow days have 10% fewer injuries); injuries follow the season, with 21% more people injured per day in summer than in winter.
6. Reporting changes during the period (factor coding in April 2025, missing locations in 2024) would create false trends if not handled.

## Team
- Orian Alfasi
- Ido Rotner

## AI disclosure
AI assistants (Gemini and Claude) were used during this project to help draft notebook structure, cleaning,
feature-engineering and visualization code, to troubleshoot execution, and to draft the presentation outline.
All data choices, methodological assumptions, numbers and conclusions were checked and are owned by the team
(Orian Alfasi and Ido Rotner), who are fully responsible for the oral presentation and Q&A.

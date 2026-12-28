# NYC Motor Vehicle Collisions – Exploratory Data Analysis

Final project for **Lab in Data Analysis (62010)**.

## Dataset
**Motor Vehicle Collisions – Crashes**, NYC Open Data (NYPD).
Each row is one police-reported crash in New York City: date and time, location
(borough, ZIP code, coordinates, street), people injured and killed (pedestrians,
cyclists, motorists), and the vehicle type and contributing factor for up to five vehicles.

- Source: https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95
- Scope of this project: crashes from **2024-01-01** onward.

## Research questions
1. When and where do most crashes happen?
2. What factors are associated with severe crashes?
3. Is the share of e-bikes and e-scooters in crashes increasing?
4. Did crashes change inside the Manhattan congestion relief zone after congestion pricing began (January 2025)?
5. Does weather affect the number of crashes?

## Repository structure
```
data/
  raw/         original download (CSV, ~70 MB)
  external/    additional datasets for merging (weather, congestion zone)
  processed/   cleaned data (parquet)
notebooks/     working notebooks, combined into the final notebook
figures/       exported plots for the presentation
```

## Getting the data
The raw file is included in `data/raw/crashes_2024_onward.csv` (259,430 crashes, 2024-01-01 to 2026-12-23).
It was downloaded from the NYC Open Data API with this query:

```
https://data.cityofnewyork.us/resource/h9gi-nx95.csv?$where=crash_date>='2024-01-01T00:00:00'&$limit=1000000
```

## Setup
```
pip install -r requirements.txt
jupyter notebook
```

## Team
- Orian Alfasi
- Ido Rotner

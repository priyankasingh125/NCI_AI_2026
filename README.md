# Chicago Transportation Demand Prediction

NCI Programming for Artificial Intelligence  -  Group TABA Project.

## Project Overview

This project investigates daily transportation demand in Chicago across:

- Conventional taxi services
- Ride-hailing services
- Chicago Transit Authority (CTA) bus and rail services
- Divvy bikeshare services

The project combines historical transportation demand, weather observations,
calendar patterns and public holidays to investigate next-day transportation
demand forecasting using machine learning.

The research evaluates whether incorporating weather and alternative
transportation modes improves predictive performance compared with
historical demand and calendar-based models.

## Research Objectives

- Analyse transportation demand before and after the COVID-19 pandemic.
- Develop an integrated and reproducible data processing pipeline.
- Implement next-day transportation demand forecasting models.
- Compare statistical baselines and machine learning algorithms.
- Investigate the incremental predictive value of weather, CTA and Divvy data.
- Evaluate the relationship between holidays and transportation demand.
- Investigate prediction errors and unusual demand patterns.
- Assess model generalisation using chronological evaluation.

## Repository Layout

| Folder | Contents |
|---|---|
| datasets/ | Daily CSV snapshots acquired from source APIs and archives |
| src/acquisition/ | Data acquisition and download scripts |
| src/validation/ | Command-line data validation utilities |
| local_pipeline/ | Integrated data processing and machine learning pipeline |
| local_pipeline/database/ | SQLite database implementation |
| local_pipeline/ingestion/ | Data ingestion and provenance |
| local_pipeline/validation/ | Data quality validation |
| local_pipeline/wrangling/ | Data transformation and integration |
| local_pipeline/models/ | Machine learning implementation |
| local_pipeline/evaluation/ | Model evaluation and research analysis |
| local_pipeline/outputs/ | Generated results, metrics and visualisations |
| local_pipeline/docs/ | Supporting technical documentation |
| analysis/ | Weather sensitivity analysis (descriptive study, separate from forecasting) |
| report_materials/ | Technical evidence package for the report |
| legacy/ | Original proof-of-concept scripts |

## Data Coverage

| Dataset | Available years |
|---|---|
| Taxi | 2016-2019, 2023-2025 |
| CTA bus and rail | 2016-2019, 2023-2025 |
| Ride-hailing | 2019, 2022-2025 |
| Weather | 2016-2025 |
| Divvy bikeshare | 2019, 2023-2025 |

The principal comparative study periods are:

- Pre-pandemic: 2016-2019.
- Post-pandemic: 2023-2025.

Comparisons are subject to the availability of individual datasets.

Chicago publishes no ride-hailing data before 1 November 2018. The
2022 ride-hailing file lies outside the study periods: it is loaded
into `raw_ridehail` but not into `processed_daily_transport`.
Combined taxi and ride-hailing totals therefore exist for 1,461 days
(2019 and 2023-2025).
The 2020-2022 period is excluded from the principal comparative study.

Missing observations are not automatically interpreted as zero demand.

## System Architecture

The integrated workflow comprises:

1. Data acquisition.
2. Source file integrity verification.
3. SQLite database initialisation.
4. Automated data ingestion.
5. Data quality validation.
6. Data wrangling and integration.
7. Feature engineering.
8. Chronological dataset preparation.
9. Machine learning model training.
10. Model performance evaluation.
11. Feature importance analysis.
12. Prediction error analysis.
13. Holiday impact analysis.
14. Statistical comparison of feature configurations.
15. Research visualisation and reporting.

These functional activities are implemented through the integrated
19-stage execution pipeline.

## Quick Start

Python 3.11 or newer.

Run the following commands from the repository root.

### Windows

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r local_pipeline/requirements.txt
```




### macOS or Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r local_pipeline/requirements.txt
```




### Execute the Data Pipeline

```powershell
.venv\Scripts\python.exe local_pipeline/run_pipeline.py
```




This initialises the database, ingests the available daily CSV files,
validates the data and constructs the processed transportation dataset.

### Execute the Full Integrated Pipeline

```powershell
.venv\Scripts\python.exe local_pipeline/run_full_pipeline.py
```




The full pipeline executes the configured data processing, modelling,
evaluation and research analysis stages.

The pipeline reads existing CSV snapshots and does not automatically
download additional source datasets.

On macOS or Linux, replace .venv\Scripts\python.exe with
.venv/bin/python.

### Automated Tests

```powershell
.venv\Scripts\python.exe -m pytest
```




The acquisition tests also require the requests package.

## Database Integration

SQLite is used to integrate transportation and weather datasets.

The database implementation supports:

- Raw source data preservation.
- Source file provenance.
- SHA-256 integrity verification.
- Duplicate and overlapping data checks.
- Data quality validation.
- Daily transportation data integration.
- Derived analytical datasets.

Divvy daily trip counts are loaded into raw_divvy and incorporated
into the divvy_trips column of processed_daily_transport.

The combined taxi and ride-hailing forecasting target, total_trips,
is distinct from CTA ridership and Divvy trip counts.

Database design and validation rules are documented in
[local_pipeline/README.md](local_pipeline/README.md).

Research and implementation decisions are documented in
[local_pipeline/DECISIONS.md](local_pipeline/DECISIONS.md).

## Machine Learning Methodology

The repository contains two complementary forecasting approaches.

### 1. Individual Transportation Demand Forecasting

The original machine learning pipeline investigates individual
transportation demand targets, including taxi, ride-hailing and CTA
ridership.

Implemented models include:

- Training Mean baseline.
- Naive Previous Day baseline.
- Linear Regression.
- Random Forest.
- Gradient Boosting.

The methodology includes:

- Next-day demand forecasting.
- Chronological training and testing.
- Historical demand lag features.
- Rolling demand averages.
- Calendar and holiday features.
- Historical weather features.
- Baseline versus weather comparisons.

Evaluation metrics include:

- Mean Absolute Error (MAE).
- Root Mean Squared Error (RMSE).
- R-squared.
- Mean Absolute Percentage Error (MAPE) in prediction error analysis.

Additional research analyses include:

- Feature importance.
- Permutation importance.
- Actual versus predicted demand.
- Prediction error investigation.
- Demand-level error analysis.
- Outlier investigation.
- Holiday impact analysis.
- Weekday-adjusted holiday analysis.
- Individual holiday analysis.
- Research visualisations.

### 2. Combined Transportation Demand Forecasting

The complementary team modelling experiments predict combined
daily taxi and ride-hailing demand (total_trips).

The models include:

- Seasonal Naive baseline.
- Ridge Regression.
- Gradient Boosting.

The seasonal naive baseline uses the demand observed seven
calendar days earlier.

The experiments investigate the incremental predictive value of
weather, CTA public transport and Divvy bikeshare information.

## Feature Configurations

| Configuration | Features |
|---|---|
| A | Historical demand and calendar features |
| B | Configuration A plus historical weather |
| C | Configuration A plus historical weather and CTA |
| D | Configuration A plus historical CTA |
| E | Configuration D plus historical Divvy |
| F | Configuration A plus historical Divvy |

Historical demand features include:

- One-day lag.
- Seven-day lag.
- Fourteen-day lag.
- Seven-day rolling mean.
- Fourteen-day rolling mean.

Calendar features include:

- Day of week.
- Month.
- Weekend indicator.
- US federal holiday indicator.

Weather features include lagged observations of:

- Mean temperature.
- Precipitation.
- Snowfall.
- Maximum wind speed.

CTA features include historical bus and rail boardings.

Divvy features include:

- divvy_trips_lag_1
- divvy_trips_lag_7

The use of historical observations is intended to prevent direct
target-day information leakage.

## Chronological Evaluation

The combined transportation demand experiments use the following
chronological partitions:

| Partition | Period | Eligible days |
|---|---|---:|
| Training | 2023 | 351 |
| Validation | 2024 | 366 |
| Final test | 2025 | 365 |

The initial training period excludes days without sufficient
historical observations for lag and rolling features.

Hyperparameters are selected using validation MAE.

For the final A-D evaluation, the selected model settings are used
to refit models on the combined training and validation periods
before evaluating performance on 2025.

The Divvy E and F experiments remain validation-only experiments.

The individual transportation demand experiments use their own
chronological evaluation methodology and must not be directly
confused with the combined-demand experiment partitions.

## Selected Model Hyperparameters

### Ridge Regression

- Alpha: 10.0.

### Gradient Boosting

- Learning rate: 0.05.
- Maximum iterations: 300.
- Maximum leaf nodes: 15.
- Minimum samples per leaf: 10.

Random seed: 42.

## Team Modelling Commands

### Training and Validation

```powershell
.venv\Scripts\python.exe local_pipeline/run_modelling.py
```




### Model Evaluation and Visualisation

```powershell
.venv\Scripts\python.exe local_pipeline/run_evaluation.py
```




### Divvy Feature Experiments

```powershell
.venv\Scripts\python.exe local_pipeline/run_divvy_experiment.py
```




### Final Holdout Evaluation

The selected A-D model settings were evaluated once on the 2025 holdout
period, under decision 42 of `local_pipeline/DECISIONS.md`. The run used
this script, from a clean worktree of commit `45d7361`:

```bash
COMMIT=45d7361 bash report_materials/evidence/final_test_2025_2026-12-17/run_final_evaluation.sh
```

The script builds a fresh database and checks that the 2024 validation results
are reproduced byte for byte. It then runs
`run_modelling.py --evaluate-test --outputs local_pipeline/outputs/final_test_2025`,
which stops before any 2025 prediction if the selected settings differ from
decision 33. Next come the evaluation tables and the supplementary WAPE. The
results are preserved in `local_pipeline/results/final_test_2025/`. The script
refuses to run again once that folder exists.




The final test period must not be used for further hyperparameter
selection or iterative model optimisation.

## Research Results

### Final 2025 Holdout Performance

> **Verified, 17 December 2026.** This table was first published on 15 December (commit `fd7125a`) with no
> output behind it, and the two CSV files supplied for it hold only individual-mode experiments (issue 16 in
> `report_materials/11_open_issues.md`). The A-D evaluation was then run once with the frozen settings of
> decision 33, following the protocol recorded beforehand in decision 42. All 27 figures below agree with that
> run at two decimals, so no discrepancy was found. Source: `local_pipeline/results/final_test_2025/metrics.csv`;
> comparison: `report_materials/evidence/final_test_2025_2026-12-17/comparison_with_published_readme.csv`.
> Because the table had been published before the run, 2025 was not unseen: these numbers are a verification,
> not a blind first evaluation. E and F are not evaluated on 2025.

Combined daily taxi and ride-hailing demand.

| Model | Configuration | MAE | RMSE | sMAPE (%) |
|---|---|---:|---:|---:|
| Seasonal Naive | Baseline | 18753.14 | 30119.66 | 6.94 |
| Ridge | A | 10388.05 | 15542.18 | 3.91 |
| Ridge | B | 10419.71 | 15500.71 | 3.92 |
| Ridge | C | 10235.17 | 14485.59 | 3.85 |
| Ridge | D | 10197.63 | 14665.74 | 3.85 |
| Gradient Boosting | A | 10775.04 | 15360.23 | 4.02 |
| Gradient Boosting | B | 12245.77 | 16834.40 | 4.54 |
| Gradient Boosting | C | 12411.50 | 17318.31 | 4.62 |
| Gradient Boosting | D | 12045.59 | 17299.30 | 4.48 |

Ridge Configuration D achieved the lowest observed MAE among
the evaluated A-D configurations on the 2025 holdout period.

Its MAE was approximately 45.62% lower than the seasonal naive
baseline.

Ridge Configuration C achieved the lowest observed RMSE.

WAPE is reported as a supplementary metric (decision 42). It is not one of
the frozen metrics (MAE, RMSE, sMAPE; decision 17) and selected nothing.
Source: `local_pipeline/results/final_test_2025/supplementary_wape_test.csv`.

| Model | Configuration | WAPE (%), supplementary |
|---|---|---:|
| Seasonal Naive | Baseline | 6.82 |
| Ridge | A | 3.78 |
| Ridge | B | 3.79 |
| Ridge | C | 3.72 |
| Ridge | D | 3.71 |
| Gradient Boosting | A | 3.92 |
| Gradient Boosting | B | 4.45 |
| Gradient Boosting | C | 4.51 |
| Gradient Boosting | D | 4.38 |

These results indicate that historical demand, calendar information
and lagged CTA observations provide useful predictive information
for combined transportation demand with Ridge Regression. The CTA gain
is smaller than on 2024 validation: Ridge MAE fell 1.8% from A to D,
against 10.8% in 2024. For gradient boosting, adding CTA raised the
2025 MAE (A to D by 11.8%).

Weather features did not consistently improve predictive performance.
The answers to the questions fixed before the test (decision 36) are in
`report_materials/04_experimental_results.md` 4.11.

### Divvy Validation Experiments

The following results are based on the 2024 validation period and
the cleaned Divvy counts (decision 41). Source:
`local_pipeline/results/divvy_supplementary_cleaned/metrics.csv`; the
earlier run on raw counts is kept in `local_pipeline/results/divvy_supplementary/`.

| Model | Configuration | MAE |
|---|---|---:|
| Ridge | A | 12651.60 |
| Ridge | D | 11289.72 |
| Ridge | E | 11221.78 |
| Ridge | F | 13071.99 |
| Gradient Boosting | A | 12667.65 |
| Gradient Boosting | D | 12646.56 |
| Gradient Boosting | E | 12339.42 |
| Gradient Boosting | F | 13217.24 |

Adding Divvy features to Configuration D improved validation MAE
for both Ridge Regression and Gradient Boosting.

The improvement was approximately:

- Ridge Regression: 0.60%.
- Gradient Boosting: 2.43%.

For gradient boosting the 95% block-bootstrap interval of the
paired MAE difference (-38.8 to 745.1) includes zero; for Ridge it
does not (31.4 to 104.6). On the raw counts the reductions were
0.61% and 3.62%.

However, adding Divvy to Configuration A without CTA features
did not improve validation MAE for either model.

The results suggest that the predictive contribution of Divvy
depends on the accompanying feature configuration and model.

The Divvy experiments have not been independently evaluated
on the 2025 holdout period.

## Statistical Evaluation

The Divvy experiments include paired comparisons of daily
absolute prediction errors.

A block-bootstrap approach is used to estimate uncertainty
while accounting for temporal dependence.

The experiment settings include:

- Seven-day bootstrap blocks.
- 5,000 bootstrap resamples.
- 95% confidence intervals.
- Random seed 42.

Positive paired MAE reductions indicate improved predictive
performance for the second configuration in the comparison.

These results describe predictive associations and do not
establish causal relationships between transportation modes.

## Weather Sensitivity Analysis

A separate descriptive study (Muireann, `analysis/weather_sensitivity.py`)
measures how sensitive daily demand for each travel mode is to the
day's observed weather, and whether that sensitivity changed between
2019 (pre-COVID) and 2023-24 (post-COVID). It tests hypotheses H1-H3:
which modes are weather-sensitive, whether the sensitivity changed after
COVID, and whether heavy rain shifts trips between modes. A weekday
versus weekend comparison is an exploratory follow-up.

For each mode (Divvy, CTA bus, CTA rail, taxi, rideshare, for-hire) and
each period, log daily trips are regressed on calendar terms and the
day's weather (precipitation, snowfall, wind, temperature bands), with
Newey-West standard errors (7 lags). Effects are reported as percentage
changes in daily trips.

The analysis explains demand and does not forecast it. It uses same-day
weather, whereas the forecasting models use lagged weather only, so its
results are reported separately and never combined with forecasting
results.

### Execution

```powershell
.venv\Scripts\python.exe analysis/weather_sensitivity.py
```

Optional arguments: `--repo PATH` (repository root) and `--out PATH`
(output folder). The run takes a few seconds and requires pandas, numpy
and matplotlib; scipy is used for one p-value if installed. statsmodels
is not needed: the regressions and standard errors are computed with
numpy. All of these are pinned in `local_pipeline/requirements.txt`.

### Inputs

The script reads the daily CSV files in `datasets/` directly, not the
SQLite database:

| Source | Files |
|---|---|
| Weather | `weather/weather_daily_2016_2025.csv` |
| CTA | `cta/cta_daily_2016_2019.csv`, `cta/cta_daily_2023_2025.csv` |
| Taxi | `taxirides/taxi_daily_2016_2019.csv`, `_2023.csv`, `_2024.csv` |
| Rideshare | every `ridehailings/ridehail_daily_*.csv` |
| Divvy | `divvy_daily_v1_draft.csv` (repository root) |

Only 2019 and 2023-2024 are used, so the 2022 ride-hailing file does
not change any result. The Divvy input is the uncleaned draft with a
member/casual split. Whether to switch to the cleaned counts
(`datasets/divvy/divvy_daily_<year>.csv` and
`divvy_rider_split_<year>.csv`) is pending Muireann's decision; the
script and its inputs are unchanged until then.

### Outputs

Written to `outputs/sensitivity/` at the repository root (not
committed): `summary.md`, `coefficients.csv`, `model_fit.csv`,
`h2_differences.csv`, `h3_heavy_rain.csv`, `weekday_weekend.csv`,
`coverage.csv` and three figures (`fig_weather_r2_gain.png`,
`report_fig1_rain_effect.png`,
`report_fig2_heavy_rain_weekday_weekend.png`).

Methodology, settings, checks and limitations are documented in
[analysis/weather_sensitivity_README.md](analysis/weather_sensitivity_README.md).

## Generated Outputs

The integrated pipeline produces research artefacts including:

- Model performance metrics.
- Hyperparameter search results.
- Experiment configuration records.
- Prediction datasets.
- Feature importance results.
- Incremental feature value comparisons.
- Residual summaries.
- Subgroup error analysis.
- Largest prediction errors.
- Correlation analysis.
- Paired MAE comparisons.
- Monthly performance comparisons.
- Holiday impact summaries.
- Actual versus predicted demand visualisations.

Principal output directories include:

```text
local_pipeline/outputs/
    divvy_integration_check/
    holiday_charts/
    modelling/
    modelling_divvy/
    final_test_2025/
```



Generated outputs can be reproduced by executing the relevant
pipeline and evaluation commands.

## Divvy Bike-share Trip Archives

Divvy publishes trip archives in a public S3 bucket:

https://divvy-tripdata.s3.amazonaws.com/

Monthly archives contain individual trip records.

The acquisition script downloads and validates the archives
without modifying their contents.

```powershell
python src/acquisition/divvy_journeys.py --start 2025-01 --end 2025-12
```




The 2025 acquisition comprises 12 monthly archives,
approximately 214 MB and 5.55 million trips.

The acquisition process includes:

- Streaming downloads to temporary .part files.
- ZIP archive integrity checks.
- CRC verification.
- CSV structure verification.
- Server file-size checks.
- MD5 verification where available.
- SHA-256 provenance records.
- Retry handling with exponential backoff.
- Revalidation of existing archives.

The archive files are stored under:

```text
datasets/divvy/<year>/
```



ZIP archives are excluded from Git version control.

The acquisition provenance record is maintained in:

```text
datasets/divvy/divvy_manifest.csv
```



This manifest records source URLs, file names, file sizes,
SHA-256 hashes, server metadata, acquisition timestamps,
validation status, CSV headers and row counts.

Running the acquisition command again revalidates existing
archives and retries missing or invalid downloads.

- A month that fails is reported and the next month is still tried.
  The command exits with code 1 unless every month is valid.
- Valid archives already on disk and unchanged since the manifest
  recorded them are not downloaded again.
- Archives are never extracted or modified. macOS metadata entries
  (`__MACOSX/`, `._name`) are ignored when the single trip CSV is checked.
- Retries are controlled with `--max-attempts` and `--base-delay`.
  The 2025 download takes about 5 minutes.

## Divvy Daily Trip Aggregation

Daily trip counts are generated using:

```powershell
python src/acquisition/divvy_daily_counts.py --start 2025-01 --end 2025-12
```




The same command supports other available years from 2018.

For example:

```powershell
python src/acquisition/divvy_daily_counts.py --start 2019-01 --end 2019-12
```




Daily files are stored in:

```text
datasets/divvy/divvy_daily_<year>.csv
```



Each file contains:

- date
- divvy_trips

with one row per calendar day of the months requested; days without
trips are 0. The committed files cover 2019 and 2023-2025.

Trips are assigned to their start date, consistent with the
taxi and ride-hailing daily aggregation methodology.

Historical Divvy archives through 2019 were published quarterly.
From April 2020, the supported archives are monthly.

For monthly archives, trips may be filed according to their
end month. The aggregation process therefore also checks the
following archive to capture trips beginning on the final day
of the requested period.

Where the following archive is unavailable, the final day's
count may be incomplete and the manifest records this condition.

By default the daily counts are cleaned while the archives are
streamed (`src/acquisition/divvy_cleaning.py`, DECISIONS.md
decision 41). Each trip is removed by the first rule that applies:
unreadable start time, duplicate trip id, test, repair, warehouse
or bike-checking station, under 60 seconds, unknown rider type.
Negative durations and trips over 24 hours are kept, and `--raw`
counts every row instead. Between 0.005% (2019) and 2.7% (2025)
of the trips are removed: in 2019 only test-station trips, in
2023-2025 almost all of them trips under 60 seconds.
`datasets/divvy_cleaned/` compares raw and cleaned counts.

Trips that started before the first month requested are not
counted (53 on 31 December 2024 for the 2025 file); the log
reports them. A member/casual split of the trips kept is written
to `datasets/divvy/divvy_rider_split_<year>.csv`.

By default each archive is downloaded from S3 to a temporary file,
counted as a stream and deleted, so the ZIP archives need not be
kept; `--source disk` reads the archives in `datasets/divvy/<year>/`
instead. Each archive's SHA-256 is checked against
`datasets/divvy/divvy_manifest.csv`, and a month whose archive
differs is skipped. The command exits with code 1 unless every
requested month is counted. Q1 2020 and years before 2018 are not
supported. A full year downloads about 100 MB (2019) to 230 MB
(2025) and takes about 1 to 5 minutes.

The daily aggregation provenance record is maintained in:

```text
datasets/divvy/divvy_daily_manifest.csv
```

It records, per month, the source archive and its SHA-256, the days
and trips counted, how many trips came from other archives, and
`last_day_complete`.



The daily Divvy datasets are integrated into the SQLite database
and used in the complementary forecasting experiments.

## Integration and Execution Status

The original transportation demand pipeline, team modelling
experiments and Divvy feature experiments have been integrated
into a common execution workflow.

Integration branch:

```text
final-team-integration
```



Integration commit:

```text
8048ae7
```



Commit description:

```text
Integrate team and Divvy modelling into full pipeline
```



The integration commit was successfully pushed to GitHub.

### Execution Verification

| Verification | Result |
|---|---|
| Original pipeline execution | 15 stages completed |
| Integrated pipeline execution | 19 of 19 stages completed |
| Integrated execution date | 15 December 2026 |
| Integrated execution time | 2.87 minutes |
| Automated tests | 183 passed (17 December 2026, with the ten D42 tests; 173 after the merge into `feature/divvy_with_models` on 16 December; 158 at the integration run of 15 December) |
| Team model validation | Completed |
| Divvy feature experiments | Completed on validation data |
| A-D final holdout evaluation | Completed on 2025 data; run once under decision 42 on 17 December 2026 and preserved in `local_pipeline/results/final_test_2025/` |
| Integration branch push | Successful |

The final holdout evaluation was executed separately from the
standard integrated pipeline.

## Research Limitations

- Transportation dataset availability differs between study periods.
- The principal comparative study excludes 2020-2022.
- Divvy coverage is limited to the available yearly daily datasets.
- Divvy configurations E and F have only been evaluated on validation data.
- Historical weather observations are not equivalent to operational
  weather forecasts.
- The publication delays of source transportation and weather data
  have not been established.
- The experiments represent retrospective next-day forecasting
  rather than a verified real-time operational forecasting system.
- Holiday and transportation-mode relationships are observational
  and do not establish causality.
- Daily aggregation does not capture intraday or neighbourhood-level
  transportation demand patterns.
- Taxi and ride-hailing daily counts aggregated by the source API
  are stored as raw inputs. Acceptance of this interpretation of
  raw data remains subject to lecturer confirmation.

## Future Work

Potential extensions include:

- Independent holdout evaluation of Divvy feature configurations.
- Operational weather forecast integration.
- Real-time transportation data availability assessment.
- Event and school holiday features.
- Intraday and geographical demand forecasting.
- Additional time-series forecasting methods.
- Automated monitoring of model performance and data drift.

## Conclusion

The project demonstrates an integrated and reproducible machine
learning workflow for analysing and forecasting daily transportation
demand in Chicago.

Historical demand and calendar information provide an effective
forecasting foundation. Lagged CTA information improves performance
in selected combined-demand experiments, while weather and Divvy
features provide configuration-dependent predictive value.

The integrated pipeline combines data engineering, machine learning,
chronological evaluation, statistical analysis and research
visualisation within a common repository.

## Supporting Documentation

- [Local Pipeline README](local_pipeline/README.md)
- [Technical and Research Decisions](local_pipeline/DECISIONS.md)
- [Weather Sensitivity Analysis](analysis/weather_sensitivity_README.md)
- [Report evidence package](report_materials/README.md)

Academic project developed for the Programming for Artificial
Intelligence module at National College of Ireland.

**To be confirmed with the lecturer:** taxi data (and later ride-hailing) is aggregated to
daily counts by the API server before we receive it. We store those counts as our raw data.

# Battery State-of-Charge Estimation

A Python project that explores lithium-ion battery data and estimates state of charge (SOC) using measured operating conditions.

## Project goals

- Inspect and clean battery charge/discharge data.
- Compare a simple linear-regression baseline with a gradient-boosting model.
- Evaluate predictions on battery cycles excluded from training.
- Report model errors and limitations transparently.

## Dataset

Source: [EV Lithium Ion Battery State of Charge Dataset](https://doi.org/10.17632/7dkmgbspfg.2), Mendeley Data.

The dataset contains battery measurements such as voltage, current, temperature, time, and SOC. Please refer to the dataset record for its license and citation information.

## Methods

The baseline is a linear regression using measured voltage and cycle type.

The improved model is a `HistGradientBoostingRegressor` using:

- Measured voltage
- Measured current
- Ambient temperature
- Time
- Time interval (`Delta t`)
- Charge/discharge type

The data is split by `Cycle_Number` using `GroupShuffleSplit` so rows from the same cycle do not appear in both training and test sets.

Cumulative amp-hour features are excluded to reduce the risk of target leakage.

## Data preparation

- Removed `Current_Mod` from the analysis because 91.5% of its values were missing.
- Excluded one voltage reading above 5 V as an anomalous observation.
- Clipped SOC values to the physical range of 0–100 and retained the original values in `soc_original`.

The original downloaded dataset is left unchanged.

## Results

| Model | MAE (SOC points) | RMSE (SOC points) |
|---|---:|---:|
| Linear regression baseline | 14.293 | 17.249 |
| HistGradientBoostingRegressor | 2.464 | 4.485 |

For the improved model, charge test data had an MAE of 2.601 points (121,474 rows), while discharge test data had an MAE of 0.684 points (9,404 rows).

At charge SOC 80–100, MAE was 7.191 points and mean bias was -6.889 points, indicating underestimation near full charge.

## Limitations

These results are from one grouped train/test split of this dataset. They do not establish performance on other battery cells, chemistries, or measurement systems. Performance is weaker near full charge during charging.

## Files

- `explore_data.py` — inspect, clean, and visualize the dataset
- `baseline_model.py` — linear-regression baseline
- `improved_model.py` — gradient-boosting model and evaluation plots
- `model_evaluation.png` — prediction and error plots

The dataset file is not included in this repository. Download it from the source above and place it in the project folder before running the scripts.

# Battery State-of-Charge Estimation

A reproducible Python portfolio project exploring lithium-ion battery charge/discharge measurements and estimating state of charge (SOC).

## Project goals

- Inspect and clean time-series battery measurements.
- Compare a simple linear-regression baseline with a gradient-boosting regressor.
- Evaluate performance on held-out cycle numbers.
- Report errors by operating phase and SOC range, including limitations.

## Dataset

Source: [EV Lithium Ion Battery State of Charge Dataset, Mendeley Data](https://doi.org/10.17632/7dkmgbspfg.2). The dataset record lists a CC BY 4.0 license; see the source for attribution and reuse terms.

Place the downloaded Excel workbook in this project folder before running the scripts. The workbook is not included in this repository.

## Methods

The baseline is a linear regression model using measured voltage and cycle type. The improved model is a `HistGradientBoostingRegressor` using:

- Measured voltage
- Measured current
- Ambient temperature
- Time and time interval (`Delta t`)
- Charge/discharge indicator

Both models use an 80/20 split grouped by `Cycle_Number` with `GroupShuffleSplit` (`random_state=42`). All rows from a cycle stay in either the training set or the test set. Features such as `Ah` and `cummulative Ah` are excluded because they may encode information closely related to the SOC target.

## Data preparation

The analysis script:

- Removes `Current_Mod` from the analysis because 91.5% of its values are missing.
- Excludes one measured-voltage reading above 5 V as an anomalous observation in this dataset.
- Clips SOC to the physical range of 0–100 and retains the pre-clipped label in `soc_original`.
- Writes the processed table to `battery_clean.csv` locally.

The original workbook is not modified. The workbook and generated CSV are excluded from version control because they are large data files; download the source data separately to reproduce the analysis.

## Results

Errors are reported in SOC percentage points on one held-out cycle split.

| Model | MAE | RMSE |
|---|---:|---:|
| Linear regression baseline | 14.293 | 17.249 |
| HistGradientBoostingRegressor | 2.464 | 4.485 |

Improved-model results by cycle type:

| Cycle type | Test rows | MAE | RMSE |
|---|---:|---:|---:|
| Charge | 121,474 | 2.601 | 4.646 |
| Discharge | 9,404 | 0.684 | 1.036 |

At charge SOC 80–100, MAE is 7.191 points and mean bias is -6.889 points, indicating underestimation near full charge. The overall score should therefore be interpreted alongside the phase- and range-specific errors.

## Evaluation plots

![Exploratory SOC and voltage curves](exploratory_soc_voltage.png)

![Held-out model evaluation](model_evaluation.png)

## Run the project

Use Python from Anaconda/Spyder. Install the listed packages if they are not already available:

```bash
pip install -r requirements.txt
```

Run the scripts in this order from Spyder:

1. `inspect_dataset.py` — inspect workbook sheets, columns, and sample rows.
2. `explore_data.py` — examine data quality, create `battery_clean.csv`, and save the exploratory plot.
3. `baseline_model.py` — train and evaluate the linear baseline.
4. `improved_model.py` — train the gradient-boosting model and save evaluation plots.

## Limitations

- Results come from one grouped train/test split of one public dataset. Performance on other cells, chemistries, test equipment, or datasets has not been established.
- Error is notably higher for charging observations near full SOC.
- This is an exploratory portfolio benchmark, not a validated battery-management-system estimator.

## Citation

Please cite the dataset and follow its reuse terms when publishing or redistributing work based on it:

> Veeramsetty, V., Keerthi Sri, G. V., & Vinod Kumar, D. M. (2026). *EV Lithium Ion Battery State of Charge Dataset* (Version 2). Mendeley Data. https://doi.org/10.17632/7dkmgbspfg.2

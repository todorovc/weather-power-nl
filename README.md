# Weather and the Dutch Day-Ahead Electricity Price

**Quantifying the merit-order effect of wind and solar in the Netherlands**

SoftUni — Data Science (November 2026), final exam project.
Author: Christo Todorov

## Problem

When it is windy or sunny, cheap wind and solar power push expensive gas plants out of the
supply stack and the wholesale electricity price drops (the *merit-order effect*).
This project measures how strongly weather drives the Dutch day-ahead price and when prices
turn negative.

Research questions:
1. How much of the hourly price variation can be explained by weather (wind, solar
   radiation, temperature) and calendar effects?
2. What is the estimated price change per extra m/s of wind speed / W/m² of radiation?
3. Which conditions make negative prices likely?

## Data sources

| # | Source | Content | Licence |
|---|--------|---------|---------|
| 1 | [Ember — European Wholesale Electricity Price Data](https://ember-energy.org/data/european-wholesale-electricity-price-data) | Hourly day-ahead prices (EUR/MWh), compiled from ENTSO-E | CC BY 4.0 |
| 2 | [Open-Meteo — Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) | Hourly wind speed (100 m), shortwave radiation, temperature, cloud cover | CC BY 4.0 |

## Repository structure

```
├── data/
│   ├── raw/            # downloaded CSVs (prices + weather)
│   └── processed/      # merged dataset (not in git)
├── figures/            # exported plots
├── notebooks/
│   └── weather_power_nl.ipynb   # main deliverable
├── src/
│   ├── download_weather.py      # Open-Meteo download
│   └── data_prep.py             # load, validate, merge
├── tests/
│   └── test_data_prep.py
└── requirements.txt
```

## How to reproduce

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# The raw CSVs used in the analysis (2023-2025) are included in data/raw/,
# so steps 1-2 are only needed to refresh the data.
# 1. Prices: download the hourly zip from the Ember page above, extract the
#    Netherlands CSV and place it in data/raw/prices/
# 2. Weather:
python src/download_weather.py --start 2023-01-01 --end 2025-12-31
# 3. Merge and validate:
python src/data_prep.py
# 4. Tests:
python -m pytest
# 5. Open the notebook:
jupyter notebook notebooks/weather_power_nl.ipynb
```

## Main results (2023–2025, time-series cross-validation)

| Model | MAE (EUR/MWh) | R² |
|---|---|---|
| OLS, calendar only | 37.1 | −0.22 |
| OLS, calendar + weather | 29.5 | 0.18 |
| OLS, calendar + weather + non-linear terms | **26.5** | **0.32** |
| Logistic regression, negative prices | ROC-AUC 0.95 | |

- Each extra m/s of wind speed: about −7.0 EUR/MWh; each extra 100 W/m² of solar radiation: about
  −16.6 EUR/MWh (calendar effects held fixed).
- Negative prices occurred in 5.2 % of hours, mostly between 10:00 and 16:00, in spring and summer
  and on weekends.

See the notebook for the full analysis and its limitations.

## References

- Ember, *European Wholesale Electricity Price Data*. CC BY 4.0.
- Open-Meteo, *Historical Weather API*. CC BY 4.0.
- Sensfuß, F., Ragwitz, M., Genoese, M. (2008). The merit-order effect: A detailed analysis
  of the price effect of renewable electricity generation on spot market prices in Germany.
  *Energy Policy*, 36(8), 3076–3084.
- Cludius, J., Hermann, H., Matthes, F. C., Graichen, V. (2014). The merit order effect of wind and
  photovoltaic electricity generation in Germany 2008–2016. *Energy Economics*, 44, 302–313.
- Weron, R. (2014). Electricity price forecasting: A review of the state-of-the-art with a look into
  the future. *International Journal of Forecasting*, 30(4), 1030–1081.
- James, G., Witten, D., Hastie, T., Tibshirani, R. *An Introduction to Statistical Learning*.

The full reference list and a note on the use of AI tools are in Section 9 of the notebook.

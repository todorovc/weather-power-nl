# Weather and the Dutch Day-Ahead Electricity Price

**Quantifying the merit-order effect of wind and solar in the Netherlands**

SoftUni — Data Science (November 2026), final exam project.
Author: Christo Todorov

## Problem

When it is windy or sunny, cheap wind and solar power push expensive gas plants out of the
supply stack and the wholesale electricity price drops (the *merit-order effect*).
This project measures how strongly weather drives the Dutch day-ahead price and when prices
turn negative.

<!-- TODO: refine the research questions once the data is explored -->
Research questions:
1. How much of the hourly price variation can be explained by weather (wind, solar
   radiation, temperature) and calendar effects?
2. What is the estimated price change per extra m/s of wind speed / W/m² of radiation?
3. Which conditions make negative prices likely?

## Data sources

| # | Source | Content | Licence |
|---|--------|---------|---------|
| 1 | [Ember — European Wholesale Electricity Price Data](https://ember-energy.org/data/european-wholesale-electricity-price-data) | Hourly day-ahead prices (EUR/MWh), cleaned from ENTSO-E | TODO: check on the Ember page |
| 2 | [Open-Meteo — Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) | Hourly wind speed (100 m), shortwave radiation, temperature, cloud cover | CC BY 4.0 |

## Repository structure

```
├── data/
│   ├── raw/            # downloaded files (not in git)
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

## References

<!-- TODO: complete; add every article, library and dataset you use -->
- Ember, *European Wholesale Electricity Price Data*.
- Open-Meteo, *Historical Weather API*. Data licensed under CC BY 4.0.
- Sensfuß, F., Ragwitz, M., Genoese, M. (2008). The merit-order effect: A detailed analysis
  of the price effect of renewable electricity generation on spot market prices in Germany.
  *Energy Policy*, 36(8). <!-- TODO: verify citation details -->
- James, G., Witten, D., Hastie, T., Tibshirani, R. *An Introduction to Statistical Learning*.

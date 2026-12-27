# Haryana District Dashboard

Shows how Haryana's 23 districts could be tracked on 12 public service agendas, what is slipping and which figures need a second look.

**The numbers are not real.** The district names and divisions are real. Every number and action is made up,
and the demo is set up so that Ambala comes first. The results say nothing about any district. Keep the warning on screen until real data goes in.

    pip install -r requirements.txt
    python make_data.py      # optional: rebuilds the dummy data
    pytest
    streamlit run app.py

## How it works

- **Score:** 0 at the floor and 100 at the target for each indicator. An agenda score is a plain average.
- **Status:** carries the last year's change forward by one year, then compares it with the target.
  A fall smaller than 3% of the range from floor to target is not called slipping.
- **Division:** each district is compared with the rest of its administrative division.
- **Data check:** compares reported figures with a field check.

## Limits

- Floors, targets and equal weights are choices. Different choices change the scores.
- A straight-line outlook is a warning, not a forecast.
- A gap between reported and checked figures does not prove misreporting.

## Use your own data

Replace `indicators.csv`, `districts.csv`, `data.csv` and `actions.csv`, keeping the same columns.

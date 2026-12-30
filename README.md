# quantbio

Finance-style volatility tools for biological time series. The first tool answers one question about an epidemic: how much does the growth of case numbers fluctuate over time?

## Install

```bash
pip install quantbio
```

Requires Python 3.12 or newer.

## Quick start

The numbers below are made up to show the calls; they are not real case counts.

```python
import pandas as pd
import quantbio

# Cumulative totals, one per day
cases = pd.Series(
    [100, 110, 125, 150, 170, 205, 230, 280],
    index=pd.date_range("2000-01-01", periods=8),
)

result = quantbio.epidemic_volatility(cases, window=3)
print(result.values)          # volatility, one value per window
print(result.new_cases)       # new cases per day

figure = quantbio.plot_volatility(result, title="Example")
figure.savefig("example.png")
```

Volatility is the sample standard deviation of the log growth rate of new cases inside each window. `window` is the number of growth rates and has no default. The result also records the settings used: `window`, `pseudocount` and `freq` (`"D"` or `"W"`).

## Data rules

- Input is a pandas Series of **cumulative** case counts indexed by date. The library computes new cases.
- Dates must be daily or weekly, in increasing order. A missing date is an error that names the date.
- A falling total (negative new cases, for example an official revision) is an error that names the date.
- NaN and infinite values are errors.
- A day or week with zero new cases is an error by default. `pseudocount=True` adds 1 to every new-case count; near zero this can create large artificial swings.
- `weekly=True` sums daily new cases over Monday–Sunday weeks and drops incomplete weeks. It is never applied automatically.
- If there is too little data for one window, the result is empty and a warning says why.

## Example: COVID-19 in Turkey

![Weekly new COVID-19 cases in Turkey and the volatility of their growth rate](https://raw.githubusercontent.com/00cerenbozkurt/quantbio/main/docs/turkey.png)

Weekly data, window of 4 weeks, from 2020-12-11 to 2022-05-31. Data: [JHU CSSE COVID-19 Data Repository](https://github.com/CSSEGISandData/COVID-19) (CC BY 4.0, Johns Hopkins University).

The data is not included. Download [the global confirmed cases file](https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_confirmed_global.csv), then run from a clone of this repository:

```bash
uv run python examples/turkey_covid.py path/to/file.csv --window 4 --plot turkey.png
```

## Limitations

- Each value is dated to the middle of its window (the earlier of the two middle dates for an even window), so it uses later observations. It describes the past and is not a forecast.
- Volatility of a growth rate is sensitive to small counts: when incidence is low, a few cases can produce a large value.
- Changes in testing and reporting show up as volatility too.

## Why

Quantitative finance has mature tools for measuring how series fluctuate. Much biological data changes over time as well, and quantbio aims to make those tools easy to use on it. Other methods, such as regime detection, GARCH and correlation, are planned but not implemented.

## License

MIT

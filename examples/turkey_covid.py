"""Weekly volatility of COVID-19 case growth in Turkey.

Data: JHU CSSE COVID-19 Data Repository (CC BY 4.0, Johns Hopkins University),
https://github.com/CSSEGISandData/COVID-19, archived in March 2023. The data is
not part of this repository. Download this file and pass its path:

https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_confirmed_global.csv

    uv run python examples/turkey_covid.py path/to/file.csv --window 4
"""

import argparse

import pandas as pd

from quantbio import epidemic_volatility, plot_volatility

# Cases are counted from 2020-12-11: on 2020-12-10 a backlog of earlier cases
# was added to the total in a single day. Daily reporting stopped in June 2022.
FIRST_TOTAL = "2020-12-10"
LAST_TOTAL = "2022-05-31"


def load_cumulative(path: str, country: str) -> pd.Series:
    """Read one country's cumulative case count from the wide JHU table."""
    table = pd.read_csv(path)
    rows = table[(table["Country/Region"] == country) & table["Province/State"].isna()]
    if len(rows) != 1:
        raise SystemExit(f"expected one national row for {country!r}, got {len(rows)}")
    series = rows.iloc[0, 4:].astype(float)
    series.index = pd.to_datetime(series.index, format="%m/%d/%y")
    return series


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv", help="path to the JHU global confirmed cases file")
    parser.add_argument("--window", type=int, required=True, help="weeks per window")
    parser.add_argument("--plot", help="save the figure to this file, e.g. plot.png")
    args = parser.parse_args()

    cases = load_cumulative(args.csv, "Turkey")[FIRST_TOTAL:LAST_TOTAL]
    # Weekly: one day in May 2022 has no new cases, which dominates a daily run.
    result = epidemic_volatility(cases, window=args.window, weekly=True)

    print(f"window={result.window} freq={result.freq} pseudocount={result.pseudocount}")
    for date, value in result.values.items():
        print(f"{date.date()}  {value:.3f}")

    if args.plot:
        plot_volatility(result, title="Turkey").savefig(args.plot, dpi=150)


if __name__ == "__main__":
    main()

import math
import warnings
from dataclasses import dataclass

import pandas as pd

from quantbio.returns import log_returns
from quantbio.volatility import rolling_volatility


@dataclass(frozen=True)
class VolatilityResult:
    """Volatility of the epidemic growth rate, with the settings that produced it."""

    values: pd.Series
    new_cases: pd.Series  # per period, without the pseudocount
    window: int
    pseudocount: bool
    freq: str  # "D" or "W": the period of the growth rates


def growth_rates(cases: pd.Series, *, pseudocount: bool = False) -> pd.Series:
    """Log growth rate of new cases, computed from a cumulative case count.

    `cases` is indexed by date (daily or weekly, without gaps) and holds the
    running total. New cases are the differences between consecutive totals,
    so the result starts at the third date. With `pseudocount=True`, 1 is
    added to every new-case count so that zeros can be used.
    """
    new_cases = _new_cases(cases)
    if len(cases) < 3:
        warnings.warn(
            f"growth rates need at least 3 dates, got {len(cases)}", stacklevel=2
        )
    return _log_growth(new_cases, pseudocount)


def epidemic_volatility(
    cases: pd.Series,
    window: int,
    *,
    pseudocount: bool = False,
    weekly: bool = False,
) -> VolatilityResult:
    """Rolling volatility of the growth rate, from a cumulative case count.

    `cases` and `pseudocount` are as in `growth_rates`; `window` counts growth
    rates. With `weekly=True`, daily new cases are first summed over Monday to
    Sunday weeks, incomplete weeks are dropped, and each week is dated on its
    Sunday. Each value is dated to the middle of its window (the earlier of the
    two middle dates if `window` is even), so it also uses later observations.
    """
    new_cases = _new_cases(cases)
    # With fewer than two dates the spacing is unknown; report it as daily.
    daily = len(cases) < 2 or cases.index[1] - cases.index[0] == pd.Timedelta(days=1)
    if weekly and daily:
        weeks = new_cases.resample("W-SUN")
        new_cases = weeks.sum()[weeks.count() == 7]
        daily = False

    rates = _log_growth(new_cases, pseudocount)
    volatility = rolling_volatility(rates.tolist(), window)
    if not volatility:
        warnings.warn(
            f"a window of {window} needs at least {window} growth rates, "
            f"got {len(rates)}",
            stacklevel=2,
        )
    first = (window - 1) // 2
    values = pd.Series(
        volatility, index=rates.index[first : first + len(volatility)], dtype=float
    )
    return VolatilityResult(values, new_cases, window, pseudocount, "D" if daily else "W")


def _new_cases(cases: pd.Series) -> pd.Series:
    """Validate a cumulative count and return the new cases per date."""
    if not isinstance(cases.index, pd.DatetimeIndex):
        raise TypeError("cases must be indexed by date (a pandas DatetimeIndex)")
    if not (cases.index.is_monotonic_increasing and cases.index.is_unique):
        raise ValueError("dates must be strictly increasing")
    _check_spacing(cases.index)

    for date, total in cases.items():
        if not math.isfinite(total):
            raise ValueError(
                f"case counts must be finite, got {total} on {date.date()}"
            )

    new_cases = cases.diff().iloc[1:]
    for date, count in new_cases.items():
        if count < 0:
            raise ValueError(
                f"negative new cases on {date.date()}: the cumulative total fell"
            )
    return new_cases


def _log_growth(new_cases: pd.Series, pseudocount: bool) -> pd.Series:
    """Log returns of new cases; empty if there are fewer than two."""
    if len(new_cases) < 2:
        return pd.Series(index=new_cases.index[:0], dtype=float)
    if pseudocount:
        new_cases = new_cases + 1
    else:
        for date, count in new_cases.items():
            if count == 0:
                raise ValueError(
                    f"zero new cases on {date.date()}; pass pseudocount=True to "
                    "add 1 to every count"
                )
    return pd.Series(log_returns(new_cases.tolist()), index=new_cases.index[1:])


def _check_spacing(dates: pd.DatetimeIndex) -> None:
    """Require daily or weekly dates with none missing."""
    if len(dates) < 2:
        return
    gaps = dates[1:] - dates[:-1]
    step = gaps.min()
    if step not in (pd.Timedelta(days=1), pd.Timedelta(days=7)):
        raise ValueError(f"dates must be daily or weekly, smallest gap is {step}")
    for previous, gap in zip(dates[:-1], gaps):
        if gap != step:
            raise ValueError(f"missing date {(previous + step).date()}")

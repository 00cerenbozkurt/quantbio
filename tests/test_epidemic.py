import math
import statistics
import warnings

import pandas as pd
import pytest

import quantbio
from quantbio.epidemic import VolatilityResult, epidemic_volatility, growth_rates


def cumulative(values, freq="D"):
    """Simulated cumulative case counts, for testing only."""
    index = pd.date_range("2000-01-02", periods=len(values), freq=freq)
    return pd.Series(values, index=index, dtype=float)


def test_growth_rates_are_log_returns_of_new_cases():
    data = cumulative([100, 110, 130, 160])  # new cases: 10, 20, 30

    result = growth_rates(data)

    assert list(result.index) == list(data.index[2:])
    assert math.isclose(result.iloc[0], math.log(20 / 10))
    assert math.isclose(result.iloc[1], math.log(30 / 20))


def test_growth_rates_accepts_weekly_data():
    result = growth_rates(cumulative([0, 10, 30], freq="W"))

    assert math.isclose(result.iloc[0], math.log(20 / 10))


@pytest.mark.parametrize("freq", ["D", "W"])
def test_growth_rates_rejects_a_missing_date(freq):
    data = cumulative([1, 2, 4, 7, 11], freq=freq)
    gappy = data.drop(data.index[2])

    with pytest.raises(ValueError, match=f"missing date {data.index[2].date()}"):
        growth_rates(gappy)


def test_growth_rates_rejects_other_spacing():
    with pytest.raises(ValueError, match="daily or weekly"):
        growth_rates(cumulative([1, 2, 4], freq="2D"))


@pytest.mark.parametrize("order", [[1, 0, 2], [0, 0, 1]])
def test_growth_rates_rejects_unsorted_or_repeated_dates(order):
    data = cumulative([1, 2, 4]).iloc[order]

    with pytest.raises(ValueError, match="strictly increasing"):
        growth_rates(data)


def test_growth_rates_requires_a_date_index():
    with pytest.raises(TypeError, match="DatetimeIndex"):
        growth_rates(pd.Series([1.0, 2.0, 4.0]))


@pytest.mark.parametrize("bad", [math.nan, math.inf])
def test_growth_rates_rejects_non_finite_counts(bad):
    with pytest.raises(ValueError, match="finite.*2000-01-03"):
        growth_rates(cumulative([1, bad, 4]))


def test_growth_rates_rejects_a_falling_total():
    with pytest.raises(ValueError, match="negative.*2000-01-04"):
        growth_rates(cumulative([10, 20, 15, 30]))


def test_growth_rates_rejects_zero_new_cases_by_default():
    with pytest.raises(ValueError, match="2000-01-04.*pseudocount"):
        growth_rates(cumulative([10, 20, 20, 30]))


def test_growth_rates_pseudocount_adds_one_to_every_new_count():
    result = growth_rates(cumulative([10, 20, 20, 30]), pseudocount=True)

    assert math.isclose(result.iloc[0], math.log(1 / 11))
    assert math.isclose(result.iloc[1], math.log(11 / 1))


def test_growth_rates_does_not_change_the_input():
    data = cumulative([10, 20, 20, 30])
    before = data.copy()

    growth_rates(data, pseudocount=True)

    pd.testing.assert_series_equal(data, before)


@pytest.mark.parametrize("values", [[], [5], [5, 9]])
def test_growth_rates_warns_and_returns_empty_when_too_short(values):
    with pytest.warns(UserWarning, match="at least 3"):
        result = growth_rates(cumulative(values))

    assert result.empty


def test_growth_rates_exported_from_package():
    assert quantbio.growth_rates is growth_rates


def totals(new_cases, start="2000-01-03"):
    """Simulated daily cumulative counts from new counts; 2000-01-03 is a Monday."""
    values = [0.0]
    for n in new_cases:
        values.append(values[-1] + n)
    index = pd.date_range(
        pd.Timestamp(start) - pd.Timedelta(days=1), periods=len(values), freq="D"
    )
    return pd.Series(values, index=index)


@pytest.mark.parametrize("window, offset", [(3, 1), (4, 1), (2, 0)])
def test_volatility_is_dated_to_the_window_middle(window, offset):
    data = cumulative([0, 10, 30, 60, 110, 190, 320])
    rates = growth_rates(data)

    result = epidemic_volatility(data, window=window)

    count = len(rates) - window + 1
    assert list(result.values.index) == list(rates.index[offset : offset + count])
    assert math.isclose(result.values.iloc[0], statistics.stdev(rates.iloc[:window]))


def test_volatility_result_carries_its_settings():
    result = epidemic_volatility(cumulative([1, 2, 4, 8]), window=2, pseudocount=True)

    assert isinstance(result, VolatilityResult)
    assert (result.window, result.pseudocount, result.freq) == (2, True, "D")


def test_volatility_reports_weekly_input_as_weekly():
    data = cumulative([0, 10, 30, 60], freq="W")

    assert epidemic_volatility(data, window=2).freq == "W"
    assert epidemic_volatility(data, window=2, weekly=True).values.equals(
        epidemic_volatility(data, window=2).values
    )


def test_weekly_sums_full_weeks_and_drops_partial_ones():
    # 2 days before the first full week, 4 full weeks, 3 days after
    new = [5] * 2 + [1] * 7 + [2] * 7 + [3] * 7 + [6] * 7 + [9] * 3
    data = totals(new, start="2000-01-08")

    result = epidemic_volatility(data, window=3, weekly=True)

    # weekly new cases 7, 14, 21, 42, each dated on its Sunday
    rates = [math.log(2), math.log(1.5), math.log(2)]
    assert result.freq == "W"
    assert list(result.values.index) == [pd.Timestamp("2000-01-30")]
    assert math.isclose(result.values.iloc[0], statistics.stdev(rates))


def test_weekly_allows_zero_days_inside_a_week():
    data = totals([0, 0, 0, 0, 0, 0, 7] * 3)

    result = epidemic_volatility(data, window=2, weekly=True)

    assert result.values.tolist() == [0.0]


def test_volatility_warns_and_returns_empty_when_window_does_not_fit():
    with pytest.warns(UserWarning, match="window of 7.*got 2") as caught:
        result = epidemic_volatility(cumulative([1, 2, 4, 8]), window=7)

    assert len(caught) == 1
    assert result.values.empty
    assert result.window == 7


def test_volatility_does_not_warn_when_window_fits():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        epidemic_volatility(cumulative([1, 2, 4, 8]), window=2)


def test_volatility_rejects_window_below_two():
    with pytest.raises(ValueError, match="window"):
        epidemic_volatility(cumulative([1, 2]), window=1)


def test_volatility_exported_from_package():
    assert quantbio.epidemic_volatility is epidemic_volatility
    assert quantbio.VolatilityResult is VolatilityResult


@pytest.mark.parametrize("values", [[], [5]])
@pytest.mark.parametrize("weekly, freq", [(False, "D"), (True, "W")])
def test_volatility_frequency_when_dates_cannot_tell(values, weekly, freq):
    with pytest.warns(UserWarning):
        result = epidemic_volatility(cumulative(values), window=2, weekly=weekly)

    assert result.freq == freq

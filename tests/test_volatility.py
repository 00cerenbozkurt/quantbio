import math

import pytest

import quantbio
from quantbio.volatility import rolling_volatility


def test_rolling_volatility_is_sample_std_of_each_window():
    result = rolling_volatility([1.0, 3.0, 5.0, 11.0], window=3)
    # stdev of [1, 3, 5] is 2; stdev of [3, 5, 11] is sqrt(52 / 3)
    assert len(result) == 2
    assert math.isclose(result[0], 2.0)
    assert math.isclose(result[1], math.sqrt(52 / 3))


def test_rolling_volatility_constant_series_is_zero():
    assert rolling_volatility([0.5, 0.5, 0.5], window=2) == [0.0, 0.0]


def test_rolling_volatility_window_longer_than_series_is_empty():
    assert rolling_volatility([0.1, 0.2], window=3) == []


@pytest.mark.parametrize("window", [1, 0, -2])
def test_rolling_volatility_rejects_window_below_two(window):
    with pytest.raises(ValueError, match="window"):
        rolling_volatility([0.1, 0.2, 0.3], window=window)


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_rolling_volatility_rejects_non_finite(bad):
    with pytest.raises(ValueError, match="finite.*at index 1"):
        rolling_volatility([0.1, bad, 0.3], window=2)


def test_rolling_volatility_exported_from_package():
    assert quantbio.rolling_volatility is rolling_volatility

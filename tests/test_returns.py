import math

import pytest

from quantbio.returns import log_returns


def test_log_returns_basic():
    result = log_returns([100, 110, 99])
    assert len(result) == 2
    assert math.isclose(result[0], math.log(110 / 100))
    assert math.isclose(result[1], math.log(99 / 110))


def test_log_returns_no_change():
    assert log_returns([5, 5, 5]) == [0.0, 0.0]


def test_log_returns_rejects_non_positive():
    with pytest.raises(ValueError, match="positive"):
        log_returns([5, 0, 3])


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_log_returns_rejects_non_finite(bad):
    with pytest.raises(ValueError, match="finite.*at index 1"):
        log_returns([5, bad, 3])


def test_log_returns_exported_from_package():
    import quantbio

    assert quantbio.log_returns is log_returns

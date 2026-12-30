import math
import statistics


def rolling_volatility(returns: list[float], window: int) -> list[float]:
    """Sample standard deviation of returns over a sliding window.

    Assumes equally spaced observations. The i-th result covers
    returns[i : i + window]; the list is empty if the series is shorter
    than the window.
    """
    if window < 2:
        raise ValueError(f"window must be at least 2, got {window}")
    for i, r in enumerate(returns):
        if not math.isfinite(r):
            raise ValueError(
                f"rolling_volatility requires all returns to be finite, got {r} at index {i}"
            )

    return [
        statistics.stdev(returns[start : start + window])
        for start in range(len(returns) - window + 1)
    ]

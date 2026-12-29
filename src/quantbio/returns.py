import math


def log_returns(values: list[float]) -> list[float]:
    """Compute log returns (log fold changes) between consecutive values."""
    for i, v in enumerate(values):
        if not math.isfinite(v):
            raise ValueError(
                f"log_returns requires all values to be finite, got {v} at index {i}"
            )
        if v <= 0:
            raise ValueError(
                f"log_returns requires all values to be positive, got {v} at index {i}"
            )

    results = []
    for i in range(1, len(values)):
        ratio = values[i] / values[i - 1]
        results.append(math.log(ratio))
    return results

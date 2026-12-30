from typing import TYPE_CHECKING

import pandas as pd

from quantbio.epidemic import VolatilityResult

# matplotlib is slow to import, so it is loaded only when something is plotted.
if TYPE_CHECKING:
    from matplotlib.figure import Figure


def _short_number(value: float, position: int | None = None) -> str:
    """600000 -> 600k; small values stay plain, without SI prefixes like 'm'."""
    if abs(value) < 1000:
        return f"{value:g}"
    from matplotlib.ticker import EngFormatter

    return EngFormatter(sep="")(value)


def _marker(series: pd.Series) -> str:
    """A line through a single point is invisible, so mark it."""
    return "o" if len(series) == 1 else "None"


def plot_volatility(result: VolatilityResult, *, title: str | None = None) -> "Figure":
    """Plot new cases above the volatility of their growth rate.

    `title`, if given, is shown above the settings line. Returns the figure without showing it; call `plt.show()` or
    `figure.savefig(...)`. The figure stays open in pyplot; when plotting many, close each with
    `plt.close(figure)` to free its memory.
    """
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    period, unit = ("day", "days") if result.freq == "D" else ("week", "weeks")

    figure, (top, bottom) = plt.subplots(
        2, 1, sharex=True, figsize=(10, 6), layout="constrained"
    )
    top.plot(
        result.new_cases.index,
        result.new_cases.to_numpy(),
        color="gray",
        marker=_marker(result.new_cases),
    )
    top.yaxis.set_major_formatter(FuncFormatter(_short_number))
    top.set_ylabel(f"New cases per {period}")
    bottom.plot(
        result.values.index,
        result.values.to_numpy(),
        color="darkred",
        marker=_marker(result.values),
    )
    bottom.set_ylabel("Volatility of growth rate")
    settings = (
        f"window: {result.window} {unit}, "
        f"pseudocount: {'on' if result.pseudocount else 'off'}"
    )
    figure.suptitle(f"{title}\n{settings}" if title else settings)
    bottom.tick_params(axis="x", labelrotation=30)
    return figure

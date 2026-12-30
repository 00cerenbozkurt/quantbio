from matplotlib.figure import Figure
from matplotlib.ticker import EngFormatter

from quantbio.epidemic import VolatilityResult


def plot_volatility(result: VolatilityResult, *, title: str | None = None) -> Figure:
    """Plot new cases above the volatility of their growth rate.

    `title`, if given, is shown above the settings line. Returns the figure without showing it; call `plt.show()` or
    `figure.savefig(...)`.
    """
    import matplotlib.pyplot as plt

    period, unit = ("day", "days") if result.freq == "D" else ("week", "weeks")

    figure, (top, bottom) = plt.subplots(
        2, 1, sharex=True, figsize=(10, 6), layout="constrained"
    )
    top.plot(result.new_cases.index, result.new_cases.to_numpy(), color="gray")
    top.yaxis.set_major_formatter(EngFormatter(sep=""))
    top.set_ylabel(f"New cases per {period}")
    bottom.plot(result.values.index, result.values.to_numpy(), color="darkred")
    bottom.set_ylabel("Volatility of growth rate")
    settings = (
        f"window: {result.window} {unit}, "
        f"pseudocount: {'on' if result.pseudocount else 'off'}"
    )
    figure.suptitle(f"{title}\n{settings}" if title else settings)
    bottom.tick_params(axis="x", labelrotation=30)
    return figure

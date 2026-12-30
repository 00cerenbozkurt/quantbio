import subprocess
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import pytest
from matplotlib.figure import Figure

import quantbio
from quantbio import epidemic_volatility
from quantbio.plotting import plot_volatility


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def cumulative(values, freq="D"):
    """Simulated cumulative case counts, for testing only."""
    index = pd.date_range("2000-01-02", periods=len(values), freq=freq)
    return pd.Series(values, index=index, dtype=float)


def test_result_carries_the_new_cases_without_the_pseudocount():
    result = epidemic_volatility(
        cumulative([10, 20, 20, 30]), window=2, pseudocount=True
    )

    assert result.new_cases.tolist() == [10.0, 0.0, 10.0]


def test_result_carries_weekly_new_cases_in_weekly_mode():
    daily = cumulative(range(0, 220, 10))  # 2000-01-02 is a Sunday

    result = epidemic_volatility(daily, window=2, weekly=True)

    assert result.new_cases.tolist() == [70.0, 70.0, 70.0]


def test_plot_draws_new_cases_above_volatility():
    result = epidemic_volatility(cumulative([0, 10, 30, 60, 110]), window=2)

    figure = plot_volatility(result)

    assert isinstance(figure, Figure)
    top, bottom = figure.axes
    assert top.get_ylabel() == "New cases per day"
    assert bottom.get_ylabel() == "Volatility of growth rate"
    assert list(top.lines[0].get_ydata()) == result.new_cases.tolist()
    assert list(bottom.lines[0].get_ydata()) == result.values.tolist()
    assert top.get_shared_x_axes().joined(top, bottom)


def test_plot_title_states_the_settings():
    data = cumulative([0, 10, 30, 60, 110], freq="W")
    result = epidemic_volatility(data, window=2, pseudocount=True)

    figure = plot_volatility(result)

    assert figure.get_suptitle() == "window: 2 weeks, pseudocount: on"
    assert figure.axes[0].get_ylabel() == "New cases per week"


def test_plot_does_not_show_anything(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda *a, **k: pytest.fail("show called"))

    plot_volatility(epidemic_volatility(cumulative([1, 2, 4, 8]), window=2))


def test_plot_exported_from_package():
    assert quantbio.plot_volatility is plot_volatility


def sample_figure(**kwargs):
    data = cumulative([0, 10, 30, 60, 110])
    return plot_volatility(epidemic_volatility(data, window=2), **kwargs)


def test_case_axis_uses_short_numbers():
    formatter = sample_figure().axes[0].yaxis.get_major_formatter()

    assert formatter(600_000) == "600k"
    assert formatter(1_500_000) == "1.5M"
    assert formatter(50) == "50"


def test_plot_title_goes_above_the_settings():
    figure = sample_figure(title="Turkey")

    assert figure.get_suptitle() == "Turkey\nwindow: 2 days, pseudocount: off"


def test_cases_and_volatility_have_different_colors():
    top, bottom = sample_figure().axes

    assert top.lines[0].get_color() == "gray"
    assert bottom.lines[0].get_color() == "darkred"


def test_plot_uses_constrained_layout():
    assert sample_figure().get_layout_engine().__class__.__name__ == (
        "ConstrainedLayoutEngine"
    )


def test_case_axis_never_uses_milli_prefix():
    formatter = sample_figure().axes[0].yaxis.get_major_formatter()

    assert formatter(0.8) == "0.8"
    assert formatter(0) == "0"


def test_a_single_value_is_drawn_as_a_marker():
    result = epidemic_volatility(cumulative([1, 2, 4, 8]), window=2)

    top, bottom = plot_volatility(result).axes

    assert len(result.values) == 1
    assert bottom.lines[0].get_marker() == "o"
    assert top.lines[0].get_marker() == "None"


def test_a_single_case_count_is_drawn_as_a_marker():
    with pytest.warns(UserWarning):
        result = epidemic_volatility(cumulative([1, 2]), window=2)

    assert plot_volatility(result).axes[0].lines[0].get_marker() == "o"


def test_importing_quantbio_does_not_load_matplotlib():
    code = "import sys, quantbio; sys.exit('matplotlib' in sys.modules)"

    assert subprocess.run([sys.executable, "-c", code]).returncode == 0

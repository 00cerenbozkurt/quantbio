from quantbio.epidemic import VolatilityResult, epidemic_volatility, growth_rates
from quantbio.returns import log_returns
from quantbio.volatility import rolling_volatility

__all__ = ["VolatilityResult", "epidemic_volatility", "growth_rates", "hello", "log_returns", "rolling_volatility"]


def hello() -> str:
    return "Hello from quantbio!"

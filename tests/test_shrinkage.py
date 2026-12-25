import numpy as np
import pandas as pd
import pytest

from src.optimizer import sample_estimates, shrunk_estimates


def make_returns(months):
    """Four assets that share a common factor, with different volatilities."""
    rng = np.random.default_rng(0)
    factor = rng.normal(size=(months, 1))
    own = rng.normal(size=(months, 4))
    returns = (0.7 * factor + own) * [0.001, 0.01, 0.03, 0.06]
    return pd.DataFrame(returns, columns=["bills", "bonds", "stocks", "crypto"])


def test_volatilities_are_not_changed():
    returns = make_returns(60)
    _, sigma = sample_estimates(returns)
    _, shrunk, _ = shrunk_estimates(returns)
    assert np.diag(shrunk) == pytest.approx(np.diag(sigma))


def test_every_covariance_shrinks_by_the_same_share():
    returns = make_returns(60)
    _, sigma = sample_estimates(returns)
    _, shrunk, delta = shrunk_estimates(returns)
    off_diagonal = ~np.eye(4, dtype=bool)
    ratio = (shrunk / sigma).values[off_diagonal]
    assert 0 < delta < 1
    assert ratio == pytest.approx(1 - delta)


def test_shrinkage_matches_the_formula_by_hand():
    # Shrinkage = estimation error of the correlations / distance from the target.
    returns = make_returns(60)
    x = ((returns - returns.mean()) / returns.std(ddof=0)).values
    corr = x.T @ x / len(x)
    error = ((x[:, :, None] * x[:, None, :] - corr) ** 2).mean(axis=0).sum() / len(x)
    distance = ((corr - np.eye(4)) ** 2).sum()
    _, _, delta = shrunk_estimates(returns)
    assert delta == pytest.approx(error / distance)


def test_more_data_means_less_shrinkage():
    _, _, short = shrunk_estimates(make_returns(24))
    _, _, long = shrunk_estimates(make_returns(2400))
    assert long < short

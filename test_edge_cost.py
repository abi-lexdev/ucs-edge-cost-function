"""
test_edge_cost.py — Unit tests for edge_cost.calculate_cost

Hand-computed expected values are derived below for reference.
All floating-point comparisons use pytest.approx with rel=1e-6 unless noted.
"""

import pytest
from edge_cost import (
    calculate_cost,
    D_MIN, D_MAX, T_MIN, T_MAX, F_MIN, F_MAX,
    FUEL_EFFICIENCY, PETROL_PRICE,
    W_DISTANCE, W_TIME, W_FUEL,
)


# ---------------------------------------------------------------------------
# Helpers — replicate the formula so we can express expected values cleanly
# ---------------------------------------------------------------------------

def _expected(distance_km: float, time_minutes: float) -> float:
    """Replicate the calculate_cost formula for use in assertions."""
    F = (distance_km / FUEL_EFFICIENCY) * PETROL_PRICE
    D_n = (distance_km - D_MIN) / (D_MAX - D_MIN)
    T_n = (time_minutes - T_MIN) / (T_MAX - T_MIN)
    F_n = (F - F_MIN) / (F_MAX - F_MIN)
    return W_DISTANCE * D_n + W_TIME * T_n + W_FUEL * F_n


# ---------------------------------------------------------------------------
# Spot-check: known edge — Sunway → S.Jaya (5 km, 8 min)
# Hand-computed:
#   F   = (5 / 47.5) * 3.92          ≈ 0.412632 RM
#   D_n = (5  - 4)  / (17 - 4)       ≈ 0.076923
#   T_n = (8  - 6)  / (21 - 6)       ≈ 0.133333
#   F_n = (0.412632 - 0.33) / 1.07   ≈ 0.077227
#   C   = 0.30*0.076923 + 0.50*0.133333 + 0.20*0.077227 ≈ 0.105190
# ---------------------------------------------------------------------------

def test_spot_check_sunway_to_sjaya():
    result = calculate_cost(5, 8)
    expected = _expected(5, 8)
    assert result == pytest.approx(expected, rel=1e-6)


# ---------------------------------------------------------------------------
# Spot-check: maximum edge (17 km, 21 min)
# Hand-computed:
#   F   = (17 / 47.5) * 3.92          ≈ 1.402947 RM
#   D_n = (17 - 4)  / 13 = 1.0
#   T_n = (21 - 6)  / 15 = 1.0
#   F_n = (1.402947 - 0.33) / 1.07    ≈ 1.002754  (slightly above 1 due to F > F_MAX)
#   C   = 0.30*1.0 + 0.50*1.0 + 0.20*1.002754    ≈ 1.000551
# ---------------------------------------------------------------------------

def test_spot_check_maximum_edge():
    result = calculate_cost(17, 21)
    expected = _expected(17, 21)
    assert result == pytest.approx(expected, rel=1e-6)


# ---------------------------------------------------------------------------
# Spot-check: minimum-distance / minimum-time edge (4 km, 6 min)
# D_n = 0.0, T_n = 0.0
# F   = (4 / 47.5) * 3.92 ≈ 0.330105 RM  (very close to F_MIN=0.33 but not exact)
# F_n = (0.330105 - 0.33) / 1.07 ≈ 0.000098
# C   ≈ 0.20 * 0.000098 ≈ 0.0000196  (effectively near-zero, not exactly 0.0)
# We assert against the formula-derived value to be exact.
# ---------------------------------------------------------------------------

def test_spot_check_minimum_edge():
    result = calculate_cost(4, 6)
    expected = _expected(4, 6)
    assert result == pytest.approx(expected, rel=1e-6)
    # D_n and T_n both contribute 0; result is very close to 0
    assert result >= 0.0


# ---------------------------------------------------------------------------
# Fuel derivation: distance_km=13 → F ≈ 1.073 RM
# F = (13 / 47.5) * 3.92 = 50.96 / 47.5 = 1.07284... RM
# Actual value (1.07284) rounds to 1.073 within abs=1e-3.
# ---------------------------------------------------------------------------

def test_fuel_derivation_distance_13():
    distance_km = 13.0
    F = (distance_km / FUEL_EFFICIENCY) * PETROL_PRICE
    assert F == pytest.approx(1.073, abs=1e-3)


# ---------------------------------------------------------------------------
# Input validation — ValueError for non-positive inputs
# ---------------------------------------------------------------------------

def test_value_error_distance_zero():
    with pytest.raises(ValueError):
        calculate_cost(0, 10)


def test_value_error_distance_negative():
    with pytest.raises(ValueError):
        calculate_cost(-1, 10)


def test_value_error_time_zero():
    with pytest.raises(ValueError):
        calculate_cost(5, 0)


def test_value_error_time_negative():
    with pytest.raises(ValueError):
        calculate_cost(5, -5)


# ---------------------------------------------------------------------------
# Return type
# ---------------------------------------------------------------------------

def test_return_type_is_float():
    result = calculate_cost(5, 8)
    assert isinstance(result, float)

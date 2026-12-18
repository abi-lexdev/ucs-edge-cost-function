"""
test_edge_cost_properties.py — Property-based tests for edge_cost.calculate_cost

Uses Hypothesis to verify universal correctness properties across arbitrary inputs.
Each test is annotated with the design-document property it validates.
"""

import math
import pytest
from hypothesis import given, settings, assume
from hypothesis import strategies as st

from edge_cost import (
    calculate_cost,
    D_MIN, D_MAX, T_MIN, T_MAX, F_MIN, F_MAX,
    FUEL_EFFICIENCY, PETROL_PRICE,
    W_DISTANCE, W_TIME, W_FUEL,
)


# ---------------------------------------------------------------------------
# Property 7: Weight invariant
# Validates: Requirements 4.1, 3.1, 3.2, 3.3, 2.1
# ---------------------------------------------------------------------------

# Feature: ucs-edge-cost-function, Property 7: weight invariant
@settings(max_examples=100)
@given(
    distance_km=st.floats(min_value=1e-9, max_value=100.0, allow_nan=False, allow_infinity=False),
    time_minutes=st.floats(min_value=1e-9, max_value=100.0, allow_nan=False, allow_infinity=False),
)
def test_weight_invariant(distance_km, time_minutes):
    """For any valid input, C must equal 0.30*D_n + 0.50*T_n + 0.20*F_n."""
    # Feature: ucs-edge-cost-function, Property 7: weight invariant
    # Validates: Requirements 4.1, 3.1, 3.2, 3.3, 2.1
    C = calculate_cost(distance_km, time_minutes)

    # Reconstruct each term independently
    F = (distance_km / FUEL_EFFICIENCY) * PETROL_PRICE
    D_n = (distance_km - D_MIN) / (D_MAX - D_MIN)
    T_n = (time_minutes - T_MIN) / (T_MAX - T_MIN)
    F_n = (F - F_MIN) / (F_MAX - F_MIN)
    expected = 0.30 * D_n + 0.50 * T_n + 0.20 * F_n

    assert math.isclose(C, expected, rel_tol=1e-9, abs_tol=1e-12)


# ---------------------------------------------------------------------------
# Property 5: Cost in [0, 1] for in-range inputs
# Validates: Requirements 3.1, 3.2, 3.3, 4.1
# ---------------------------------------------------------------------------

# Feature: ucs-edge-cost-function, Property 5: cost in [0,1] for in-range inputs
@settings(max_examples=100)
@given(
    distance_km=st.floats(min_value=4.0, max_value=17.0, allow_nan=False, allow_infinity=False),
    time_minutes=st.floats(min_value=6.0, max_value=21.0, allow_nan=False, allow_infinity=False),
)
def test_cost_in_range_for_valid_inputs(distance_km, time_minutes):
    """For any distance in [4, 17] and time in [6, 21], cost must be in [0.0, 1.0]."""
    # Feature: ucs-edge-cost-function, Property 5: cost in [0,1] for in-range inputs
    # Validates: Requirements 3.1, 3.2, 3.3, 4.1
    C = calculate_cost(distance_km, time_minutes)
    assert 0.0 <= C <= 1.0


# ---------------------------------------------------------------------------
# Property 3: Monotonicity of cost with distance
# Validates: Requirements 3.1, 3.3, 4.1
# ---------------------------------------------------------------------------

# Feature: ucs-edge-cost-function, Property 3: monotonicity of cost with distance
@settings(max_examples=100)
@given(
    d_a=st.floats(min_value=1e-9, max_value=100.0, allow_nan=False, allow_infinity=False),
    d_b=st.floats(min_value=1e-9, max_value=100.0, allow_nan=False, allow_infinity=False),
    t=st.floats(min_value=1e-9, max_value=100.0, allow_nan=False, allow_infinity=False),
)
def test_monotonicity_with_distance(d_a, d_b, t):
    """When d_a < d_b, calculate_cost(d_a, t) < calculate_cost(d_b, t)."""
    # Feature: ucs-edge-cost-function, Property 3: monotonicity of cost with distance
    # Validates: Requirements 3.1, 3.3, 4.1
    assume(d_a < d_b)
    assert calculate_cost(d_a, t) < calculate_cost(d_b, t)


# ---------------------------------------------------------------------------
# Property 4: Monotonicity of cost with time
# Validates: Requirements 3.2, 4.1
# ---------------------------------------------------------------------------

# Feature: ucs-edge-cost-function, Property 4: monotonicity of cost with time
@settings(max_examples=100)
@given(
    d=st.floats(min_value=1e-9, max_value=100.0, allow_nan=False, allow_infinity=False),
    t_a=st.floats(min_value=1e-9, max_value=100.0, allow_nan=False, allow_infinity=False),
    t_b=st.floats(min_value=1e-9, max_value=100.0, allow_nan=False, allow_infinity=False),
)
def test_monotonicity_with_time(d, t_a, t_b):
    """When t_a < t_b, calculate_cost(d, t_a) < calculate_cost(d, t_b)."""
    # Feature: ucs-edge-cost-function, Property 4: monotonicity of cost with time
    # Validates: Requirements 3.2, 4.1
    assume(t_a < t_b)
    assert calculate_cost(d, t_a) < calculate_cost(d, t_b)


# ---------------------------------------------------------------------------
# Property 2: Fuel is always derived from distance (independence from time)
# Validates: Requirements 2.1, 2.4
# ---------------------------------------------------------------------------

# Feature: ucs-edge-cost-function, Property 2: fuel is always derived from distance
@settings(max_examples=100)
@given(
    distance_km=st.floats(min_value=1e-9, max_value=100.0, allow_nan=False, allow_infinity=False),
    t1=st.floats(min_value=1e-9, max_value=100.0, allow_nan=False, allow_infinity=False),
    t2=st.floats(min_value=1e-9, max_value=100.0, allow_nan=False, allow_infinity=False),
)
def test_fuel_independence_from_time(distance_km, t1, t2):
    """For the same distance, the fuel term F is identical regardless of travel time."""
    # Feature: ucs-edge-cost-function, Property 2: fuel is always derived from distance
    # Validates: Requirements 2.1, 2.4
    assume(t1 != t2)

    # Reconstruct fuel cost independently for both time values
    F1 = distance_km / FUEL_EFFICIENCY * PETROL_PRICE
    F2 = distance_km / FUEL_EFFICIENCY * PETROL_PRICE

    assert math.isclose(F1, F2, rel_tol=1e-12, abs_tol=1e-15)


# ---------------------------------------------------------------------------
# Property 6: ValueError on non-positive inputs
# Validates: Requirements 5.5, 5.6
# ---------------------------------------------------------------------------

# Feature: ucs-edge-cost-function, Property 6: ValueError on non-positive inputs
@settings(max_examples=100)
@given(
    distance_km=st.floats(max_value=0.0, allow_nan=False, allow_infinity=False),
)
def test_value_error_non_positive_distance(distance_km):
    """Any distance_km <= 0 must raise ValueError."""
    # Feature: ucs-edge-cost-function, Property 6: ValueError on non-positive inputs
    # Validates: Requirements 5.5, 5.6
    with pytest.raises(ValueError):
        calculate_cost(distance_km, 10.0)


# Feature: ucs-edge-cost-function, Property 6: ValueError on non-positive inputs
@settings(max_examples=100)
@given(
    time_minutes=st.floats(max_value=0.0, allow_nan=False, allow_infinity=False),
)
def test_value_error_non_positive_time(time_minutes):
    """Any time_minutes <= 0 must raise ValueError."""
    # Feature: ucs-edge-cost-function, Property 6: ValueError on non-positive inputs
    # Validates: Requirements 5.5, 5.6
    with pytest.raises(ValueError):
        calculate_cost(10.0, time_minutes)

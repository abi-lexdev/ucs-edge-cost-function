# Implementation Plan: UCS Edge Cost Function

## Overview

Implement `calculate_cost(distance_km, time_minutes) -> float` in a single module `edge_cost.py`, along with a unit test file and a property-based test file using Hypothesis.

## Tasks

- [x] 1. Create `edge_cost.py` with constants and the `calculate_cost` function
  - Define all module-level constants: `D_MIN`, `D_MAX`, `T_MIN`, `T_MAX`, `F_MIN`, `F_MAX`, `FUEL_EFFICIENCY`, `PETROL_PRICE`, `W_DISTANCE`, `W_TIME`, `W_FUEL`
  - Implement input validation raising `ValueError` for `distance_km <= 0` or `time_minutes <= 0`
  - Implement fuel cost derivation: `F = (distance_km / FUEL_EFFICIENCY) * PETROL_PRICE`
  - Implement min-max normalization for D, T, and F
  - Implement weighted aggregation: `C = 0.30 * D_n + 0.50 * T_n + 0.20 * F_n`
  - Return `C` as a `float`
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 3.3, 3.4, 4.1, 4.2, 4.3, 4.4, 4.5_

  - [x]* 1.1 Write unit tests in `test_edge_cost.py`
    - Spot-check `calculate_cost(5, 8)` against hand-computed expected value (Sunway→S.Jaya edge)
    - Spot-check `calculate_cost(17, 21)` against hand-computed expected value (maximum edge)
    - Spot-check `calculate_cost(4, 6)` against expected value of 0.0
    - Verify fuel derivation: for `distance_km=13`, F should be approximately 1.073 RM (within 1e-4 tolerance), matching the validation table
    - Assert `ValueError` is raised for `distance_km=0`, `distance_km=-1`, `time_minutes=0`, `time_minutes=-5`
    - Assert return type is `float`
    - _Requirements: 1.3, 2.1, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6_

- [x] 2. Checkpoint — ensure `edge_cost.py` imports cleanly and all unit tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 3. Write property-based tests in `test_edge_cost_properties.py` using Hypothesis
  - Install Hypothesis (`pip install hypothesis`) if not already present
  - Configure `@settings(max_examples=100)` on each test

  - [x]* 3.1 Write property test: weight invariant (Property 7)
    - `# Feature: ucs-edge-cost-function, Property 7: weight invariant`
    - For any `distance_km` in (0, 100] and `time_minutes` in (0, 100], reconstruct D_n, T_n, F_n independently and assert `C == 0.30*D_n + 0.50*T_n + 0.20*F_n` within float tolerance
    - _Requirements: 4.1, 3.1, 3.2, 3.3, 2.1_

  - [x]* 3.2 Write property test: cost in [0, 1] for in-range inputs (Property 5)
    - `# Feature: ucs-edge-cost-function, Property 5: cost in [0,1] for in-range inputs`
    - For any `distance_km` in [4.0, 17.0] and `time_minutes` in [6.0, 21.0], assert `0.0 <= C <= 1.0`
    - _Requirements: 3.1, 3.2, 3.3, 4.1_

  - [x]* 3.3 Write property test: monotonicity with distance (Property 3)
    - `# Feature: ucs-edge-cost-function, Property 3: monotonicity of cost with distance`
    - For any `d_a < d_b` both in (0, 100] and a fixed `time_minutes` in (0, 100], assert `calculate_cost(d_a, t) < calculate_cost(d_b, t)`
    - _Requirements: 3.1, 3.3, 4.1_

  - [x]* 3.4 Write property test: monotonicity with time (Property 4)
    - `# Feature: ucs-edge-cost-function, Property 4: monotonicity of cost with time`
    - For any `t_a < t_b` both in (0, 100] and a fixed `distance_km` in (0, 100], assert `calculate_cost(d, t_a) < calculate_cost(d, t_b)`
    - _Requirements: 3.2, 4.1_

  - [x]* 3.5 Write property test: fuel independence from time (Property 2)
    - `# Feature: ucs-edge-cost-function, Property 2: fuel is always derived from distance`
    - For any fixed `distance_km` and two different `time_minutes` values `t1 != t2`, the reconstructed F (= `distance_km / 47.5 * 3.92`) must be identical regardless of time
    - _Requirements: 2.1, 2.4_

  - [x]* 3.6 Write property test: ValueError on non-positive inputs (Property 6)
    - `# Feature: ucs-edge-cost-function, Property 6: ValueError on non-positive inputs`
    - For any `distance_km <= 0` (using `st.floats(max_value=0.0)`), assert `ValueError` is raised
    - For any `time_minutes <= 0` (using `st.floats(max_value=0.0)`), assert `ValueError` is raised with a valid positive distance
    - _Requirements: 5.5, 5.6_

- [x] 4. Final checkpoint — ensure all unit tests and property tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster MVP
- All property tests use Hypothesis with `@settings(max_examples=100)`
- Each property test comment references its design document property number
- The validation data tables in Section 4 of the spec are for spot-check unit tests only; the implementation never reads from them

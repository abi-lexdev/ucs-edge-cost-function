# Design Document: UCS Edge Cost Function

## Overview

`calculate_cost(distance_km, time_minutes)` is a pure Python function that computes the normalized weighted cost of a single graph edge for use by a Uniform Cost Search algorithm. It takes a distance (km) and travel time (minutes), derives the fuel cost from distance alone, normalizes all three values using fixed min-max bounds, and returns a single float `C` in the range [0.0, 1.0].

No UCS, graph, or route logic is implemented here.

---

## Architecture

The feature is a single self-contained Python module: `edge_cost.py`. It has no external dependencies and no I/O. All constants are module-level literals. The function is fully deterministic and side-effect-free.

```
edge_cost.py
  ├── Constants (D_MIN, D_MAX, T_MIN, T_MAX, F_MIN, F_MAX,
  │              FUEL_EFFICIENCY, PETROL_PRICE,
  │              W_DISTANCE, W_TIME, W_FUEL)
  └── calculate_cost(distance_km: float, time_minutes: float) -> float
```

---

## Components and Interfaces

### Module: `edge_cost.py`

#### Constants

| Name             | Value  | Unit   | Description                        |
|------------------|--------|--------|------------------------------------|
| `D_MIN`          | 4.0    | km     | Global minimum edge distance       |
| `D_MAX`          | 17.0   | km     | Global maximum edge distance       |
| `T_MIN`          | 6.0    | min    | Global minimum edge travel time    |
| `T_MAX`          | 21.0   | min    | Global maximum edge travel time    |
| `F_MIN`          | 0.33   | RM     | Global minimum edge fuel cost      |
| `F_MAX`          | 1.40   | RM     | Global maximum edge fuel cost      |
| `FUEL_EFFICIENCY`| 47.5   | km/L   | Vehicle fuel efficiency            |
| `PETROL_PRICE`   | 3.92   | RM/L   | RON95 petrol price                 |
| `W_DISTANCE`     | 0.30   | —      | Weight for normalized distance     |
| `W_TIME`         | 0.50   | —      | Weight for normalized time         |
| `W_FUEL`         | 0.20   | —      | Weight for normalized fuel cost    |

#### Function: `calculate_cost`

```python
def calculate_cost(distance_km: float, time_minutes: float) -> float
```

**Parameters**
- `distance_km` — edge distance in kilometres (must be > 0)
- `time_minutes` — edge travel time in minutes (must be > 0)

**Returns**
- `float` — the weighted normalized edge cost C

**Raises**
- `ValueError` — if `distance_km <= 0` or `time_minutes <= 0`

---

## Data Models

No data structures beyond primitive floats. All state is local to the function call.

### Computation Pipeline (per call)

```
distance_km, time_minutes
        │
        ▼
[Input Validation]   distance_km > 0, time_minutes > 0
        │
        ▼
[Fuel Derivation]    F = (distance_km / FUEL_EFFICIENCY) * PETROL_PRICE
        │
        ▼
[Normalization]      D_n = (distance_km  - D_MIN) / (D_MAX - D_MIN)
                     T_n = (time_minutes - T_MIN) / (T_MAX - T_MIN)
                     F_n = (F            - F_MIN) / (F_MAX - F_MIN)
        │
        ▼
[Aggregation]        C = W_DISTANCE * D_n + W_TIME * T_n + W_FUEL * F_n
        │
        ▼
       float C
```

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

---

Property 1: Boundary inputs normalize to 0 or 1
*For any* call where `distance_km` equals D_MIN (4.0), the contribution of D_n to C must be consistent with D_n = 0.0; similarly D_MAX maps to D_n = 1.0, T_MIN/T_MAX map T_n to 0.0/1.0.
**Validates: Requirements 5.1, 5.2, 5.3, 5.4**

---

Property 2: Fuel is always derived from distance
*For any* pair of edges with identical `distance_km` but different `time_minutes`, the computed fuel cost F (and therefore F_n) must be identical in both calls.
**Validates: Requirements 2.1, 2.4**

---

Property 3: Monotonicity of cost with distance
*For any* two calls where `distance_km_a < distance_km_b` and `time_minutes` is held constant, the returned cost for `distance_km_a` must be strictly less than for `distance_km_b` (since both D_n and F_n increase with distance).
**Validates: Requirements 3.1, 3.3, 4.1**

---

Property 4: Monotonicity of cost with time
*For any* two calls where `time_minutes_a < time_minutes_b` and `distance_km` is held constant, the returned cost for `time_minutes_a` must be strictly less than for `time_minutes_b`.
**Validates: Requirements 3.2, 4.1**

---

Property 5: Cost is within [0.0, 1.0] for in-range inputs
*For any* `distance_km` in [D_MIN, D_MAX] and `time_minutes` in [T_MIN, T_MAX], the returned cost C must satisfy `0.0 <= C <= 1.0`.
**Validates: Requirements 3.1, 3.2, 3.3, 4.1**

---

Property 6: Invalid inputs raise ValueError
*For any* call where `distance_km <= 0` or `time_minutes <= 0`, the function must raise a `ValueError`.
**Validates: Requirements 5.5, 5.6**

---

Property 7: Weight invariant
*For any* valid input, the returned C equals exactly `0.30 * D_n + 0.50 * T_n + 0.20 * F_n`, verifiable by reconstructing each term independently.
**Validates: Requirements 4.1, 4.2, 4.3, 4.4**

---

## Error Handling

| Condition              | Behaviour                                              |
|------------------------|--------------------------------------------------------|
| `distance_km <= 0`     | Raise `ValueError("distance_km must be greater than 0")` |
| `time_minutes <= 0`    | Raise `ValueError("time_minutes must be greater than 0")` |

No other error conditions exist. Inputs outside the known graph range (but still positive) are accepted; normalization may produce values outside [0, 1] in that case, which is acceptable for UCS use with novel edges.

---

## Testing Strategy

### Unit Tests (`test_edge_cost.py`)

Focus on concrete, deterministic examples from the known data set and boundary behaviour:

- **Known edge spot-checks**: e.g. `calculate_cost(5, 8)` (Sunway→S.Jaya) should return the expected float computed by hand.
- **Boundary values**: `distance_km=4, time_minutes=6` should yield minimum D_n=0 and T_n=0; `distance_km=17, time_minutes=21` should yield maximum values.
- **Error conditions**: `distance_km=0`, `distance_km=-1`, `time_minutes=0`, `time_minutes=-5` must all raise `ValueError`.
- **Fuel derivation**: verify F = (D / 47.5) * 3.92 for a known distance matches expected RM value from the validation table (within float tolerance).

### Property-Based Tests (`test_edge_cost_properties.py`)

Using **Hypothesis** (the standard Python property-based testing library).

Each property-based test must run a minimum of **100 iterations**.

Each test must include a comment tagging it to its design property, using the format:
`# Feature: ucs-edge-cost-function, Property N: <property_text>`

| Test | Design Property | Strategy |
|------|----------------|----------|
| Boundary normalization | Property 1 | `st.sampled_from([4.0, 17.0])` for distance, `st.sampled_from([6.0, 21.0])` for time |
| Fuel independence of time | Property 2 | Fixed distance, `st.floats` for time; compare reconstructed F values |
| Monotonicity w.r.t. distance | Property 3 | Generate `d_a < d_b` from `(D_MIN, D_MAX]`, fixed time |
| Monotonicity w.r.t. time | Property 4 | Generate `t_a < t_b` from `(T_MIN, T_MAX]`, fixed distance |
| Cost in [0, 1] for in-range inputs | Property 5 | `st.floats(min_value=4.0, max_value=17.0)` × `st.floats(min_value=6.0, max_value=21.0)` |
| ValueError on non-positive inputs | Property 6 | `st.floats(max_value=0.0)` for each parameter |
| Weight invariant | Property 7 | Full valid input range; reconstruct and compare |

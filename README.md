# UCS Edge Cost Function

A pure Python function that computes the normalised weighted cost of a single graph edge for use by a **Uniform Cost Search** algorithm.

Built for a 7-node graph centred on Sunway, Malaysia. The function combines travel distance, travel time and derived fuel cost into one comparable weight.

## Overview

Uniform Cost Search expands the lowest-cost node first, so the quality of the search depends entirely on how edge cost is defined. This module isolates that calculation as a single, testable, side-effect-free function:

```python
def calculate_cost(distance_km: float, time_minutes: float) -> float
```

It does **not** implement UCS, graph traversal or route generation — only the cost of one edge.

## Formula

```
F   = (distance_km / 47.5) * 3.92          # fuel cost, RM
D_n = (distance_km  - 4)  / (17 - 4)       # normalised distance
T_n = (time_minutes - 6)  / (21 - 6)       # normalised time
F_n = (F - F_MIN) / (F_MAX - F_MIN)        # normalised fuel

C   = 0.30 * D_n + 0.50 * T_n + 0.20 * F_n
```

Time is weighted highest (0.50), since for urban travel it is the dominant factor in perceived cost. Fuel is weighted lowest (0.20) because it is a small fraction of the total.

`F_MIN` and `F_MAX` are derived from `D_MIN` and `D_MAX` rather than hard-coded, so `F_n` is guaranteed to land in `[0, 1]` for any in-range distance.

Invalid input raises `ValueError` — the function never silently returns a misleading cost.

## Testing

**16 tests, all passing** (`pytest -q` → `16 passed in 0.97s`).

The suite has two halves:

**`test_edge_cost.py` — 9 unit tests** with hand-computed expected values, including the exact boundary cases `(4, 6) → 0.0` and `(17, 21) → 1.0`.

**`test_edge_cost_properties.py` — 7 property-based tests** using [Hypothesis](https://hypothesis.readthedocs.io/), each mapped to a requirement. These assert universal invariants across hundreds of generated inputs rather than fixed examples:

| Property | Assertion |
|---|---|
| Cost range | Output always in `[0, 1]` for in-range inputs |
| Monotonicity (distance) | Greater distance never lowers cost |
| Monotonicity (time) | Greater time never lowers cost |
| Weight invariant | `C` always equals `0.30·D_n + 0.50·T_n + 0.20·F_n` |
| Fuel independence | Fuel depends only on distance, never on time |
| Input validity | `ValueError` raised for non-positive inputs |

Property-based testing is the interesting part: example-based tests confirm a handful of known cases, while property tests assert behaviour holds for *all* valid inputs.

## Requirements

Python 3.9+

```bash
pip install -r requirements.txt
```

## Run the tests

```bash
pytest -q
```

## Project structure

```
.
├── edge_cost.py                      # the function and its constants
├── test_edge_cost.py                 # 9 unit tests with hand-computed values
├── test_edge_cost_properties.py      # 7 Hypothesis property-based tests
├── requirements.txt
└── .kiro/specs/ucs-edge-cost-function/
    ├── requirements.md               # 5 requirements with acceptance criteria
    ├── design.md                     # architecture and validation tables
    └── tasks.md                      # implementation plan, all tasks complete
```

The `specs/` directory is kept deliberately. It records the requirements, design and task breakdown the code was written against — a spec-first workflow where every test maps back to a numbered requirement.

## Notes

Developed as coursework for CSC3206. Published as a portfolio piece to show property-based testing, pure-function design and spec-driven development.

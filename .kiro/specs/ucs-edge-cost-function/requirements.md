# Requirements Document

## Introduction

This feature implements a single edge cost calculation function for use in a Uniform Cost Search (UCS) algorithm. The function computes a normalized weighted cost for a directed edge between two locations in a 7-node graph centered on Sunway, Malaysia. The output is a single float representing the combined normalized cost of distance, time, and fuel for that edge.

The function does NOT implement UCS, route traversal, or graph generation — it is solely responsible for computing the cost of a single edge given its distance and travel time.

## Glossary

- **Edge**: A directed connection between two locations in the graph.
- **Edge_Cost_Function**: The Python function `calculate_cost()` being specified here.
- **D**: Travel distance of an edge, in kilometres (km).
- **T**: Travel time of an edge, in minutes.
- **F**: Estimated fuel cost of an edge, in Malaysian Ringgit (RM).
- **D_n**: Min-Max normalized travel distance.
- **T_n**: Min-Max normalized travel time.
- **F_n**: Min-Max normalized fuel cost.
- **C**: The final weighted edge cost returned by the function.
- **Min-Max Normalization**: A scaling technique that maps a value to the range [0, 1] using known minimum and maximum bounds.
- **Fuel_Efficiency**: The vehicle's fuel consumption rate, fixed at 47.5 km/L.
- **Petrol_Price**: The price of RON95 petrol, fixed at RM 3.92/L.
- **D_min / D_max**: Known global minimum (4 km) and maximum (17 km) distances across all edges.
- **T_min / T_max**: Known global minimum (6 min) and maximum (21 min) travel times across all edges.
- **F_min / F_max**: Known global minimum (RM 0.33) and maximum (RM 1.40) fuel costs across all edges.

---

## Requirements

### Requirement 1: Function Signature and Inputs

**User Story:** As a UCS algorithm developer, I want a well-defined function interface, so that I can integrate the edge cost function without ambiguity.

#### Acceptance Criteria

1. THE Edge_Cost_Function SHALL be named `calculate_cost`.
2. THE Edge_Cost_Function SHALL accept exactly two parameters: `distance_km` (float) and `time_minutes` (float).
3. THE Edge_Cost_Function SHALL return a single float value representing the computed edge cost.
4. THE Edge_Cost_Function SHALL produce no side effects such as printing to standard output or writing to files.

---

### Requirement 2: Fuel Cost Calculation

**User Story:** As a developer, I want the fuel cost derived purely from the distance value, so that no external data source is required for the calculation.

#### Acceptance Criteria

1. WHEN `calculate_cost` is called, THE Edge_Cost_Function SHALL compute fuel cost F using the formula: `F = (distance_km / 47.5) * 3.92`.
2. THE Edge_Cost_Function SHALL use a fixed fuel efficiency of 47.5 km/L.
3. THE Edge_Cost_Function SHALL use a fixed petrol price of RM 3.92/L.
4. THE Edge_Cost_Function SHALL NOT read from any pre-stored fuel matrix or lookup table.

---

### Requirement 3: Min-Max Normalization

**User Story:** As a developer, I want each raw metric normalized to [0, 1] using fixed known bounds, so that the three criteria are comparable on a common scale.

#### Acceptance Criteria

1. WHEN normalizing distance, THE Edge_Cost_Function SHALL apply `D_n = (distance_km - 4) / (17 - 4)`.
2. WHEN normalizing time, THE Edge_Cost_Function SHALL apply `T_n = (time_minutes - 6) / (21 - 6)`.
3. WHEN normalizing fuel cost, THE Edge_Cost_Function SHALL apply `F_n = (F - 0.33) / (1.40 - 0.33)`.
4. THE Edge_Cost_Function SHALL use the hard-coded bounds: D_min=4, D_max=17, T_min=6, T_max=21, F_min=0.33, F_max=1.40.

---

### Requirement 4: Weighted Cost Aggregation

**User Story:** As a developer, I want the three normalized metrics combined into one scalar cost, so that the UCS algorithm has a single comparable value per edge.

#### Acceptance Criteria

1. THE Edge_Cost_Function SHALL compute the final cost as: `C = 0.30 * D_n + 0.50 * T_n + 0.20 * F_n`.
2. THE Edge_Cost_Function SHALL apply a distance weight of exactly 0.30.
3. THE Edge_Cost_Function SHALL apply a time weight of exactly 0.50.
4. THE Edge_Cost_Function SHALL apply a fuel weight of exactly 0.20.
5. THE Edge_Cost_Function SHALL return C as a float.

---

### Requirement 5: Input Validity and Edge Cases

**User Story:** As a developer integrating this function, I want the function to handle boundary and invalid inputs predictably, so that the UCS algorithm does not produce undefined behaviour.

#### Acceptance Criteria

1. WHEN `distance_km` equals D_min (4.0), THE Edge_Cost_Function SHALL return a cost where D_n equals 0.0.
2. WHEN `distance_km` equals D_max (17.0), THE Edge_Cost_Function SHALL return a cost where D_n equals 1.0.
3. WHEN `time_minutes` equals T_min (6.0), THE Edge_Cost_Function SHALL return a cost where T_n equals 0.0.
4. WHEN `time_minutes` equals T_max (21.0), THE Edge_Cost_Function SHALL return a cost where T_n equals 1.0.
5. IF `distance_km` is less than or equal to 0, THEN THE Edge_Cost_Function SHALL raise a `ValueError` with a descriptive message.
6. IF `time_minutes` is less than or equal to 0, THEN THE Edge_Cost_Function SHALL raise a `ValueError` with a descriptive message.

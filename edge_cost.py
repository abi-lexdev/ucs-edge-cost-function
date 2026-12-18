"""
cost_function.py — UCS Edge Cost Function

Computes a normalized weighted cost for a directed edge in a 7-node graph
centered on Sunway, Malaysia. Used by a Uniform Cost Search algorithm.
"""

# --- Distance bounds (km) ---
D_MIN: float = 4.0
D_MAX: float = 17.0

# --- Time bounds (minutes) ---
T_MIN: float = 6.0
T_MAX: float = 21.0

# --- Fuel cost bounds (RM) ---
# Derived exactly from D_MIN and D_MAX so that F_n is always in [0, 1]
# for any distance in [D_MIN, D_MAX]:
#   F_MIN = (D_MIN / FUEL_EFFICIENCY) * PETROL_PRICE = (4.0  / 47.5) * 3.92 ≈ 0.33053
#   F_MAX = (D_MAX / FUEL_EFFICIENCY) * PETROL_PRICE = (17.0 / 47.5) * 3.92 ≈ 1.40295
F_MIN: float = (4.0  / 47.5) * 3.92   # ≈ 0.33053 RM
F_MAX: float = (17.0 / 47.5) * 3.92   # ≈ 1.40295 RM

# --- Vehicle / fuel constants ---
FUEL_EFFICIENCY: float = 47.5   # km/L
PETROL_PRICE: float = 3.92      # RM/L (RON95)

# --- Aggregation weights ---
W_DISTANCE: float = 0.30
W_TIME: float = 0.50
W_FUEL: float = 0.20


def calculate_cost(distance_km: float, time_minutes: float) -> float:
    """Compute the normalized weighted edge cost for a UCS graph edge.

    Parameters
    ----------
    distance_km : float
        Travel distance of the edge in kilometres. Must be > 0.
    time_minutes : float
        Travel time of the edge in minutes. Must be > 0.

    Returns
    -------
    float
        Weighted normalized edge cost C = W_DISTANCE*D_n + W_TIME*T_n + W_FUEL*F_n.

    Raises
    ------
    ValueError
        If ``distance_km`` or ``time_minutes`` is less than or equal to 0.
    """
    # --- Input validation ---
    if distance_km <= 0:
        raise ValueError("distance_km must be greater than 0")
    if time_minutes <= 0:
        raise ValueError("time_minutes must be greater than 0")

    # --- Fuel cost derivation ---
    F: float = (distance_km / FUEL_EFFICIENCY) * PETROL_PRICE

    # --- Min-max normalization ---
    D_n: float = (distance_km - D_MIN) / (D_MAX - D_MIN)
    T_n: float = (time_minutes - T_MIN) / (T_MAX - T_MIN)
    F_n: float = (F - F_MIN) / (F_MAX - F_MIN)

    # --- Weighted aggregation ---
    C: float = W_DISTANCE * D_n + W_TIME * T_n + W_FUEL * F_n

    return float(C)

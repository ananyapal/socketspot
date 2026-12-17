"""Deterministic seating recommendations for one validated café snapshot."""


def recommend_seats(seats, charging_required):
    """Return status, recommendations and fallbacks without modifying input.

    Input rows have unique seat IDs and normalized boolean flags. A socket
    marked None is inapplicable. Each returned row includes a reason.
    """
    if not isinstance(charging_required, bool):
        raise TypeError("charging_required must be a boolean")

    no_access, busy, ready = [], [], []
    snapshots = set()
    for seat in seats:
        snapshots.add((seat.get("observation_date"), seat.get("observation_time_ist")))
        if len(snapshots) > 1:
            raise ValueError("Select a single snapshot before ranking seats.")
        if seat["occupied"]:
            continue

        if not seat["charging_access"]:
            group = no_access
            reason = "Vacant with no charging access. Leaves charging seats free."
        elif seat["socket_in_use"] is False:
            group = ready
            reason = "Vacant with an accessible, unused socket."
        else:
            group = busy
            reason = "Vacant, but the socket is already in use."
        group.append({**seat, "reason": reason})

    for group in (no_access, busy, ready):
        group.sort(key=lambda row: row["seat_id"])

    # Use seats without an available socket first when power is optional.
    if charging_required:
        recommendations = ready
        fallbacks = no_access + busy
    else:
        recommendations = no_access + busy + ready
        fallbacks = []

    if not snapshots:
        status = "no_data"
    elif recommendations:
        status = "ok"
    elif fallbacks:
        status = "charging_unavailable"
    else:
        status = "fully_occupied"

    return {
        "status": status,
        "recommendations": recommendations,
        "fallbacks": fallbacks,
    }

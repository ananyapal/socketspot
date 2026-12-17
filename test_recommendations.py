import pytest

from recommendations import recommend_seats


def seat(number, socket=None, occupied=False, time="15:45"):
    return {
        "seat_id": f"S{number:02}",
        "observation_date": "2026-12-17",
        "observation_time_ist": time,
        "occupied": occupied,
        "charging_access": socket is not None,
        "socket_in_use": socket,
    }


def ids(rows):
    return [row["seat_id"] for row in rows]


@pytest.mark.parametrize("required", [True, False])
def test_observed_snapshot(required):
    rows = [
        seat(i, i in {1, 2, 3, 4, 6, 7, 8} if i <= 12 else None,
             occupied=i not in {9, 12, 13, 14, 16, 17, 18, 19, 20})
        for i in range(1, 21)
    ]
    result = recommend_seats(reversed(rows), required)
    ready = ["S09", "S12"]
    other = ["S13", "S14", "S16", "S17", "S18", "S19", "S20"]
    assert result["status"] == "ok"
    assert ids(result["recommendations"]) == (ready if required else other + ready)
    assert ids(result["fallbacks"]) == (other if required else [])
    assert result == recommend_seats(rows, required)


def test_busy_socket_is_fallback_only_when_power_required():
    rows = [seat(1, False), seat(2, True), seat(3)]
    result = recommend_seats(rows, True)
    assert ids(result["recommendations"]) == ["S01"]
    assert ids(result["fallbacks"]) == ["S03", "S02"]
    assert "in use" in result["fallbacks"][1]["reason"]
    assert ids(recommend_seats(rows, False)["recommendations"]) == ["S03", "S02", "S01"]


def test_no_charging_available():
    result = recommend_seats([seat(1, False, True), seat(2), seat(3, True)], True)
    assert result["status"] == "charging_unavailable"
    assert result["recommendations"] == []
    assert ids(result["fallbacks"]) == ["S02", "S03"]


@pytest.mark.parametrize("required", [True, False])
@pytest.mark.parametrize("rows,status", [
    ([], "no_data"),
    ([seat(1, False, True), seat(2, None, True)], "fully_occupied"),
])
def test_no_results(rows, status, required):
    assert recommend_seats(rows, required) == {
        "status": status, "recommendations": [], "fallbacks": []
    }


def test_explanations_and_input_preservation():
    rows = [seat(3), seat(2, True), seat(1, False)]
    original = [row.copy() for row in rows]
    result = recommend_seats(rows, True)
    reasons = {s["reason"] for s in result["recommendations"] + result["fallbacks"]}
    assert len(reasons) == 3 and all(reasons)
    assert rows == original


def test_mixed_snapshots_rejected_even_if_newer_seat_is_occupied():
    with pytest.raises(ValueError, match="single snapshot"):
        recommend_seats([seat(1, False), seat(1, False, True, "16:00")], True)


def test_reject_string_preference():
    with pytest.raises(TypeError):
        recommend_seats([], "No")

import pytest

from data_loader import load_data

HEADER = "seat_id,observation_date,observation_time_ist,charging_access,occupied,laptop_user,socket_in_use"
ROW = "S01,2026-12-17,15:45,Yes,No,No,No"


def read(tmp_path, *rows, header=HEADER):
    path = tmp_path / "data.csv"
    path.write_text("\n".join([header, *rows]), encoding="utf-8-sig")
    return load_data(path)


def test_snapshot(tmp_path):
    rows = []
    for i in range(1, 21):
        access = i <= 12
        occupied = i in (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 15)
        laptop = i in (1, 2, 3, 4, 6, 7, 8, 15)
        flags = ["Yes" if flag else "No" for flag in (access, occupied, laptop)]
        flags.append(flags[2] if access else "N/A")
        rows.append(f"S{i:02},2026-12-17,15:45," + ",".join(flags))
    seats, errors, warnings = read(tmp_path, *rows)
    assert len(seats) == 20 and not errors and not warnings
    assert seats[14]["socket_in_use"] is None
    assert [s["seat_id"] for s in seats if not s["occupied"]
            and s["socket_in_use"] is False] == ["S09", "S12"]


@pytest.mark.parametrize("header", ["", "seat_id", HEADER, HEADER + ",seat_id"])
def test_bad_file(tmp_path, header):
    with pytest.raises(ValueError):
        read(tmp_path, header=header)


@pytest.mark.parametrize("flags", [
    "Yes,,No,No", "Yes,Maybe,No,No", "Yes,No,Yes,No",
    "No,Yes,No,Yes", "No,Yes,No,No", "Yes,No,No,N/A",
    "Yes,No,No", "Yes,No,No,No,extra",
])
def test_bad_row_preserves_other_seats(tmp_path, flags):
    seats, errors, _ = read(tmp_path, "S02,2026-12-17,15:45," + flags, ROW)
    assert len(seats) == 1 and "Line 2" in errors[0]


def test_duplicate_scope(tmp_path):
    later = ROW.replace("15:45", "16:00")
    seats, errors, _ = read(tmp_path, ROW, ROW.lower(), later)
    assert errors and [s["observation_time_ist"] for s in seats] == ["16:00"]


def test_unusual_observation(tmp_path):
    seats, errors, warnings = read(tmp_path, ROW[:-2] + " YES ")
    assert seats[0]["socket_in_use"] is True and warnings and not errors


@pytest.mark.parametrize("stamp", ["2026-02-30,15:45", "2026-12-17,25:00"])
def test_invalid_snapshot(tmp_path, stamp):
    seats, errors, _ = read(tmp_path, ROW.replace("2026-12-17,15:45", stamp))
    assert not seats and errors

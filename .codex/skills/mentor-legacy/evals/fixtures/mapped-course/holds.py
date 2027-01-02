"""A small model of seat holds. Run it with: python3 holds.py"""

HOLD_SECONDS = 5 * 60


def try_hold(seat, buyer, now):
    """Return True when this call takes the seat.

    False means only that this call took nothing. The same buyer may already
    hold the seat.
    """
    if seat["holder"] is None or seat["held_until"] <= now:
        seat["holder"] = buyer
        seat["held_until"] = now + HOLD_SECONDS
        return True
    return False


if __name__ == "__main__":
    a7 = {"holder": None, "held_until": 0}
    assert try_hold(a7, "ravi", 0)
    assert not try_hold(a7, "mei", HOLD_SECONDS - 1)
    assert try_hold(a7, "mei", HOLD_SECONDS)
    print("holds behave as described for", HOLD_SECONDS, "seconds")

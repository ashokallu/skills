def has_pair(amounts, target):
    """Return True when two different entries add up to `target`."""
    seen = set()
    for amount in amounts:
        seen.add(amount)
        if target - amount in seen:
            return True
    return False

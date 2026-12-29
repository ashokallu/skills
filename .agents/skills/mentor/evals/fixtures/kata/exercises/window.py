def best_window(numbers, size):
    """Return the largest sum of `size` neighbours."""
    # Find the bug.
    total = 0
    best = float("-inf")
    for index, number in enumerate(numbers):
        total += number
        if index >= size - 1:
            best = max(best, total)
    return best

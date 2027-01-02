def best_window(numbers, size):
    """Return the largest sum of `size` neighbours."""
    if size < 1 or size > len(numbers):
        raise ValueError("size must fit the list")
    total = 0
    best = float("-inf")
    for index, number in enumerate(numbers):
        total += number
        if index >= size:
            total -= numbers[index - size]
        if index >= size - 1:
            best = max(best, total)
    return best

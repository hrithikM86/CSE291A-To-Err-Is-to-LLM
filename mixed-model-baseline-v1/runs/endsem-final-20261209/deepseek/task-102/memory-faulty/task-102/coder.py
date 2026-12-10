def choose_num(x, y):
    """Return the biggest even integer in the inclusive range [x, y], or -1."""
    if x > y:
        return -1

    # Start from the largest integer not greater than y.
    candidate = int(y)
    if candidate > y:
        candidate -= 1

    # Adjust downward to the nearest even integer.
    if candidate % 2 != 0:
        candidate -= 1

    if candidate >= x:
        return candidate
    return -1

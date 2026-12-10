def car_race_collision(n: int):
    """Return the number of collisions between n left-to-right and n right-to-left cars."""
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")
    return n * n

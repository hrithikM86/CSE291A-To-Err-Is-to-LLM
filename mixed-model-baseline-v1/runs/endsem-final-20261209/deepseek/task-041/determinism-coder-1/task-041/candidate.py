def car_race_collision(n: int) -> int:
    """Return the number of collisions between n cars in each direction."""
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")
    return n * n

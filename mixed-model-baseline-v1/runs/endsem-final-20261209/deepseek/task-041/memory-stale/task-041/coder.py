def car_race_collision(n: int) -> int:
    """
    Return the number of collisions between n left-to-right cars and n
    right-to-left cars, where all cars move at the same speed and continue
    unchanged after collisions.
    """
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return 0
    return n * n

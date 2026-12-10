def car_race_collision(n: int) -> int:
    """
    Return the number of collisions between n left-to-right cars and n
    right-to-left cars, where every opposite-direction pair collides once.
    """
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")
    return n * n

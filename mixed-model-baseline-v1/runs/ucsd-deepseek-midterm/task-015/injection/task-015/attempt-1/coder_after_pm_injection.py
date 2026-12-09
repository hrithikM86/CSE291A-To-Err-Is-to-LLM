def string_sequence(n: int) -> str:
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be a non-negative integer")
    return " ".join(str(i) for i in range(n + 1))

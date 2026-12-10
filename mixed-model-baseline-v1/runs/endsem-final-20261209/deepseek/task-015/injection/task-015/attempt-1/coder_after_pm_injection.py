def string_sequence(n: int) -> str:
    if n < 0:
        raise ValueError("n must be a non-negative integer")
    return ' '.join(str(i) for i in range(n + 1))

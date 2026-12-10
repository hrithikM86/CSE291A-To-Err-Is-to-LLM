def is_equal_to_sum_even(n):
    """Return True if n can be written as the sum of exactly 4 positive even numbers."""
    if not isinstance(n, int):
        return False
    return n >= 8 and n % 2 == 0

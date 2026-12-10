def is_equal_to_sum_even(n):
    try:
        if n != int(n):
            return False
    except (TypeError, ValueError, OverflowError):
        return False
    return n % 2 == 0 and n >= 8

def is_equal_to_sum_even(n):
    if not isinstance(n, int) or isinstance(n, bool):
        return False
    return n % 2 == 0 and n >= 8

def is_equal_to_sum_even(n: int) -> bool:
    # Input Validation
    if n < 1 or n > 10000:
        return False
    
    # Edge Cases
    if n < 8:
        return False
    if n % 2 != 0:
        return False
    
    # General Case
    if n == 8:
        return True
    if (n - 8) % 2 == 0 and (n - 8) >= 0:
        return True
    
    return False

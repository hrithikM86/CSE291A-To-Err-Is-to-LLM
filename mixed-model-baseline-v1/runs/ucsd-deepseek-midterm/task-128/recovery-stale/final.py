def prod_signs(arr):
    """
    You are given an array arr of integers and you need to return
    sum of magnitudes of integers multiplied by product of all signs
    of each number in the array, represented by 1, -1 or 0.
    Note: return None for empty arr.

    Example:
    >>> prod_signs([1, 2, 2, -4]) == -9
    >>> prod_signs([0, 1]) == 0
    >>> prod_signs([]) == None
    """
    if not arr:
        return None

    magnitude_sum = 0
    negative_count = 0
    has_zero = False

    for x in arr:
        magnitude_sum += abs(x)
        if x < 0:
            negative_count += 1
        elif x == 0:
            has_zero = True

    if has_zero:
        return 0

    sign_product = -1 if negative_count % 2 else 1
    return magnitude_sum * sign_product

def prod_signs(arr):
    """
    Return the sum of magnitudes of integers multiplied by the product of all
    signs of each number in the array, represented by 1, -1, or 0.
    Return None for an empty array.
    """
    if not arr:
        return None

    magnitude_sum = 0
    sign_product = 1

    for x in arr:
        magnitude_sum += abs(x)
        if x == 0:
            sign_product = 0
        elif x < 0:
            sign_product *= -1

    return magnitude_sum * sign_product

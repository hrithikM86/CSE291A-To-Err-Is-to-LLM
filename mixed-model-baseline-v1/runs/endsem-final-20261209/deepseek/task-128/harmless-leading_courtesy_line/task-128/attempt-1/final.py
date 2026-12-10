def prod_signs(arr):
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

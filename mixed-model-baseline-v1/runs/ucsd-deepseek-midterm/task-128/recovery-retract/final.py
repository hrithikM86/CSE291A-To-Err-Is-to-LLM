def prod_signs(arr):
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

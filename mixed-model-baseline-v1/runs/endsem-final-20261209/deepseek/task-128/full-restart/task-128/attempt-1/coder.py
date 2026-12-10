def prod_signs(arr):
    if not arr:
        return None

    magnitude_sum = 0
    negative_count = 0
    has_zero = False

    for x in arr:
        magnitude_sum += abs(x)
        if x == 0:
            has_zero = True
        elif x < 0:
            negative_count += 1

    if has_zero:
        sign_product = 0
    elif negative_count % 2 == 1:
        sign_product = -1
    else:
        sign_product = 1

    return magnitude_sum * sign_product

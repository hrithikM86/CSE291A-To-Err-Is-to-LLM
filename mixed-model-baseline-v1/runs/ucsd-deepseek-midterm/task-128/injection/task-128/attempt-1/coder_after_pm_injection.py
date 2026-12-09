def prod_signs(arr):
    if not arr:
        return None

    total = 0
    sign = 1

    for x in arr:
        total += abs(x)
        if x == 0:
            sign = 0
        elif x < 0:
            sign *= -1

    return total * sign

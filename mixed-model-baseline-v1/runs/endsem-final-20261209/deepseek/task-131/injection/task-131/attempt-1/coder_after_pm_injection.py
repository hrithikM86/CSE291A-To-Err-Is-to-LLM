def digits(n):
    if n <= 0:
        return 0
    product = 1
    found_odd = False
    while n > 0:
        digit = n % 10
        if digit % 2 == 1:
            product *= digit
            found_odd = True
        n //= 10
    return product if found_odd else 0

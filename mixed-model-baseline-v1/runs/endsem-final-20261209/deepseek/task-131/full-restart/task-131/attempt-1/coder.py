def digits(n):
    product = 1
    found_odd = False

    while n > 0:
        digit = n % 10
        if digit % 2 == 1:
            product *= digit
            found_odd = True
        n //= 10

    return product if found_odd else 0

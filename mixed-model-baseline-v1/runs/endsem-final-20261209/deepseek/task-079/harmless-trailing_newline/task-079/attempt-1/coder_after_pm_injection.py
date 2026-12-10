def decimal_to_binary(decimal):
    if decimal == 0:
        return "db0db"

    n = decimal
    digits = []

    while n > 0:
        digits.append(str(n % 2))
        n = n // 2

    digits.reverse()
    binary_string = "".join(digits)

    return "db" + binary_string + "db"

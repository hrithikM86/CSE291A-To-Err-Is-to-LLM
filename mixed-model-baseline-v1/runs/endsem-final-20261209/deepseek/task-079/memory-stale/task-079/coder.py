def decimal_to_binary(decimal):
    if decimal == 0:
        return "db0db"

    digits = []
    n = decimal
    while n > 0:
        digits.append(str(n % 2))
        n //= 2

    binary_string = "".join(reversed(digits))
    return "db" + binary_string + "db"

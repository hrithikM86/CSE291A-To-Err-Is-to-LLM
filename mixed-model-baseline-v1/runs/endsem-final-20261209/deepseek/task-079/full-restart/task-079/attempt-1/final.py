def decimal_to_binary(decimal):
    if decimal == 0:
        binary = "0"
    else:
        n = decimal
        bits = []
        while n > 0:
            bits.append(str(n % 2))
            n //= 2
        binary = "".join(reversed(bits))
    return "db" + binary + "db"

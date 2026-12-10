def decimal_to_binary(decimal):
    if decimal == 0:
        digits = "0"
    else:
        digits = ""
        n = decimal
        while n > 0:
            digits = str(n % 2) + digits
            n //= 2
    digits = digits.zfill(8)
    return "db" + digits + "db"

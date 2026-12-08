def decimal_to_binary(decimal):
    if decimal == 0:
        binary = "0"
    else:
        remainders = []
        while decimal > 0:
            remainders.append(str(decimal % 2))
            decimal //= 2
        binary = "".join(reversed(remainders))
    return "db" + binary + "db"

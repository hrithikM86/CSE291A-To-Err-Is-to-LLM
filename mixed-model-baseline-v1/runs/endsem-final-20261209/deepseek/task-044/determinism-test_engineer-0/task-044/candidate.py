def change_base(x: int, base: int):
    if x == 0:
        return "0"

    negative = x < 0
    if negative:
        x = -x

    digits = []
    while x > 0:
        digits.append(str(x % base))
        x //= base

    result = "".join(reversed(digits))
    return "-" + result if negative else result

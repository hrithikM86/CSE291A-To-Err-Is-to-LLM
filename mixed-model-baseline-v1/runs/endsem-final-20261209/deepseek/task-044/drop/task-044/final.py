def change_base(x: int, base: int):
    if x == 0:
        return "0"
    sign = ""
    if x < 0:
        sign = "-"
        x = -x
    digits = []
    while x > 0:
        digits.append(str(x % base))
        x //= base
    return sign + "".join(reversed(digits))

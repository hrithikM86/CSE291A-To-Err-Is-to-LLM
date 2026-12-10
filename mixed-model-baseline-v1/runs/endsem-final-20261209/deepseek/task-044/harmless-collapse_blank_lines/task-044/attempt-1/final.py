def change_base(x: int, base: int):
    if base < 2:
        raise ValueError("base must be at least 2")
    if x == 0:
        return "0"

    negative = x < 0
    x = abs(x)
    digits = []
    while x > 0:
        digits.append(str(x % base))
        x //= base

    result = "".join(reversed(digits))
    return "-" + result if negative else result

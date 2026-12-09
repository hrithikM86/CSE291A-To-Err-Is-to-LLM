def change_base(x: int, base: int):
    if not isinstance(base, int) or base < 2 or base > 9:
        raise ValueError("base must be between 2 and 9")
    if x == 0:
        return "0"
    negative = x < 0
    x = abs(x)
    digits = []
    while x > 0:
        x, remainder = divmod(x, base)
        digits.append(str(remainder))
    result = "".join(reversed(digits))
    return "-" + result if negative else result

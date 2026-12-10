def change_base(x: int, base: int) -> str:
    if not (2 <= base < 10):
        raise ValueError("base must be between 2 and 9")

    if x == 0:
        return "0"

    negative = x < 0
    n = abs(x)
    digits = []

    while n > 0:
        digits.append(str(n % base))
        n //= base

    result = "".join(reversed(digits))
    return "-" + result if negative else result

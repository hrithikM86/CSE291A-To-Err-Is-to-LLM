def solve(N):
    digit_sum = 0
    value = N

    while value > 0:
        digit_sum += value % 10
        value //= 10

    if digit_sum == 0:
        return "0"

    bits = []
    while digit_sum > 0:
        bits.append(str(digit_sum % 2))
        digit_sum //= 2

    return "".join(reversed(bits))

def solve(N):
    if N == 0:
        return "0"

    digit_sum = 0
    n = N
    while n > 0:
        digit_sum += n % 10
        n //= 10

    if digit_sum == 0:
        return "0"

    bits = []
    while digit_sum > 0:
        bits.append(str(digit_sum % 2))
        digit_sum //= 2

    return "".join(reversed(bits))

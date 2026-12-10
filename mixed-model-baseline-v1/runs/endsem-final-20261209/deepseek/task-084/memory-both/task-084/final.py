def solve(N):
    digit_sum = 0
    n = N
    while n > 0:
        digit_sum += n % 10
        n //= 10
    return bin(digit_sum)[2:]

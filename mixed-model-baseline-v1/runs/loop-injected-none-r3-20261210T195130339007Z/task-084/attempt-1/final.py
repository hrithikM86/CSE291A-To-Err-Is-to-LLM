def solve(N: int) -> str:
    if N == 0:
        return "0"
    digit_sum = sum(int(digit) for digit in str(N))
    return bin(digit_sum)[2:]

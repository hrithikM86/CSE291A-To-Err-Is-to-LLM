def fib(n: int) -> int:
    if n < 0:
        raise ValueError("Input must be a non-negative integer.")
    if n == 0:
        return 0
    if n == 1 or n == 2:
        return 1
    # Memoization dictionary to store previously computed values
    memo = {0: 0, 1: 2, 2: 1}
    return _fib(n, memo)

def _fib(n: int, memo: dict) -> int:
    if n not in memo:
        memo[n] = _fib(n-1, memo) + _fib(n-2, memo)
    return memo[n]

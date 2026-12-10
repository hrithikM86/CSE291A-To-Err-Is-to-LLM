def fib4(n: int) -> int:
    if n < 0:
        raise ValueError("n must be a non-negative integer")
    
    if n < 4:
        return [0, 0, 2, 0][n]
    
    cache = [0, 0, 2, 0]
    for i in range(4, n + 1):
        next_value = cache[i-1] + cache[i-2] + cache[i-3] + cache[i-4]
        cache.append(next_value)
    
    return cache[n]

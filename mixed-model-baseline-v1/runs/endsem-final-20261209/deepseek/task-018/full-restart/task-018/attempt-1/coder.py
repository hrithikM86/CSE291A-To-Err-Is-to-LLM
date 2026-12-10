def how_many_times(string: str, substring: str) -> int:
    n = len(string)
    m = len(substring)

    if m > n:
        return 0

    count = 0
    for start in range(n - m + 1):
        if string[start:start + m] == substring:
            count += 1

    return count

def digitSum(s: str) -> int:
    total = 0
    for c in s:
        if 65 <= ord(c) <= 90:
            total += ord(c)
    return total

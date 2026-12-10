def digitSum(s: str) -> int:
    sum = 0
    for c in s:
        if 65 <= ord(c) <= 90:
            sum += ord(c)
    return sum

def digitSum(s):
    """Return the sum of ASCII codes of uppercase characters in s."""
    total = 0
    for ch in s:
        if 'A' <= ch <= 'Z':
            total += ord(ch)
    return total

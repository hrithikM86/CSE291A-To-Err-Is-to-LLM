def solve(s):
    if not any(ch.isalpha() for ch in s):
        return s[::-1]
    return ''.join(ch.swapcase() if ch.isalpha() else ch for ch in s)

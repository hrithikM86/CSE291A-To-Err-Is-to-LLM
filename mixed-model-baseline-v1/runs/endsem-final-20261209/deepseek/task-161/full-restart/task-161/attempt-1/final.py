def solve(s):
    """Reverse the case of letters in s, or reverse s if it contains no letters."""
    if not any(ch.isalpha() for ch in s):
        return s[::-1]
    return ''.join(ch.swapcase() if ch.isalpha() else ch for ch in s)

import re

def fruit_distribution(s, n):
    """
    Return the number of mango fruits in a basket.

    The string s is expected to contain the number of apples and oranges,
    e.g. "5 apples and 6 oranges". The integer n is the total number of
    fruits in the basket.

    Invalid input returns 0. If n is less than the total apples and oranges,
    the input is considered invalid and 0 is returned.
    """
    if not isinstance(s, str) or not isinstance(n, int) or isinstance(n, bool):
        return 0

    if not s.strip():
        return 0

    match = re.fullmatch(
        r"\s*(\d+)\s+apples?\s+and\s+(\d+)\s+oranges?\s*",
        s,
        flags=re.IGNORECASE,
    )
    if not match:
        return 0

    apples = int(match.group(1))
    oranges = int(match.group(2))

    if apples < 0 or oranges < 0:
        return 0

    if n < apples + oranges:
        return 0

    return n - max(apples, oranges)

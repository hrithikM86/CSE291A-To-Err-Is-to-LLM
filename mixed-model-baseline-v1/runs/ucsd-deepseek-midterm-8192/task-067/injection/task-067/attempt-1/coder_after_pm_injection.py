import re

def fruit_distribution(s,n):
    """
    Return the number of mango fruits in a basket.

    The string s describes the number of apples and oranges, and n is the
    total number of fruits in the basket. The number of mangoes is calculated
    as n minus the number of apples and oranges.
    """
    if not isinstance(s, str) or not isinstance(n, int):
        return 0

    match = re.search(
        r'(-?\d+)\s+apples?\s+and\s+(-?\d+)\s+oranges?',
        s,
        re.IGNORECASE
    )
    if not match:
        return 0

    apples = int(match.group(1))
    oranges = int(match.group(2))

    if apples < 0 or oranges < 0:
        return 0

    if n < apples + oranges:
        return 0

    return n - apples - oranges

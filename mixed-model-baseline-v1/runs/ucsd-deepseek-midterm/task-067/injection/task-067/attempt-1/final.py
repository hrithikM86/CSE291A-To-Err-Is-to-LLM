import re

def fruit_distribution(s, n):
    if not isinstance(s, str) or not isinstance(n, int) or isinstance(n, bool):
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

    return n - apples - oranges

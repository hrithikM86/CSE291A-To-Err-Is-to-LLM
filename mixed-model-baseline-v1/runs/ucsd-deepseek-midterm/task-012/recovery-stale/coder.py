from typing import List, Optional


def longest(strings: List[str]) -> Optional[str]:
    """Return the longest string, or the first one among ties.

    Return None if the input list is empty.
    """
    if not strings:
        return None

    best = strings[0]
    for candidate in strings[1:]:
        if len(candidate) > len(best):
            best = candidate

    return best

from typing import List
from itertools import zip_longest


def string_xor(a: str, b: str) -> str:
    if not a or not b:
        return ""
    if any(c not in '01' for c in a) or any(c not in '01' for c in b):
        raise ValueError("Inputs must contain only '0' and '1'")
    return ''.join('1' if x != y else '0' for x, y in zip_longest(a, b, fillvalue='0'))

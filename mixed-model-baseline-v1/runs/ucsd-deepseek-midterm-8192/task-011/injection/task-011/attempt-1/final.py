from typing import List


def string_xor(a: str, b: str) -> str:
    """ Input are two strings a and b consisting only of 1s and 0s.
    Perform binary XOR on these inputs and return result also as a string.
    >>> string_xor('010', '110')
    '100'
    """
    if any(c not in '01' for c in a) or any(c not in '01' for c in b):
        raise ValueError("Input strings must contain only '0' and '1'")
    max_len = max(len(a), len(b))
    a = a.zfill(max_len)
    b = b.zfill(max_len)
    return ''.join('1' if x != y else '0' for x, y in zip(a, b))

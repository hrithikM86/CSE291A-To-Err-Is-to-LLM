from typing import List


def string_xor(a: str, b: str) -> str:
    """Input are two strings a and b consisting only of 1s and 0s.
    Perform binary XOR on these inputs and return result also as a string.
    >>> string_xor('010', '110')
    '100'
    """
    if not a or not b:
        return ""
    if any(ch not in "01" for ch in a) or any(ch not in "01" for ch in b):
        raise ValueError("Inputs must contain only '0' and '1'")

    max_len = max(len(a), len(b))
    result = []
    for i in range(max_len):
        bit_a = a[i] if i < len(a) else "0"
        bit_b = b[i] if i < len(b) else "0"
        result.append("1" if bit_a != bit_b else "0")
    return "".join(result)

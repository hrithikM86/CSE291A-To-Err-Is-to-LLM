from typing import List


def separate_paren_groups(paren_string: str) -> List[str]:
    """Separate balanced top-level groups of nested parentheses, ignoring spaces."""
    result: List[str] = []
    depth = 0
    buffer: List[str] = []

    for char in paren_string:
        if char == ' ':
            continue

        if char == '(':
            if depth == 0:
                buffer = []
            buffer.append(char)
            depth += 1
        elif char == ')':
            buffer.append(char)
            depth -= 1
            if depth == 0:
                result.append(''.join(buffer))
                buffer = []

    return result

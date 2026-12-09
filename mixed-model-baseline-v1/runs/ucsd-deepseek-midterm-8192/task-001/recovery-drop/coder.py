from typing import List


def separate_paren_groups(paren_string: str) -> List[str]:
    result = []
    buffer = []
    depth = 0

    for char in paren_string:
        if char == ' ':
            continue
        if char == '(':
            buffer.append(char)
            depth += 1
        elif char == ')':
            buffer.append(char)
            depth -= 1
            if depth == 0:
                result.append(''.join(buffer))
                buffer = []

    return result

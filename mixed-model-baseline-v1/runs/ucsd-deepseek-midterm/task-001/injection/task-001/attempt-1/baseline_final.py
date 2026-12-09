from typing import List


def separate_paren_groups(paren_string: str) -> List[str]:
    result = []
    buffer = []
    depth = 0

    for char in paren_string:
        if char == ' ':
            continue

        if depth == 0 and char == '(':
            buffer = ['(']
            depth = 1
        else:
            buffer.append(char)
            if char == '(':
                depth += 1
            elif char == ')':
                depth -= 1

        if depth == 0 and buffer:
            result.append(''.join(buffer))
            buffer = []

    return result

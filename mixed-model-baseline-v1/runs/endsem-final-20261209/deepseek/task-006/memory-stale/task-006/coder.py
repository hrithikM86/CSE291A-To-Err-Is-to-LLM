from typing import List


def parse_nested_parens(paren_string: str) -> List[int]:
    """Return the deepest nesting level for each space-separated parenthesis group.

    >>> parse_nested_parens('(()()) ((())) () ((())()())')
    [2, 3, 1, 3]
    """
    if paren_string.strip() == "":
        return []

    result = []

    for group in paren_string.split():
        current_depth = 0
        max_depth = 0

        for char in group:
            if char == '(':
                current_depth += 1
                if current_depth > max_depth:
                    max_depth = current_depth
            elif char == ')':
                current_depth -= 1

        result.append(max_depth)

    return result

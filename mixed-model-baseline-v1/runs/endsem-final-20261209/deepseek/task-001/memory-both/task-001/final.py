from typing import List


def separate_paren_groups(paren_string: str) -> List[str]:
    """ Input to this function is a string containing multiple groups of nested parentheses. Your goal is to
    separate those group into separate strings and return the list of those.
    Separate groups are balanced (each open brace is properly closed) and not nested within each other
    Ignore any spaces in the input string.
    >>> separate_paren_groups('( ) (( )) (( )( ))')
    ['()', '(())', '(()())']
    """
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
            if depth > 0:
                buffer.append(char)
                depth -= 1
                if depth == 0:
                    result.append(''.join(buffer))
                    buffer = []

    return result

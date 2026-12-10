from typing import List


def separate_paren_groups(paren_string: str) -> List[str]:
    groups: List[str] = []
    current: List[str] = []
    depth = 0

    for char in paren_string:
        if char == " ":
            continue

        if char == "(":
            if depth == 0:
                current = []
            current.append(char)
            depth += 1

        elif char == ")":
            if depth > 0:
                current.append(char)
                depth -= 1
                if depth == 0:
                    groups.append("".join(current))
                    current = []

    return groups

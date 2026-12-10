from typing import List


def separate_paren_groups(paren_string: str) -> List[str]:
    groups: List[str] = []
    current_group: List[str] = []
    depth = 0

    for char in paren_string:
        if char == " ":
            continue
        if char == "(":
            depth += 1
            current_group.append(char)
        elif char == ")":
            if depth == 0:
                continue
            depth -= 1
            current_group.append(char)
            if depth == 0:
                groups.append("".join(current_group))
                current_group = []

    return groups

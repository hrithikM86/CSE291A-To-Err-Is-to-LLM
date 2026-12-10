from typing import List


def separate_paren_groups(paren_string: str) -> List[str]:
    groups: List[str] = []
    current_group = ""
    depth = 0

    for char in paren_string:
        if char == " ":
            continue

        if char == "(":
            if depth == 0:
                current_group = ""
            depth += 1
            current_group = char + current_group

        elif char == ")":
            if depth > 0:
                depth -= 1
                current_group = char + current_group
                if depth == 0:
                    groups.append(current_group[::-1])
                    current_group = ""

    return groups

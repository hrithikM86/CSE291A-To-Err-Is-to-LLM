from typing import List


def separate_paren_groups(paren_string: str) -> List[str]:
    groups: List[str] = []
    current_group = ""
    counter = 0

    for char in paren_string:
        if char == " ":
            continue
        if char == "(":
            counter += 1
            current_group = char + current_group
        elif char == ")":
            if counter == 0:
                continue
            counter -= 1
            current_group = char + current_group
            if counter == 0:
                groups.append(current_group[::-1])
                current_group = ""

    return groups

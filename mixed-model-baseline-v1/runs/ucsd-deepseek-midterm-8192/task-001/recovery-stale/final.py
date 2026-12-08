from typing import List


def separate_paren_groups(paren_string: str) -> List[str]:
    groups: List[str] = []
    current: List[str] = []
    depth = 0

    for ch in paren_string:
        if ch == " ":
            continue

        if ch == "(":
            current.append(ch)
            depth += 1
        elif ch == ")":
            if depth > 0:
                current.append(ch)
                depth -= 1
                if depth == 0:
                    groups.append("".join(current))
                    current = []
            else:
                current = []
                depth = 0

    return groups

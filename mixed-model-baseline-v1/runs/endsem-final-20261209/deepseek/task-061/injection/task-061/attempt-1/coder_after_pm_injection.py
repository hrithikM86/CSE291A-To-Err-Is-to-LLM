def correct_bracketing(brackets: str) -> bool:
    """Return True if every opening bracket has a corresponding closing bracket."""
    open_brackets = 0
    for c in brackets:
        if c == '(':
            open_brackets += 1
        elif c == ')':
            open_brackets -= 1
            if open_brackets < 0:
                return False
    return open_brackets == 0

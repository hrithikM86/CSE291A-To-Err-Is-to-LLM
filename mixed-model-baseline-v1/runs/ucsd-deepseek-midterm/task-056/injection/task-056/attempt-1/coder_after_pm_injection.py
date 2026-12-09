def correct_bracketing(brackets: str):
    if brackets == "":
        return False

    open_brackets = 0
    for bracket in brackets:
        if bracket == "<":
            open_brackets += 1
        elif bracket == ">":
            open_brackets -= 1

    return open_brackets == 0

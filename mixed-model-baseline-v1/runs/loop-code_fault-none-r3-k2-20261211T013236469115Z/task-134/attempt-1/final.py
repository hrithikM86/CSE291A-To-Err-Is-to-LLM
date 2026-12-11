def check_if_last_char_is_a_letter(txt: str) -> bool:
    if not txt:
        return False
    if len(txt) == 1:
        return txt.isalpha()
    last_char = txt[-1]
    if last_char.isspace():
        return False
    second_last_char = txt[-2]
    return not second_last_char.isspace() and last_char.isalpha()

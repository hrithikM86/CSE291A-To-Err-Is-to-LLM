def same_chars(s0: str, s1: str):
    return set(s0.lower().replace(" ", "")) == set(s1.lower().replace(" ", ""))

def decode_cyclic(s: str) -> str:
    """
    takes as input string encoded with encode_cyclic function. Returns decoded string.
    """
    groups = []
    for i in range(0, len(s), 3):
        group = s[i:i + 3]
        if len(group) == 3:
            groups.append(group[2] + group[0] + group[1])
        else:
            groups.append(group)
    return "".join(groups)

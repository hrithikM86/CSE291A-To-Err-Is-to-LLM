def is_nested(string):
    opens = 0
    for i, ch in enumerate(string):
        if ch == '[':
            opens += 1
            if opens == 2:
                return string[i + 1:].count(']') >= 2
    return False

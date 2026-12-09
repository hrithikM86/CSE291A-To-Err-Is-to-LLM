def is_nested(string):
    state = 0
    for char in string:
        if state == 0:
            if char == '[':
                state = 1
        elif state == 1:
            if char == '[':
                state = 2
        elif state == 2:
            if char == ']':
                state = 3
        elif state == 3:
            if char == ']':
                return True
    return False
